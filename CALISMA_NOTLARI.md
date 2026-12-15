# Çalışma Dosyaları

Repoda her şey görünür; yalnızca aşağıdakiler `.gitignore` ile dışarıda tutulur:

| Yol | Neden |
|---|---|
| `.env` | EVREN API anahtarları ve `HF_TOKEN` (asla paylaşma) |
| `.venv/` | Yerel Python ortamı (Python 3.14; `pip install torch sentence-transformers snowballstemmer numpy huggingface_hub`) |
| `experiments/*/emb/` | Gömme vektörleri; `evaluate.py` ile yeniden üretilir |

Gömme modelleri (BGE-M3, multilingual-e5-large, Bilge-embedding-1B) repoda tutulmaz; ilk çalıştırmada Hugging Face'ten indirilir.

| Yol | Ne var |
|---|---|
| `experiments/pilot_01/` | Pilot deney: 200 TurkishMMLU sorusu × 5 EVREN modeli (`run.py`, `analyze.py`, ham sonuçlar) |
| `experiments/cache_01/` | Önbellek pilotu: varyant üretimi (`build_pairs.py`), gömme × normalizasyon × eşik taraması (`evaluate.py`), yüzey analizi (`surface.py`), rapor (`sonuclar.md`) |
| `scripts/download_papers.py` | PDF indirme betiği |
| `src/routing/` | Kod iskeleti (router, cascade, cache, normalization, budget) |
