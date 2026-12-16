# verifier_01: damıtılmış, biçimbilim duyarlı Türkçe önbellek doğrulayıcısı (K2)

**Amaç.** cache_01/cache_02'de gömme eşiği Türkçe zor negatifleri (olumsuzlama, tek sayı/varlık değişimi)
ayıramadı (AUC 0,667). EVREN'deki `clef` ayırıyor (AUC 0,992), ama çağrı başına ~1,2 sn ekliyor. Bu deney,
`clef`'in ve altın etiketlerin bilgisini yerelde çalışan **küçük bir çapraz kodlayıcıya** damıtır. Doğrulayıcı
Türkçe biçimbilim özellikleriyle desteklenir. Hedef, çift başına ~10–50 ms.

**Durum (2026-12-16).** Hat yazıldı ve küçük bir duman verisiyle uçtan uca çalıştırıldı (bkz. `smoke/sonuclar.md`,
**bu sayılar raporlanmaz**). TR-CacheBench eğitim verisi henüz yok, bu yüzden gerçek eğitim yapılmadı.

## Taban modeller (HF'te doğrulandı)

| Ad | HF kimliği (revizyon) | Boyut | Eğitim biçimi |
|---|---|---|---|
| `mmbert` | `jhu-clsp/mmBERT-base` (`c5955035`) | 307M parametre (≈197M'si 256k sözcüklü gömme tablosu); `pytorch_model.bin` 1,23 GB; ModernBERT, 22 katman, H=768; lisans MIT | fp32, tam ince ayar, sözcük gömmesi dondurulur (`--freeze_embeddings`, varsayılan) → 110M eğitilen |
| `bilge` | `BILGEM-AI/Bilge-embedding-1B` (`fe80faa4`) | 1,28B parametre, bf16, 2,4 GB; çift yönlü Llama, 16 katman, H=2048, 144k sözcük; lisans `bilge-community-1.0` | bf16 gövde dondurulur + LoRA r=16 (q,k,v,o,gate,up,down) → 11,3M eğitilen; `--grad_ckpt` |

- mmBERT, EVREN'deki `laya`nın tabanıdır (cache_02 notu). ModernBERT'in sınıflandırma havuzu yapılandırmada "mean".
- Bilge'nin uzak kodu (`modeling_llama_bidirect.py`) okundu. Standart Llama'dan tek farkı, nedensel maskenin
  kaldırılması (yalnız dolgu maskeleniyor). `trust_remote_code=True` gerekir. Yüklerken çıkan
  `past_key_values ... not documented` ve `deprecated` uyarıları zararsız. Sentence-Transformers havuzu ortalama.
  Çift girdisi, modelin eğitimdeki `Yönerge: ...\nSorgu: ` biçimiyle kuruluyor (`common.BILGE_PREFIX`).

## Bilge lisansı: uyulması gereken kurallar

Kaynak: HF önbelleğindeki LICENSE (TÜBİTAK Bilge Community License 1.0 = Apache-2.0 + ek şartlar), NOTICE ve
TRADEMARK.md.

1. **Adlandırma.** Bilge'den türetilmiş bir modeli dağıtırsak adı **kendi adımızla başlamalı**. "Bilge" yalnızca
   ikinci sırada, kaynağı belirtmek için geçebilir. `Bilge-` öneki, `-Embedding/-Instruct/-Chat/-VL` gibi resmî
   sonekler ve `-1B` gibi boyut göstergeleri resmî adlandırma düzenini taklit edecek biçimde kullanılamaz.
   - Uygun: `SAYZEK-Bilge-Dogrulayici-TR`, `SAYZEK-Bilge-CacheVerifier`.
   - Uygun değil: `Bilge-Verifier`, `Bilge-1B-Cache`, `Bilge-Embedding-Verifier`.
2. **Atıf.** Türev modelin dağıtımında ve modeli kullanan herkese açık ürün ya da hizmette (ağırlıklar
   dağıtılmasa da) model kartında, belgede ya da "hakkında" sayfasında şu ibare görünür biçimde yer almalı:
   **"Built with Bilge"** (Türkçesi "Bilge ile geliştirilmiştir") ve https://bilge.gov.tr/license bağlantısı.
   Önerilen blok:
   > Built with Bilge — https://bilge.gov.tr/license
   > This model is derived from Bilge-embedding-1B, developed by TÜBİTAK BİLGEM.
3. **Onay ima edilemez.** TÜBİTAK/BİLGEM'in onayladığı, test ettiği ya da sertifikaladığı söylenemez.
   "Bilge" ürünün birincil ya da ikincil markası olarak kullanılamaz.
4. **Kabul edilebilir kullanım.** LICENSE Bölüm 8'deki yasaklar geçerli. İhlal lisansı kendiliğinden sonlandırır.
5. **Çıktılar.** Gömme ve puanlar serbestçe kullanılabilir, başka modelleri eğitmek dahil.
6. SPDX kimliği `Apache-2.0` değil, `bilge-community-1.0`.

## Hat

```
data/tr_cachebench/*.jsonl (SOZLESME şeması; split alanına göre train/dev/test)
   │  train.py: test kilidi denetimi (test_lock.json qid'leri + cache_01 metinleri → varsa DURUR)
   ▼
çapraz kodlayıcı  [önbellekteki ; yeni]  → ortalama havuz → LayerNorm → doğrusal  ─┐
features.py: 14 simetrik biçimbilim özelliği → MLP(14→32→1) ───────────────────────┴→ + → logit → P(aynı cevap)
   │  kayıp: (1−α)·BCE(etiket) + α·BCE(teacher.clef)   (öğretmen yalnız olan satırlarda)
   │  dev AUC ile erken durdurma (eşitlikte dev kaybı); tohum sabit (13)
   ▼
out/<run>/best.pt + config.json    (runs/<run>.json: küçük özet, sürüm denetimine uygun)
   │
evaluate.py → TR-CacheBench test + cache_02 test (build_pairs ile aynı 1351 çift) → results.json, sonuclar.md, scores/
```

- **Kırpma.** Her taraf en çok `--max_side` (128) belirteç tutar: baştan 32, kalanı sondan. Soru kökü ve
  "doğrudur/yanlıştır" gibi kutup işaretleri çoğunlukla sonda olduğu için sondaki belirteçler korunur.
- **Veri artırma.** `--swap_aug` (varsayılan açık) ile (önbellek, sorgu) sırası %50 olasılıkla değiştirilir.
  Bütün özellikler simetrik olduğu için bu güvenli (`features.py` bunu kendi içinde sınıyor).
- **Unicode.** Bütün metinler önce NFC'ye çevrilir (aşağıdaki NFD bulgusuna bakın).
- **`Verifier` sınıfı** (`common.py`), SOZLESME arayüzüne uyar: `Verifier(run_dir).score([(cached, query), ...]) -> np.ndarray`.
  Ürün agent'ı doğrudan kullanabilir.

### Biçimbilim özellikleri (`features.py`, ablasyon: `--features` / `--no-features`)

`analyze.py`'deki seçici `rule_ok`'un alt sinyalleri ayrı özelliklere bölündü. Tanımlar oradan içe aktarılıyor,
böylece iki dosya arasında sapma olmuyor:

| Özellik | Anlamı |
|---|---|
| `sayi_farki_secici`, `sayi_farki_kaba` | iki tarafta da rakam var ve farklı / rakam çoklu kümeleri farklı |
| `kutup_farki`, `olumsuzluk_paritesi_farki`, `dogru_yanlis_yonu_farki` | (doğru−yanlış yönü) × olumsuzluk paritesi ve iki bileşeni ayrı ayrı |
| `kaba_kutup_sayisi_farki` | POLARITY kalıplarından herhangi birinin sayısı farklı |
| `neredeyse_kopya_degisim` | uzun, neredeyse aynı metinde içerik kelimesinin değişmesi |
| `kural_secici_ret`, `kural_kaba_ret` | birleşik kural kararları |
| `kok_jaccard`, `yuzey_jaccard` | Snowball Türkçe kökleri ve yüzey kelimeleri üzerinde Jaccard benzerliği |
| `kok_ayni_ek_farkli` | kökü ortak ama eki farklı kelimelerin oranı (kip, kişi ya da olumsuzluk çekimi) |
| `kok_simetrik_fark`, `uzunluk_orani` | ortak olmayan köklerin payı, uzunluk oranı |

Karşılaştırma kolları: `--base features_only` yalnız bu özelliklerle lojistik regresyon kurar (metin modeli yok).
`kural_nfc`, eğitimsiz seçici kuraldır. cache_02 satırları (`sim`, `kural`, `clef`, `laya`, `reranker`, `glm`,
`kural+clef`) `experiments/cache_02/results.json`'dan okunur.

## Komutlar

Python: `/Users/bb/Projects/sayzek/.venv/bin/python`. Eklenen paket: `peft 0.22.0`. Komutlar bu klasörde çalıştırılır.

```bash
# Duman testi (yapıldı)
python make_smoke.py
python train.py --base mmbert --run smoke_mmbert_feat --data_dir smoke/data --out_root smoke/out --epochs 1 --distill_weight 0.5
python train.py --base mmbert --run smoke_mmbert_nofeat --no-features --data_dir smoke/data --out_root smoke/out --epochs 1
python train.py --base bilge  --run smoke_bilge_feat --data_dir smoke/data --out_root smoke/out --epochs 1 --batch_size 8 --grad_accum 2 --grad_ckpt --distill_weight 0.5
python train.py --base features_only --run smoke_feat_logreg --data_dir smoke/data --out_root smoke/out
python evaluate.py --runs smoke_mmbert_feat smoke_mmbert_nofeat smoke_bilge_feat smoke_feat_logreg \
       --out_root smoke/out --data_dir smoke/data --out_dir smoke --tag DUMAN

# Gerçek veri gelince (data/tr_cachebench/*.jsonl). α=0.5 yalnız teacher.clef dolu satırlar varsa anlamlı.
python train.py --base features_only --run feat_logreg
python train.py --base mmbert --run mmbert_feat_kd   --features    --distill_weight 0.5 --epochs 4
python train.py --base mmbert --run mmbert_nofeat_kd --no-features --distill_weight 0.5 --epochs 4
python train.py --base mmbert --run mmbert_feat      --features    --distill_weight 0   --epochs 4
python train.py --base bilge  --run bilge_feat_kd    --features    --distill_weight 0.5 --epochs 3 --batch_size 8 --grad_accum 4 --grad_ckpt
python train.py --base bilge  --run bilge_nofeat_kd  --no-features --distill_weight 0.5 --epochs 3 --batch_size 8 --grad_accum 4 --grad_ckpt
python evaluate.py --runs feat_logreg mmbert_feat_kd mmbert_nofeat_kd mmbert_feat bilge_feat_kd bilge_nofeat_kd
# Tablo yeniden: python evaluate.py --md_only
```

Tohum varyansı için aynı çalıştırma `--seed 13/14/15` ile tekrarlanmalı. MPS'te tam belirlenimcilik garanti değil.

## Süre ve bellek (duman testi, Apple M3 Pro 18 GB, MPS)

| | mmBERT (b=16, fp32, gömme donuk) | Bilge (b=8×2, bf16 + LoRA, grad ckpt) | yalnız özellik |
|---|---|---|---|
| Eğitim adımı | ~2 sn/adım | ~10 sn/adım | – |
| Tepe MPS belleği (eğitim) | 7,9 GB (gömme açıkken 12,5 GB) | 4,9 GB | – |
| Gecikme b=1, medyan (P95) | 85–88 ms (156–241 ms) | 282 ms (648 ms) | 0,4 ms (CPU) |
| Gecikme b=32, çift başına | 35–42 ms | 191 ms | 0,4 ms |

Gecikmeye belirteçleme ve özellik çıkarımı dahil. Ölçüm makine ısınırken yapıldı, bu yüzden sayılar karamsar
olabilir. Kaba bir tahmin: 10 bin eğitim çifti için mmBERT dönem başına ~20 dakika, Bilge dönem başına ~1,5–2 saat
sürer (duman testindeki adım sürelerinden tahmin). **Uzun eğitim Mac'i ısıtıyor.** Gerçek eğitimin bir GPU'da
(H200 ya da Colab) yapılması önerilir. Kod CUDA'da da çalışır (`common.device()` gerekirse `cuda`'ya genişletilir).

## Bulgular ve riskler

- **NFD Unicode hatası (cache_02'yi etkiliyor).** `data/raw/turkishmmlu` metinlerinin 899/900'ü NFD (ayrışık).
  `analyze.fold()` yalnız birleşik harfleri katladığı için "doğru" → "dog\u0306ru" oluyor ve `DOGRU` gibi
  kalıplar eşleşmiyor. cache_02'de seçici kuralın 1351 kararından 203'ü NFC ile değişiyor: AUC 0,682 → 0,711
  (kaba kural 0,656 → 0,667). cache_02'nin sahibi bu hatayı düzeltmeli. Bu klasörde bütün girdiler NFC'ye çevriliyor.
- **Gecikme hedefi henüz tutmuyor.** mmBERT b=1'de ~85 ms ölçüldü (hedef 10–50 ms). Seçenekler: fp16/bf16
  çıkarım, `--max_side 64`, ONNX/CoreML'e dönüştürme, GPU sunucu, toplu (b=32) çalıştırma. Bilge-1B gecikme
  bütçesine uygun görünmüyor; doğruluğu açıkça üstün çıkarsa öğretmen ya da ikinci aşama olarak kullanılabilir.
- **Dağılım kayması.** Duman verisi yalnız ascii, olumsuzlama ve komşu soru türlerini içeriyor. Bu yüzden cache_02
  sonuçları anlamsız (örneğin yeniden ifadede %1). Gerçek veride yeniden ifade, biçimbilimsel ve yakın farklı
  türlerin yeterince bulunması şart.
- **Damıtma.** `teacher.clef` yalnız bazı satırlarda olursa α, yalnız o satırlarda kullanılır. Duman testindeki öğretmen değeri SAHTE.
- **Test kilidi.** `train.py`, `test_lock.json`'daki qid'leri (id/group içinde `tmmlu-NNNN` olarak) ve cache_01
  metinlerini (NFC + katlama) denetliyor. Grup alanında qid yoksa yalnız metin eşleşmesine dayanır.
- `out/` ve `smoke/out/` büyük ağırlık dosyaları içeriyor (duman testinde ~0,9 GB). **`.gitignore`'a eklenmeli:**
  `experiments/verifier_01/out/` ve `experiments/verifier_01/smoke/out/`.

## Dosyalar

`features.py` (özellikler), `common.py` (veri, kodlama, model, `Verifier`), `train.py`, `evaluate.py`,
`make_smoke.py`, `runs/*.json` (çalıştırma özetleri), `smoke/` (duman verisi, sonuçları ve puanları; raporlanmaz).
