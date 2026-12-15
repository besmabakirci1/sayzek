# Önbellek pilotu 01: Türkçe anlamsal önbellek, gömme modeli × normalizasyon

- Önbellek: 193 TurkishMMLU sorusu; sorgu: 1351 varyant (772 olumlu, 579 olumsuz)
- IO: isabet oranı (olumlu sorgunun doğru kaynağa isabeti); YIP: yanlış isabet payı (isabetlerin yanlış olanı); OS: olumsuz varyantların isabet etme oranı

## Özet

Top-1 doğru: olumlu sorgunun en yakın komşusu kendi kaynağı mı. En düşük YIP: isabet oranı ≥%50 tutulurken ulaşılabilen en düşük yanlış isabet payı. YIP≤5% sütunu: bu sınırı tutturan eşik yoksa '-'.

| Model | Norm. | Top-1 doğru | En düşük YIP (IO≥50%): τ / IO / YIP / OS | YIP≤5%: τ / IO | ms/sorgu |
|---|---|---|---|---|---|
| `qwen3-embedding-8b` | ham | 98.1% | 0.98 / 51.8% / 29.5% / 28.8% | 1.0 / 0.0% | 103.8 |
| `bilge-1b` | ham | 97.3% | 0.87 / 52.6% / 37.9% / 42.8% | 0.999 / 0.4% | 58.7 |
| `qwen3-embedding-8b` | kucuk | 97.4% | 0.95 / 55.7% / 39.2% / 47.8% | 1.0 / 0.1% | 113.8 |
| `bilge-1b` | kucuk | 95.5% | 0.84 / 58.4% / 40.0% / 51.8% | - / 0.0% | 41.8 |
| `bilge-1b` | ascii | 95.6% | 0.87 / 54.3% / 41.5% / 50.9% | 0.998 / 25.0% | 43.3 |
| `qwen3-embedding-8b` | ascii | 97.5% | 0.95 / 51.7% / 41.6% / 49.1% | 0.997 / 25.0% | 110.8 |
| `bge-m3` | ham | 98.3% | 0.76 / 91.2% / 42.7% / 90.3% | 1.0 / 0.0% | 17.7 |
| `e5-large` | ham | 98.6% | 0.9 / 95.1% / 43.0% / 95.0% | 1.0 / 0.0% | 18.0 |
| `bilge-1b` | ilk5 | 92.1% | 0.76 / 72.5% / 43.3% / 73.7% | - / 0.0% | 37.7 |
| `qwen3-embedding-8b` | kok | 95.6% | 0.89 / 83.4% / 43.6% / 85.5% | - / 0.0% | 103.9 |
| `bilge-1b` | kok | 92.6% | 0.73 / 79.9% / 43.7% / 80.7% | - / 0.0% | 39.6 |
| `bge-m3` | ascii | 96.6% | 0.61 / 91.8% / 43.8% / 94.6% | 0.999 / 25.0% | 14.9 |
| `qwen3-embedding-8b` | ilk5 | 94.8% | 0.86 / 91.1% / 43.8% / 92.7% | - / 0.0% | 92.8 |
| `e5-large` | kucuk | 96.5% | 0.87 / 90.8% / 44.2% / 94.5% | - / 0.0% | 15.6 |
| `bge-m3` | kucuk | 95.3% | 0.58 / 91.3% / 44.4% / 94.8% | - / 0.0% | 15.2 |
| `bge-m3` | kok | 93.9% | 0.57 / 92.0% / 44.8% / 96.2% | - / 0.0% | 13.0 |
| `e5-large` | ascii | 95.1% | 0.89 / 90.2% / 45.1% / 96.4% | 1.0 / 13.6% | 15.3 |
| `bge-m3` | ilk5 | 93.0% | 0.6 / 86.5% / 45.2% / 92.1% | - / 0.0% | 12.8 |
| `e5-large` | kok | 92.6% | 0.87 / 88.7% / 45.5% / 94.3% | - / 0.0% | 13.6 |
| `e5-large` | ilk5 | 91.3% | 0.89 / 81.7% / 46.2% / 91.2% | - / 0.0% | 13.2 |

## Kaynak soruya ortanca kosinüs benzerliği (varyant türüne göre)

✓ isabet etmeli, ✗ etmemeli. ✗ sütunları ✓ sütunlarına yakın ya da yüksekse eşik ayıramaz.

| Model | Norm. | yeniden_ifade ✓ | bicimbilimsel ✓ | ascii ✓ | yakin_farkli ✗ | olumsuzlama ✗ |
|---|---|---|---|---|---|---|
| `bge-m3` | ascii | 0.749 | 0.838 | 1.000 | 0.858 | 0.891 |
| `bge-m3` | ham | 0.846 | 0.957 | 0.945 | 0.927 | 0.949 |
| `bge-m3` | ilk5 | 0.696 | 0.802 | 0.934 | 0.833 | 0.876 |
| `bge-m3` | kok | 0.704 | 0.797 | 0.953 | 0.834 | 0.877 |
| `bge-m3` | kucuk | 0.726 | 0.817 | 0.963 | 0.838 | 0.873 |
| `bilge-1b` | ascii | 0.824 | 0.905 | 1.000 | 0.866 | 0.887 |
| `bilge-1b` | ham | 0.824 | 0.885 | 0.952 | 0.846 | 0.866 |
| `bilge-1b` | ilk5 | 0.775 | 0.860 | 0.974 | 0.849 | 0.907 |
| `bilge-1b` | kok | 0.781 | 0.851 | 0.965 | 0.841 | 0.866 |
| `bilge-1b` | kucuk | 0.801 | 0.868 | 0.969 | 0.839 | 0.859 |
| `e5-large` | ascii | 0.920 | 0.947 | 1.000 | 0.956 | 0.963 |
| `e5-large` | ham | 0.950 | 0.986 | 0.978 | 0.978 | 0.985 |
| `e5-large` | ilk5 | 0.905 | 0.937 | 0.985 | 0.949 | 0.965 |
| `e5-large` | kok | 0.905 | 0.932 | 0.988 | 0.947 | 0.961 |
| `e5-large` | kucuk | 0.906 | 0.931 | 0.989 | 0.940 | 0.955 |
| `qwen3-embedding-8b` | ascii | 0.926 | 0.961 | 1.000 | 0.945 | 0.953 |
| `qwen3-embedding-8b` | ham | 0.964 | 0.990 | 0.993 | 0.967 | 0.969 |
| `qwen3-embedding-8b` | ilk5 | 0.908 | 0.950 | 0.980 | 0.944 | 0.961 |
| `qwen3-embedding-8b` | kok | 0.914 | 0.954 | 0.983 | 0.947 | 0.949 |
| `qwen3-embedding-8b` | kucuk | 0.934 | 0.965 | 0.988 | 0.947 | 0.951 |

## Yüzey değişimi analizi (ham metin)

Değişim: kaynak soruya göre karakter düzeyinde değişim oranı (1 − difflib oranı), ortanca.

| yeniden_ifade | bicimbilimsel | ascii | yakin_farkli | olumsuzlama |
|---|---|---|---|---|
| 55.2% | 25.4% | 3.0% | 11.5% | 9.1% |

Soru bazında: aynı sorunun olumsuz varyantı, biçimbilimsel (olumlu) varyantından daha benzer çıkıyorsa eşik bu ikisini o soruda ayıramaz.

| Model | r(benzerlik, değişim) tümü / olumlu / olumsuz | olumsuzlama > biçimbilimsel | en benzer olumsuz > biçimbilimsel |
|---|---|---|---|
| `qwen3-embedding-8b` | -0.50 / -0.68 / -0.76 | 10% | 35% |
| `bge-m3` | -0.67 / -0.72 / -0.79 | 43% | 63% |
| `e5-large` | -0.68 / -0.73 / -0.78 | 47% | 65% |
| `bilge-1b` | -0.56 / -0.59 / -0.76 | 33% | 54% |
