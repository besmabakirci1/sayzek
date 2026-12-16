# Önbellek pilotu 01: Türkçe anlamsal önbellek, gömme modeli × normalizasyon (NFC düzeltilmiş)

> TurkishMMLU kaynak metinleri NFD Unicode biçimindeydi; varyantların çoğu NFC. Bu dosyada tüm metinler NFC'ye çevrildi ve ascii varyantları yeniden üretildi. Düzeltilmemiş sonuçlar: sonuclar.md.

- Önbellek: 193 TurkishMMLU sorusu; sorgu: 1351 varyant (772 olumlu, 579 olumsuz)
- IO: isabet oranı (olumlu sorgunun doğru kaynağa isabeti); YIP: yanlış isabet payı (isabetlerin yanlış olanı); OS: olumsuz varyantların isabet etme oranı

## Özet

Top-1 doğru: olumlu sorgunun en yakın komşusu kendi kaynağı mı. En düşük YIP: isabet oranı ≥%50 tutulurken ulaşılabilen en düşük yanlış isabet payı. YIP≤5% sütunu: bu sınırı tutturan eşik yoksa '-'.

| Model | Norm. | Top-1 doğru | En düşük YIP (IO≥50%): τ / IO / YIP / OS | YIP≤5%: τ / IO | ms/sorgu |
|---|---|---|---|---|---|
| `qwen3-embedding-8b` | ham | 98.1% | 0.97 / 62.8% / 36.6% / 48.4% | 1.0 / 0.0% | 39.9 |
| `qwen3-embedding-8b` | kucuk | 98.8% | 0.97 / 52.1% / 36.9% / 40.6% | 1.0 / 0.0% | 38.3 |
| `qwen3-embedding-8b` | ascii | 98.3% | 0.97 / 50.0% / 38.9% / 42.5% | 0.998 / 25.3% | 39.5 |
| `qwen3-embedding-8b` | kok | 97.2% | 0.87 / 94.6% / 43.5% / 95.7% | 1.0 / 0.0% | 38.1 |
| `qwen3-embedding-8b` | ilk5 | 96.9% | 0.86 / 94.9% / 43.7% / 96.5% | - / 0.0% | 36.6 |

## Kaynak soruya ortanca kosinüs benzerliği (varyant türüne göre)

✓ isabet etmeli, ✗ etmemeli. ✗ sütunları ✓ sütunlarına yakın ya da yüksekse eşik ayıramaz.

| Model | Norm. | yeniden_ifade ✓ | bicimbilimsel ✓ | ascii ✓ | yakin_farkli ✗ | olumsuzlama ✗ |
|---|---|---|---|---|---|---|
| `qwen3-embedding-8b` | ascii | 0.944 | 0.984 | 1.000 | 0.965 | 0.964 |
| `qwen3-embedding-8b` | ham | 0.964 | 0.991 | 0.988 | 0.968 | 0.969 |
| `qwen3-embedding-8b` | ilk5 | 0.930 | 0.979 | 0.976 | 0.966 | 0.982 |
| `qwen3-embedding-8b` | kok | 0.933 | 0.980 | 0.976 | 0.966 | 0.965 |
| `qwen3-embedding-8b` | kucuk | 0.952 | 0.987 | 0.987 | 0.964 | 0.961 |
