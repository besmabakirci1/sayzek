"""EVREN istemcisi: geri çekilme, maliyet muhasebesi, akış, anahtar gizliliği (respx ile; ağa çıkmaz)."""
import asyncio
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
import pytest
import respx

from sayzek.evren import EvrenClient, EvrenError, cost_scope, is_peak

from conftest import BASE

KEY = "evren_llm_GIZLI_TEST_ANAHTARI"


def client(**kw):
    return EvrenClient(BASE, KEY, backoff_base=0.001, backoff_max=0.01, **kw)


def ok_chat(cr="0.0005", text="Merhaba"):
    return httpx.Response(200, json={"choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                                                  "finish_reason": "stop"}],
                                     "usage": {"evren": {"credits_charged_cr": cr}}})


@respx.mock
async def test_503_ustel_geri_cekilme_sonra_basari():
    route = respx.post(f"{BASE}/chat/completions").mock(
        side_effect=[httpx.Response(503), httpx.Response(429, headers={"retry-after": "0"}), ok_chat()])
    async with client() as c:
        d = await c.chat({"model": "gemma-4-31b", "messages": []})
    assert route.call_count == 3
    assert d["choices"][0]["message"]["content"] == "Merhaba"
    assert c.ledger.total_cr == pytest.approx(0.0005)
    assert c.ledger.calls["gemma-4-31b"] == 1


@respx.mock
async def test_denemeler_tukenince_hata():
    respx.post(f"{BASE}/chat/completions").mock(return_value=httpx.Response(503))
    async with client(max_retries=2) as c:
        with pytest.raises(EvrenError) as e:
            await c.chat({"model": "m", "messages": []})
    assert e.value.status == 503


@respx.mock
async def test_400_yeniden_denenmez():
    route = respx.post(f"{BASE}/chat/completions").mock(return_value=httpx.Response(400, text="kotu istek"))
    async with client() as c:
        with pytest.raises(EvrenError):
            await c.chat({"model": "m", "messages": []})
    assert route.call_count == 1


@respx.mock
async def test_anahtar_basligi_ve_gizlilik():
    route = respx.post(f"{BASE}/chat/completions").mock(return_value=ok_chat())
    c = client()
    await c.chat({"model": "m", "messages": []})
    assert route.calls[0].request.headers["x-api-key"] == KEY
    assert KEY not in repr(c)
    await c.aclose()


@respx.mock
async def test_akis_sse_ve_maliyet():
    sse = "".join(f"data: {json.dumps(e)}\n\n" for e in [
        {"choices": [{"index": 0, "delta": {"content": "Mer"}}]},
        {"choices": [{"index": 0, "delta": {"content": "haba"}, "finish_reason": "stop"}]},
        {"choices": [], "usage": {"evren": {"credits_charged_cr": "0.0003"}}},
    ]) + ": keep-alive\n\ndata: [DONE]\n\n"
    route = respx.post(f"{BASE}/chat/completions").mock(
        side_effect=[httpx.Response(503), httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})])
    async with client() as c:
        evs = [e async for e in c.chat_stream({"model": "m", "messages": []})]
    assert route.call_count == 2
    sent = json.loads(route.calls[1].request.content)
    assert sent["stream"] is True and sent["stream_options"] == {"include_usage": True}
    assert "".join((e["choices"][0]["delta"].get("content") or "") for e in evs if e["choices"]) == "Merhaba"
    assert c.ledger.total_cr == pytest.approx(0.0003)


@respx.mock
async def test_rerank_systemone_embeddings():
    respx.post(f"{BASE}/rerank").mock(return_value=httpx.Response(200, json={"results": [{"index": 0, "relevance_score": 0.7}]}))
    respx.post(f"{BASE}/systemone").mock(return_value=httpx.Response(200, json={"answers": {"ayni_cevap": {"noul": 0.93}},
                                                                                 "usage": {"evren": {"credits_charged_cr": "0.0002"}}}))
    respx.post(f"{BASE}/embeddings").mock(return_value=httpx.Response(200, json={"data": [
        {"index": 1, "embedding": [0.0, 1.0]}, {"index": 0, "embedding": [1.0, 0.0]}]}))
    async with client() as c:
        assert await c.rerank("qwen3-reranker-8b", "a", ["b"], "talimat") == [0.7]
        ans = await c.systemone("clef", {"x": 1}, {"ayni_cevap": {"type": "noul", "instructions": "?"}})
        assert ans["ayni_cevap"]["noul"] == 0.93
        e = await c.embeddings("qwen3-embedding-8b", ["a", "b"])
        assert e.tolist() == [[1.0, 0.0], [0.0, 1.0]]  # index sırasına göre
        assert c.ledger.by_model["clef"] == pytest.approx(0.0002)


@respx.mock
async def test_model_basina_eszamanlilik_siniri():
    active, peak = 0, 0

    async def handler(request):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.02)
        active -= 1
        return ok_chat()
    respx.post(f"{BASE}/chat/completions").mock(side_effect=handler)
    async with client(concurrency=8, concurrency_overrides={"glm-5.3": 2}) as c:
        await asyncio.gather(*(c.chat({"model": "glm-5.3", "messages": []}) for _ in range(6)))
    assert peak == 2


@respx.mock
async def test_istek_basina_maliyet_kapsami():
    respx.post(f"{BASE}/chat/completions").mock(side_effect=[ok_chat("0.001"), ok_chat("0.004")])
    async with client() as c:
        async def one():
            acc = cost_scope()
            await c.chat({"model": "m", "messages": []})
            return sum(acc.values())
        a = await asyncio.create_task(one())
        b = await asyncio.create_task(one())
    assert (a, b) == (pytest.approx(0.001), pytest.approx(0.004))
    assert c.ledger.total_cr == pytest.approx(0.005)


def test_yogun_saat():
    pr = {"peak": {"multiplier": 2.0, "days": [1, 2, 3, 4, 5], "start": "09:00", "end": "18:00",
                   "timezone": "Europe/Istanbul", "excluded_dates": ["2027-01-01"]}}
    tz = ZoneInfo("Europe/Istanbul")
    assert is_peak(pr, datetime(2026, 12, 16, 10, 0, tzinfo=tz))       # çarşamba
    assert not is_peak(pr, datetime(2026, 12, 16, 18, 0, tzinfo=tz))
    assert not is_peak(pr, datetime(2026, 12, 19, 10, 0, tzinfo=tz))   # cumartesi
    assert not is_peak(pr, datetime(2027, 1, 1, 10, 0, tzinfo=tz))     # hariç gün
    assert not is_peak(None)


@respx.mock
async def test_hesap_geneli_eszamanlilik_siniri():
    """EVREN yoğunlukta hesap başına tüm modellerde toplam sınır uygular; istemci de uygular."""
    active, peak = 0, 0

    async def handler(request):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.02)
        active -= 1
        return ok_chat()
    respx.post(f"{BASE}/chat/completions").mock(side_effect=handler)
    async with client(concurrency=8, global_concurrency=3) as c:
        await asyncio.gather(*(c.chat({"model": m, "messages": []}) for m in ["a", "b", "c", "d"] * 2))
    assert peak == 3


@respx.mock
async def test_429_resets_at_ipucu():
    body = {"error": {"code": "fair_share_limit_exceeded", "evren": {"resets_at": "2000-01-01T00:00:00Z"}}}
    route = respx.post(f"{BASE}/chat/completions").mock(side_effect=[httpx.Response(429, json=body), ok_chat()])
    async with client() as c:
        hint = c._retry_hint(httpx.Response(429, json=body))
        assert float(hint) == 0.0  # geçmişte: hemen dene
        await c.chat({"model": "m", "messages": []})
    assert route.call_count == 2
