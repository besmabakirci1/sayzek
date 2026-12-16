"""OpenAI uyumlu sunucu: başlıklar, akışlı/akışsız yanıt, kiracı başlığı, /v1/models, /health."""
import json

from fastapi.testclient import TestClient

from sayzek.config import Settings
from sayzek.server import create_app

from conftest import FakeClient, FakeEmbedder, FixedVerifier, chat_body, make_pipeline

Q0, Q1 = "Kuvvet birimi nedir?", "Kuvvetin birimi ne?"


def app_and_client(tmp_path, **kw):
    c = FakeClient(answer="Newton", **kw)
    p = make_pipeline(c, FakeEmbedder(alias={Q1: Q0}), small=FixedVerifier(0.95))
    s = Settings(_env_file=None, evren_api_key="x", cache_dir=tmp_path / "cache")
    return create_app(s, p), p


def test_akissiz_iska_sonra_isabet(tmp_path):
    app, p = app_and_client(tmp_path)
    with TestClient(app) as tc:
        r = tc.post("/v1/chat/completions", json=chat_body(Q0))
        assert r.status_code == 200
        assert r.headers["x-sayzek-cache"] == "miss" and r.headers["x-sayzek-layer"] == "embedding"
        assert float(r.headers["x-sayzek-latency-ms"]) >= 0
        r = tc.post("/v1/chat/completions", json=chat_body(Q1))
        assert r.headers["x-sayzek-cache"] == "hit" and r.headers["x-sayzek-layer"] == "small"
        assert r.json()["choices"][0]["message"]["content"] == "Newton"
        assert r.json()["object"] == "chat.completion"
        # başka kiracı: isabet yok
        r = tc.post("/v1/chat/completions", json=chat_body(Q1), headers={"x-sayzek-tenant": "baska"})
        assert r.headers["x-sayzek-cache"] == "miss"
        h = tc.get("/health").json()
        assert h["durum"] == "ok" and h["onbellek_girdi"] == 2
        m = tc.get("/v1/models").json()
        assert {x["id"] for x in m["data"]} == {"sayzek-auto", "gemma-4-31b"}
    # kapanışta önbellek diske yazıldı
    assert (tmp_path / "cache" / "meta.json").exists()


def sse_events(text):
    out = []
    for line in text.splitlines():
        if line.startswith("data: "):
            out.append(line[6:])
    assert out[-1] == "[DONE]"
    return [json.loads(x) for x in out[:-1]]


def test_akisli(tmp_path):
    app, p = app_and_client(tmp_path)
    with TestClient(app) as tc:
        r = tc.post("/v1/chat/completions", json=chat_body(Q0, stream=True))
        assert r.headers["content-type"].startswith("text/event-stream")
        assert r.headers["x-sayzek-cache"] == "miss"
        evs = sse_events(r.text)
        text = "".join((c.get("delta") or {}).get("content") or "" for e in evs for c in e.get("choices") or [])
        assert text == "Newton"
        r = tc.post("/v1/chat/completions", json=chat_body(Q1, stream=True))
        assert r.headers["x-sayzek-cache"] == "hit"
        evs = sse_events(r.text)
        assert evs[0]["object"] == "chat.completion.chunk"
        assert evs[0]["choices"][0]["delta"]["content"] == "Newton"
        assert evs[-1]["choices"][0]["finish_reason"] == "stop"


def test_anahtar_ayarlarda_gizli():
    s = Settings(_env_file=None, evren_api_key="cok-gizli")
    assert "cok-gizli" not in repr(s) and "cok-gizli" not in str(s.model_dump())
