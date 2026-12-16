"""OpenAI uyumlu vekil sunucu (FastAPI).

Uç noktalar: POST /v1/chat/completions (stream / non-stream), GET /v1/models, GET /health.
Kiracı: x-sayzek-tenant başlığı (yoksa ayarlardaki varsayılan). Yanıt başlıkları:
  x-sayzek-cache: hit|miss, x-sayzek-layer: kararı veren katman, x-sayzek-latency-ms: karar süresi
  (akışsızda toplam süre; akışlıda ilk bayta kadar geçen karar süresi).

Çalıştırma:  uvicorn sayzek.server:app --port 8000   (ya da python -m sayzek.server)
"""
import json
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

from .cache import CacheStore
from .calibration import Thresholds
from .config import Settings
from .evren import EvrenClient, EvrenError
from .pipeline import Pipeline
from .router import FixedRouter, RuleRouter


def build_pipeline(s: Settings, client: EvrenClient | None = None) -> Pipeline:
    """Ayarlardan hattı kurar (modeller tembel yüklenir; ağ çağrısı yapılmaz)."""
    from .embeddings import BilgeEmbedder, EvrenEmbedder
    from .verifiers import ClefVerifier, LLMJudgeVerifier, LocalCrossEncoderVerifier, RerankerVerifier, RuleVerifier

    client = client or EvrenClient(s.evren_base_url, s.evren_api_key.get_secret_value(), timeout=s.evren_timeout_s,
                                   max_retries=s.evren_max_retries, concurrency=s.evren_concurrency,
                                   concurrency_overrides=s.evren_concurrency_overrides,
                                   global_concurrency=s.evren_global_concurrency)
    emb = BilgeEmbedder() if s.embedder == "bilge" else EvrenEmbedder(client, s.evren_embedding_model)
    store = CacheStore.load(s.cache_dir, emb.name)
    small = None
    if s.small_verifier == "rule":
        small = RuleVerifier()
    elif s.small_verifier.startswith("cross_encoder:"):
        small = LocalCrossEncoderVerifier(s.small_verifier.split(":", 1)[1])
    gray = {"clef": lambda: ClefVerifier(client), "reranker": lambda: RerankerVerifier(client),
            "llm_judge": lambda: LLMJudgeVerifier(client, s.judge_model), "none": lambda: None}[s.gray_verifier]()
    th = (Thresholds.load(s.thresholds_path) if s.thresholds_path else
          Thresholds(tau=s.tau, theta_high=s.theta_high, theta_low=s.theta_low, theta_gray=s.theta_gray,
                     stats={"kalibre": False}))
    router = FixedRouter(s.default_model) if s.router == "fixed" else RuleRouter(s.default_model, s.default_model)
    return Pipeline(client=client, embedder=emb, store=store, router=router, thresholds=th, small=small, gray=gray,
                    mode=s.mode, top_k=s.top_k, rule_veto=s.rule_veto, log_path=s.log_path)


def create_app(settings: Settings | None = None, pipeline: Pipeline | None = None) -> FastAPI:
    s = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.pipeline = pipeline or build_pipeline(s)
        yield
        p = app.state.pipeline
        p.store.save(s.cache_dir)
        await p.client.aclose()

    app = FastAPI(title="SAYZEK vekil", lifespan=lifespan)

    @app.get("/health")
    async def health(request: Request):
        p: Pipeline = request.app.state.pipeline
        return {"durum": "ok", "mod": p.mode, "onbellek_girdi": len(p.store),
                "harcanan_cr": round(p.client.ledger.total_cr, 6),
                "esikler": {"tau": p.thresholds.tau, "theta_high": p.thresholds.theta_high,
                            "theta_low": p.thresholds.theta_low, "theta_gray": p.thresholds.theta_gray}}

    @app.get("/v1/models")
    async def models(request: Request):
        p: Pipeline = request.app.state.pipeline
        try:
            data = await p.client.models()
        except EvrenError as e:
            return JSONResponse({"error": {"message": str(e), "type": "upstream_error"}}, status_code=502)
        out = [{"id": "sayzek-auto", "object": "model", "owned_by": "sayzek"}]
        out += [{"id": m["id"], "object": "model", "owned_by": m.get("owned_by", "evren")} for m in data if "id" in m]
        return {"object": "list", "data": out}

    @app.post("/v1/chat/completions")
    async def chat(request: Request):
        p: Pipeline = request.app.state.pipeline
        t0 = time.perf_counter()
        body = await request.json()
        tenant = request.headers.get("x-sayzek-tenant") or s.default_tenant
        stream = bool(body.get("stream"))
        try:
            out = await p.handle(body, tenant, stream=stream)
        except EvrenError as e:
            code = e.status if e.status and 400 <= e.status < 600 else 502
            return JSONResponse({"error": {"message": str(e), "type": "upstream_error"}}, status_code=code)
        hdr = {"x-sayzek-cache": "hit" if out.hit else "miss", "x-sayzek-layer": out.layer or "",
               "x-sayzek-latency-ms": f"{(out.decision_ms if stream else 1000 * (time.perf_counter() - t0)):.1f}",
               "x-sayzek-request-id": out.record["id"]}
        if not stream:
            return JSONResponse(out.response, headers=hdr)

        async def sse():
            try:
                async for chunk in out.stream:
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            except EvrenError as e:
                yield f"data: {json.dumps({'error': {'message': str(e), 'type': 'upstream_error'}})}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(sse(), media_type="text/event-stream", headers=hdr)

    return app


def __getattr__(name):
    # `uvicorn sayzek.server:app` için tembel uygulama (içe aktarmada ayar okunmaz)
    if name == "app":
        return create_app()
    raise AttributeError(name)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="127.0.0.1", port=8000)
