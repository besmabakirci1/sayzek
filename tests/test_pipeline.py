"""Hat senaryoları: emin isabet, gri bölge clef evet/hayır, spekülatif iptal, kiracı yalıtımı, 503 geri çekilme."""
import json

import httpx
import numpy as np
import pytest
import respx

from sayzek.evren import EvrenClient
from sayzek.pipeline import extract

from conftest import BASE, FakeClient, FakeEmbedder, FixedVerifier, chat_body, make_pipeline

Q0 = "Türkiye'nin başkenti neresidir?"
Q1 = "Türkiyenin başkenti hangi şehirdir?"  # FakeEmbedder ile Q0'a eşlenir (sim = 1)


def emb():
    return FakeEmbedder(alias={Q1: Q0})


async def seed(p, tenant="t1", q=Q0):
    out = await p.handle(chat_body(q), tenant)
    assert not out.hit
    return out


async def test_iska_sonra_onbellege_yazar_ve_emin_isabet(tmp_path):
    c = FakeClient(answer="Ankara")
    p = make_pipeline(c, emb(), small=FixedVerifier(0.95), log_path=tmp_path / "k.jsonl")
    o1 = await seed(p)
    assert o1.layer == "embedding" and o1.response["choices"][0]["message"]["content"] == "Ankara"
    assert len(p.store) == 1
    o2 = await p.handle(chat_body(Q1), "t1")
    assert o2.hit and o2.layer == "small"
    assert o2.response["choices"][0]["message"]["content"] == "Ankara"
    assert c.calls == {"chat": 1, "stream": 0, "clef": 0}  # emin isabette ne clef ne LLM
    recs = [json.loads(l) for l in (tmp_path / "k.jsonl").read_text().splitlines()]
    assert [r["layer"] for r in recs] == ["embedding", "small"]
    r = recs[1]
    assert r["hit"] and r["sim"] == pytest.approx(1.0, abs=1e-4) and r["scores"]["small"] == [0.95]
    assert {"embed", "search", "small", "decision", "total"} <= set(r["ms"])
    assert recs[0]["cr"]["llm"] == pytest.approx(0.001)
    assert Q0 not in (tmp_path / "k.jsonl").read_text()  # sorgu metni loglanmaz


async def test_kucuk_dogrulayici_dogrudan_ret():
    c = FakeClient()
    p = make_pipeline(c, emb(), small=FixedVerifier(0.05))
    await seed(p)
    o = await p.handle(chat_body(Q1), "t1")
    assert not o.hit and o.layer == "small" and c.calls["clef"] == 0 and c.calls["chat"] == 2


@pytest.mark.parametrize("mode", ["seri", "spekulatif"])
async def test_gri_bolge_clef_evet(mode):
    c = FakeClient(answer="Ankara", clef=0.92)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode=mode)
    await seed(p)
    c.llm_delay = 0.05  # LLM clef'ten yavaş
    o = await p.handle(chat_body(Q1), "t1")
    assert o.hit and o.layer == "clef" and c.calls["clef"] == 1
    assert o.record["scores"]["clef"] == pytest.approx(0.92)
    assert o.record["cr"]["gray"] == pytest.approx(0.0002)


@pytest.mark.parametrize("mode", ["seri", "spekulatif"])
async def test_gri_bolge_clef_hayir(mode):
    c = FakeClient(answer="Ankara", clef=0.1, clef_delay=0.01, llm_delay=0.05)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode=mode)
    await seed(p)
    o = await p.handle(chat_body(Q1), "t1")
    assert not o.hit and o.layer == "clef" and c.calls["chat"] == 2
    assert o.record["cr"]["llm"] == pytest.approx(0.001)
    assert len(p.store) == 2  # yeni soru ayrı girdi olarak eklendi


async def test_spekulatif_paralel_gecikme_kazanci():
    """clef 'hayır' derse spekülatif modda toplam süre ≈ max(clef, LLM), seride ≈ clef + LLM."""
    times = {}
    for mode in ("seri", "spekulatif"):
        c = FakeClient(clef=0.1, clef_delay=0.1, llm_delay=0.1)
        p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode=mode)
        await seed(p)
        c.llm_delay = 0.1
        o = await p.handle(chat_body(Q1), "t1")
        times[mode] = o.record["ms"]["total"]
    assert times["seri"] > 180 and times["spekulatif"] < 170


async def test_spekulatif_iptal_akisli():
    c = FakeClient(answer="bir iki üç dört beş", clef=0.95, clef_delay=0.03, chunk_delay=0.05)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode="spekulatif")
    await seed(p)
    c.stream_closed = c.stream_finished = False
    o = await p.handle(chat_body(Q1, stream=True), "t1", stream=True)
    chunks = [x async for x in o.stream]
    assert o.hit and o.record["llm_cancelled"]
    assert chunks[0]["choices"][0]["delta"]["content"] == "bir iki üç dört beş"
    import asyncio
    await asyncio.sleep(0.01)
    assert c.calls["stream"] == 1 and c.stream_closed and not c.stream_finished  # LLM akışı yarıda kesildi


async def test_spekulatif_iptal_akissiz():
    c = FakeClient(clef=0.95, clef_delay=0.01, llm_delay=0.5)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode="spekulatif")
    await seed(p)
    c.llm_delay = 0.5
    o = await p.handle(chat_body(Q1), "t1")
    import asyncio
    await asyncio.sleep(0.01)
    assert o.hit and c.chat_cancelled and o.record["ms"]["total"] < 300


async def test_spekulatif_clef_hayir_akis_tamponlanir():
    c = FakeClient(answer="taze cevap burada", clef=0.1, clef_delay=0.05)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode="spekulatif")
    await seed(p)
    c.chunk_delay = 0.03  # clef kararı geldiğinde akış sürüyor
    o = await p.handle(chat_body(Q1, stream=True), "t1", stream=True)
    assert o.layer == "clef"
    chunks = [x async for x in o.stream]
    text = "".join((ch.get("delta") or {}).get("content") or "" for x in chunks for ch in x.get("choices") or [])
    assert not o.hit and text == "taze cevap burada"
    assert o.record["cr"]["llm"] == pytest.approx(0.001) and len(p.store) == 2


async def test_llm_clef_den_once_biterse_llm_cevabi():
    c = FakeClient(answer="taze", clef=0.99, clef_delay=0.2, llm_delay=0.0)
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode="spekulatif")
    await seed(p)
    o = await p.handle(chat_body(Q1), "t1")
    assert not o.hit and o.layer == "llm_race"


async def test_kiraci_yalitimi():
    c = FakeClient(answer="A kurumunun gizli cevabı")
    p = make_pipeline(c, emb(), small=FixedVerifier(0.99))
    await seed(p, tenant="kurum-a")
    o = await p.handle(chat_body(Q1), "kurum-b")
    assert not o.hit and o.layer == "embedding" and o.record["sim"] is None
    o = await p.handle(chat_body(Q1), "kurum-a")
    assert o.hit


async def test_kural_itirazi_ve_sistem_istemi_baglami():
    olumsuz = "Türkiye'nin başkenti neresi değildir?"
    c = FakeClient()
    p = make_pipeline(c, FakeEmbedder(alias={olumsuz: Q0}), small=FixedVerifier(0.99))
    await seed(p)
    o = await p.handle(chat_body(olumsuz), "t1")
    assert not o.hit and o.layer == "rule"
    o = await p.handle(chat_body(Q0, system="Sen bir korsansın."), "t1")
    assert not o.hit and o.layer == "embedding"  # farklı bağlam: aday yok


async def test_gri_dogrulayici_hatasi_guvenli_taraf():
    class Bozuk(FakeClient):
        async def systemone(self, *a, **k):
            raise RuntimeError("clef çöktü")
    c = Bozuk()
    p = make_pipeline(c, emb(), small=FixedVerifier(0.5), mode="seri")
    await seed(p)
    o = await p.handle(chat_body(Q1), "t1")
    assert not o.hit and "clef çöktü" in o.record["error"]


def test_onbelleklenebilirlik():
    assert extract(chat_body("soru"))[0]
    assert not extract(chat_body("soru", tools=[{"type": "function"}]))[0]
    multi = {"messages": [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"},
                          {"role": "user", "content": "c"}]}
    assert not extract(multi)[0]
    parts = {"messages": [{"role": "user", "content": [{"type": "text", "text": "a"}]}]}
    assert extract(parts)[:2] == (True, "a")
    assert extract(chat_body("s", system="x"))[2] != extract(chat_body("s", system="y"))[2]


@respx.mock
async def test_evren_503_geri_cekilme_hat_icinde():
    """Gerçek EvrenClient + respx: LLM 503 verir, geri çekilip yeniden dener; clef ile gri bölge isabeti."""
    llm = respx.post(f"{BASE}/chat/completions").mock(side_effect=[
        httpx.Response(503), httpx.Response(200, json={
            "model": "gemma-4-31b", "choices": [{"index": 0, "message": {"role": "assistant", "content": "Ankara"},
                                                 "finish_reason": "stop"}],
            "usage": {"evren": {"credits_charged_cr": "0.0004"}}})])
    clef = respx.post(f"{BASE}/systemone").mock(return_value=httpx.Response(200, json={
        "answers": {"ayni_cevap": {"noul": 0.9}}, "usage": {"evren": {"credits_charged_cr": "0.0002"}}}))
    c = EvrenClient(BASE, "anahtar", backoff_base=0.001)
    p = make_pipeline(c, emb(), small=None, mode="seri")
    o = await p.handle(chat_body(Q0), "t1")
    assert llm.call_count == 2 and o.record["cr"]["llm"] == pytest.approx(0.0004)
    o = await p.handle(chat_body(Q1), "t1")
    assert o.hit and o.layer == "clef" and clef.call_count == 1
    sent = json.loads(clef.calls[0].request.content)
    assert sent["state"] == {"onbellekteki_soru": Q0, "yeni_soru": Q1}
    assert c.ledger.total_cr == pytest.approx(0.0006)
    await c.aclose()
