# sayzek — Türkçe doğrulamalı önbellek + yönlendirme katmanı

EVREN LLM ağ geçidinin önüne konan, OpenAI uyumlu bir vekil (proxy). Amaç: yanlış önbellek isabetini ve
gecikmeyi en aza indirmek; her kararı ölçülebilir kılmak.

## Mimari

```
 istemci (OpenAI SDK)                                    x-sayzek-tenant: kurum
        │  POST /v1/chat/completions
        ▼
 ┌─────────────── server.py (FastAPI) ────────────────┐
 │ pipeline.py                                        │
 │  0 önbelleklenebilir mi? (tek kullanıcı mesajı,    │── hayır ──────────────┐
 │    araç yok, n=1; sistem istemi → bağlam özeti)    │                       │
 │  1 gömme: Bilge-embedding-1B (yerel, MPS)          │                       │
 │  2 cache.py: kiracı bölümünde en yakın k, sim ≥ τ  │── aday yok ───────────┤
 │  3 kural (sözcüksel itiraz: sayı, olumsuzluk ...)  │── itiraz ─────────────┤
 │  4 küçük doğrulayıcı p (yerel çapraz kodlayıcı)    │                       │
 │      p ≥ θ_yüksek → ÖNBELLEK                       │                       │
 │      p < θ_düşük  ─────────────────────────────────│── ret ────────────────┤
 │      gri bölge ↓                                   │                       ▼
 │  5 clef (EVREN /systemone) ── seri: önce clef      │            router.py → EVREN modeli
 │                            └─ spekülatif: clef ∥ LLM; clef "aynı" → LLM iptal
 │  6 ıskada cevap (finish_reason=stop) önbelleğe yazılır                     │
 │  7 JSONL karar kaydı: katman, sim, puanlar, ms, CR, model                  │
 └────────────────────────────────────────────────────┘
```

| Modül | Görev |
|---|---|
| `evren.py` | Asenkron EVREN istemcisi: chat (akışlı, iptal edilebilir), embeddings, rerank, systemone, models; model başına ve hesap geneli eşzamanlılık sınırı; 429/502/503/504 için üstel geri çekilme (Retry-After / `resets_at`); `credits_charged_cr` ile maliyet defteri ve istek başına maliyet kapsamı |
| `embeddings.py` | `BilgeEmbedder` (yerel, tembel yükleme, tek iş parçacığı), `EvrenEmbedder` (qwen3-embedding-8b); simetrik önek (cache_01 ile aynı) |
| `cache.py` | Kiracı bölümlü vektör deposu; bağlam (sistem istemi) eşleşmesi; diske kaydet/yükle; farklı gömücüyle yüklemeyi reddeder |
| `verifiers/` | `Verifier.score(pairs) → P(aynı cevap)`. `RuleVerifier` (analyze.py `rule_ok` birebir), `ClefVerifier`, `RerankerVerifier` (eşdeğerlik talimatlı), `LLMJudgeVerifier`, `LocalCrossEncoderVerifier` (experiments/verifier_01 çıktısını yükler) |
| `calibration.py` | Bölünmüş uyumlu eşik seçimi: Clopper–Pearson UCB(YIP) ≤ α koşuluyla IO'yu en büyüten (τ, θ); kademeli eşikler (θ_yüksek, θ_düşük, θ_gri) |
| `pipeline.py` | Orkestratör (seri / spekülatif-paralel) ve karar kaydı |
| `router.py` | `Router` protokolü; `FixedRouter`, `RuleRouter` (örnek). Asıl yönlendirici sonra |
| `server.py` | `/v1/chat/completions` (stream ve non-stream), `/v1/models`, `/health` |
| `eval/metrics.py` | IO, YIP, AUC, dürüst kalibrasyon: analyze.py ile birebir (testle doğrulanır) |

## Çalıştırma

```bash
.venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/python -m uvicorn sayzek.server:app --port 8000
```

İstemci tarafı (herhangi bir OpenAI SDK'sı):

```python
from openai import OpenAI
c = OpenAI(base_url="http://localhost:8000/v1", api_key="yerel")
r = c.chat.completions.with_raw_response.create(
    model="gemma-4-31b", messages=[{"role": "user", "content": "Fotosentez hangi organelde gerçekleşir?"}],
    extra_body={"thinking": False}, extra_headers={"x-sayzek-tenant": "kurum-a"})
print(r.headers["x-sayzek-cache"], r.headers["x-sayzek-layer"], r.headers["x-sayzek-latency-ms"])
```

Not: düşünen modellerde (`gemma-4-31b` vb.) `thinking: false` verilmezse kısa `max_tokens` düşünmeye harcanır,
içerik boş gelir (`finish_reason=length`) ve önbelleğe yazılmaz.

## Yapılandırma (ortam değişkenleri / .env)

| Değişken | Varsayılan | Anlam |
|---|---|---|
| `EVREN_LLM_BASE_URL`, `EVREN_LLM_API_KEY` | — | EVREN bağlantısı (anahtar SecretStr; loglanmaz) |
| `SAYZEK_EMBEDDER` | `bilge` | `bilge` (yerel) ya da `evren` |
| `SAYZEK_SMALL_VERIFIER` | `none` | `none`, `rule`, `cross_encoder:<dizin>` |
| `SAYZEK_GRAY_VERIFIER` | `clef` | `clef`, `reranker`, `llm_judge`, `none` |
| `SAYZEK_RULE_VETO` | `true` | Sözcüksel kural itirazında doğrudan ıska (bkz. ölçüm notu) |
| `SAYZEK_THRESHOLDS_PATH` | — | `calibration.Thresholds` JSON'u; verilirse aşağıdakileri ezer |
| `SAYZEK_TAU`, `SAYZEK_THETA_HIGH`, `SAYZEK_THETA_LOW`, `SAYZEK_THETA_GRAY` | 0.90, 1.01, −0.01, 0.5 | **Kalibre edilmemiş** varsayılanlar |
| `SAYZEK_MODE` | `spekulatif` | `seri` ya da `spekulatif` |
| `SAYZEK_DEFAULT_MODEL`, `SAYZEK_ROUTER` | `gemma-4-31b`, `fixed` | `model: "sayzek-auto"` gelirse kullanılacak model |
| `SAYZEK_EVREN_GLOBAL_CONCURRENCY` | 4 | Hesap geneli eşzamanlı istek sınırı (EVREN yoğunlukta 4) |
| `SAYZEK_CACHE_DIR`, `SAYZEK_LOG_PATH` | `var/cache`, `var/log/kararlar.jsonl` | Önbellek ve karar kaydı |

Kiracı: `x-sayzek-tenant` başlığı. Farklı kiracılar arasında isabet yapısal olarak imkânsızdır.

## Ölçüm

Yanıt başlıkları: `x-sayzek-cache: hit|miss`, `x-sayzek-layer` (`not_cacheable`, `embedding`, `rule`, `small`,
`clef`, `llm_race`), `x-sayzek-latency-ms`, `x-sayzek-request-id`.

Karar kaydı (JSONL, istek başına bir satır; sorgu metni yazılmaz, yalnızca SHA-256 özeti ve uzunluk):

```json
{"id": "...", "tenant": "...", "mode": "spekulatif", "hit": true, "layer": "clef", "sim": 0.955,
 "scores": {"kural": [1.0], "clef": 0.979}, "ms": {"embed": 595, "search": 2, "gray": 8197, "decision": 8797},
 "cr": {"gray": 0.0001, "total": 0.0001}, "llm_cancelled": true, "model": "gemma-4-31b"}
```

Eşik kalibrasyonu (`calibration.calibrate_cascade`) **dev/kalibrasyon bölmesinde** yapılmalıdır; test kilidindeki
(`data/tr_cachebench/test_lock.json`, `experiments/cache_01`) metinler kalibrasyona girmez.

## Testler

```bash
.venv/bin/python -m pytest              # ağa çıkmaz (respx / sahte istemci)
.venv/bin/python -m pytest -m bilge     # Bilge-embedding-1B'yi yerelde yükler
```

## Lisans notu

Gömme modeli: Bilge-embedding-1B, TÜBİTAK BİLGEM, bilge-community-1.0. Built with Bilge - https://bilge.gov.tr/license
