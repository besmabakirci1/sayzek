# Çalışma Dosyaları

Repoda her şey görünür; yalnızca aşağıdakiler `.gitignore` ile dışarıda tutulur:

| Yol | Neden |
|---|---|
| `.env` | EVREN API anahtarları ve `HF_TOKEN` (asla paylaşma) |
| `.venv/` | Yerel Python ortamı (Python 3.14; `pip install torch sentence-transformers snowballstemmer numpy huggingface_hub`) |

Gömme vektörleri (`experiments/cache_01/emb/`) repoda; `evaluate.py` bunları önbellek olarak kullanır. Gömme modellerinin ağırlıkları (BGE-M3, multilingual-e5-large, Bilge-embedding-1B) repoda tutulmaz: dosyalar GitHub'ın 100 MB sınırını aşıyor ve ilk çalıştırmada Hugging Face'ten otomatik indiriliyor. Bilge için Hugging Face'te lisans onayı ve `.env` içinde `HF_TOKEN` gerekir; Bilge kullanılan yerde "Built with Bilge" ibaresi ve https://bilge.gov.tr/license bağlantısı bulunmalı.

| Yol | Ne var |
|---|---|
| `experiments/pilot_01/` | Pilot deney: 200 TurkishMMLU sorusu × 5 EVREN modeli (`run.py`, `analyze.py`, ham sonuçlar) |
| `experiments/cache_01/` | Önbellek pilotu: varyant üretimi (`build_pairs.py`), gömme × normalizasyon × eşik taraması (`evaluate.py`), yüzey analizi (`surface.py`), rapor (`sonuclar.md`) |
| `scripts/download_papers.py` | PDF indirme betiği |
| `src/routing/` | Kod iskeleti (router, cascade, cache, normalization, budget) |
