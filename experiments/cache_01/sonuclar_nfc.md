# Önbellek pilotu 01: Türkçe anlamsal önbellek, gömme modeli × normalizasyon (NFC düzeltilmiş)

> TurkishMMLU kaynak metinleri NFD Unicode biçimindeydi; varyantların çoğu NFC. Bu dosyada tüm metinler NFC'ye çevrildi ve ascii varyantları yeniden üretildi. Düzeltilmemiş sonuçlar: sonuclar.md.

- Önbellek: 193 TurkishMMLU sorusu; sorgu: 1351 varyant (772 olumlu, 579 olumsuz)
- IO: isabet oranı (olumlu sorgunun doğru kaynağa isabeti); YIP: yanlış isabet payı (isabetlerin yanlış olanı); OS: olumsuz varyantların isabet etme oranı

## Özet

Top-1 doğru: olumlu sorgunun en yakın komşusu kendi kaynağı mı. En düşük YIP: isabet oranı ≥%50 tutulurken ulaşılabilen en düşük yanlış isabet payı. YIP≤5% sütunu: bu sınırı tutturan eşik yoksa '-'.

| Model | Norm. | Top-1 doğru | En düşük YIP (IO≥50%): τ / IO / YIP / OS | YIP≤5%: τ / IO | ms/sorgu |
|---|---|---|---|---|---|
| `bilge-1b` | ham | 98.3% | 0.91 / 57.9% / 36.0% / 43.2% | 1.0 / 0.0% | 45.1 |
| `qwen3-embedding-8b` | ham | 98.1% | 0.97 / 62.8% / 36.6% / 48.4% | 1.0 / 0.0% | 39.9 |
| `qwen3-embedding-8b` | kucuk | 98.8% | 0.97 / 52.1% / 36.9% / 40.6% | 1.0 / 0.0% | 38.3 |
| `bilge-1b` | kucuk | 98.3% | 0.88 / 75.9% / 37.3% / 59.9% | - / 0.0% | 40.8 |
| `qwen3-embedding-8b` | ascii | 98.3% | 0.97 / 50.0% / 38.9% / 42.5% | 0.998 / 25.3% | 39.5 |
| `bilge-1b` | ascii | 97.7% | 0.92 / 51.4% / 40.3% / 46.3% | 0.998 / 25.0% | 43.5 |
| `bge-m3` | ham | 98.3% | 0.71 / 93.9% / 42.8% / 93.4% | 1.0 / 0.0% | 19.3 |
| `bge-m3` | kucuk | 98.4% | 0.63 / 96.9% / 43.0% / 96.7% | - / 0.0% | 14.9 |
| `bilge-1b` | kok | 96.2% | 0.73 / 93.7% / 43.1% / 93.3% | 1.0 / 0.0% | 37.8 |
| `bge-m3` | ascii | 97.8% | 0.64 / 95.6% / 43.1% / 95.9% | 0.999 / 25.0% | 15.4 |
| `e5-large` | ham | 98.4% | 0.88 / 97.2% / 43.3% / 97.9% | 1.0 / 0.0% | 20.3 |
| `e5-large` | kucuk | 98.6% | 0.87 / 98.4% / 43.5% / 99.5% | - / 0.0% | 15.5 |
| `qwen3-embedding-8b` | kok | 97.2% | 0.87 / 94.6% / 43.5% / 95.7% | 1.0 / 0.0% | 38.1 |
| `bilge-1b` | ilk5 | 96.0% | 0.74 / 91.1% / 43.5% / 92.6% | - / 0.0% | 37.5 |
| `e5-large` | ascii | 97.3% | 0.91 / 93.3% / 43.7% / 95.9% | 1.0 / 15.3% | 15.8 |
| `qwen3-embedding-8b` | ilk5 | 96.9% | 0.86 / 94.9% / 43.7% / 96.5% | - / 0.0% | 36.6 |
| `bge-m3` | ilk5 | 96.4% | 0.57 / 96.1% / 44.8% / 99.8% | - / 0.0% | 13.1 |
| `bge-m3` | kok | 96.2% | 0.68 / 90.9% / 44.8% / 96.7% | - / 0.0% | 13.0 |
| `e5-large` | kok | 96.5% | 0.88 / 95.2% / 44.8% / 99.5% | 1.0 / 0.0% | 13.4 |
| `e5-large` | ilk5 | 94.8% | 0.9 / 91.2% / 45.3% / 97.9% | - / 0.0% | 12.9 |

## Kaynak soruya ortanca kosinüs benzerliği (varyant türüne göre)

✓ isabet etmeli, ✗ etmemeli. ✗ sütunları ✓ sütunlarına yakın ya da yüksekse eşik ayıramaz.

| Model | Norm. | yeniden_ifade ✓ | bicimbilimsel ✓ | ascii ✓ | yakin_farkli ✗ | olumsuzlama ✗ |
|---|---|---|---|---|---|---|
| `bge-m3` | ascii | 0.814 | 0.930 | 1.000 | 0.936 | 0.953 |
| `bge-m3` | ham | 0.846 | 0.957 | 0.871 | 0.927 | 0.949 |
| `bge-m3` | ilk5 | 0.783 | 0.924 | 0.837 | 0.938 | 0.969 |
| `bge-m3` | kok | 0.790 | 0.919 | 0.858 | 0.940 | 0.952 |
| `bge-m3` | kucuk | 0.846 | 0.951 | 0.889 | 0.932 | 0.936 |
| `bilge-1b` | ascii | 0.866 | 0.953 | 1.000 | 0.916 | 0.906 |
| `bilge-1b` | ham | 0.911 | 0.963 | 0.892 | 0.904 | 0.887 |
| `bilge-1b` | ilk5 | 0.852 | 0.957 | 0.910 | 0.923 | 0.966 |
| `bilge-1b` | kok | 0.856 | 0.949 | 0.903 | 0.919 | 0.920 |
| `bilge-1b` | kucuk | 0.906 | 0.964 | 0.906 | 0.911 | 0.888 |
| `e5-large` | ascii | 0.946 | 0.980 | 1.000 | 0.981 | 0.981 |
| `e5-large` | ham | 0.950 | 0.986 | 0.952 | 0.978 | 0.985 |
| `e5-large` | ilk5 | 0.935 | 0.980 | 0.958 | 0.981 | 0.989 |
| `e5-large` | kok | 0.934 | 0.976 | 0.952 | 0.982 | 0.986 |
| `e5-large` | kucuk | 0.951 | 0.985 | 0.961 | 0.979 | 0.980 |
| `qwen3-embedding-8b` | ascii | 0.944 | 0.984 | 1.000 | 0.965 | 0.964 |
| `qwen3-embedding-8b` | ham | 0.964 | 0.991 | 0.988 | 0.968 | 0.969 |
| `qwen3-embedding-8b` | ilk5 | 0.930 | 0.979 | 0.976 | 0.966 | 0.982 |
| `qwen3-embedding-8b` | kok | 0.933 | 0.980 | 0.976 | 0.966 | 0.965 |
| `qwen3-embedding-8b` | kucuk | 0.952 | 0.987 | 0.987 | 0.964 | 0.961 |
