# Pilot Deney 01: TurkishMMLU × EVREN modelleri

- Soru sayısı: 200 (TurkishMMLU, konu × insan-zorluğu tabakalı örneklem)
- Ayarlar: sıfır-atış, `thinking: false`, `temperature: 0`, `max_tokens: 16`, sabit sistem istemi
- Başarısız çağrı: 0

## 1. Model bazında sonuçlar

| Model | Doğruluk | Ort. gecikme (s) | P95 gecikme (s) | Ort. TTFT (s) | Toplam maliyet (CR) | 1000 soru başına (CR) | Önbellekli girdi oranı |
|---|---|---|---|---|---|---|---|
| `gemma-4-31b` | 82.0% | 5.02 | 27.72 | 4.82 | 0.0181 | 0.091 | 0% |
| `qwen3.8-flash-next` | 80.0% | 2.84 | 8.69 | 2.62 | 0.0242 | 0.121 | 0% |
| `deepseek-v4.1-flash` | 74.0% | 5.97 | 17.12 | 5.55 | 0.0323 | 0.161 | 0% |
| `glm-5.3` | 78.0% | 2.68 | 5.48 | 2.28 | 0.2720 | 1.360 | 0% |
| `auto` | 71.0% | 0.50 | 0.71 | 0.34 | 0.0192 | 0.096 | 26% |

## 2. İnsan zorluğuna göre doğruluk

| Model | kolay | orta | zor |
|---|---|---|---|
| `gemma-4-31b` | 94% (n=64) | 81% (n=68) | 72% (n=68) |
| `qwen3.8-flash-next` | 94% (n=64) | 76% (n=68) | 71% (n=68) |
| `deepseek-v4.1-flash` | 86% (n=64) | 72% (n=68) | 65% (n=68) |
| `glm-5.3` | 83% (n=64) | 81% (n=68) | 71% (n=68) |
| `auto` | 81% (n=64) | 66% (n=68) | 66% (n=68) |

## 3. Kahin (oracle) yönlendirme: üst sınır

Her soru, onu doğru cevaplayan **en ucuz** modele gönderilseydi (hiçbiri doğru değilse en ucuz model). Gerçek bir yönlendiricinin ulaşabileceği tavanı gösterir.

| Strateji | Doğruluk | Maliyet (CR) | `glm-5.3`'e göre maliyet |
|---|---|---|---|
| Hep `glm-5.3` | 78.0% | 0.2720 | 100% |
| Hep `gemma-4-31b` | 82.0% | 0.0181 | 7% |
| Hep `qwen3.8-flash-next` | 80.0% | 0.0242 | 9% |
| Hep `deepseek-v4.1-flash` | 74.0% | 0.0323 | 12% |
| **Kahin yönlendirici** | **94.0%** | **0.0291** | **11%** |

Kahinin seçtiği modeller: `gemma-4-31b`: 176, `qwen3.8-flash-next`: 11, `deepseek-v4.1-flash`: 6, `glm-5.3`: 7

## 4. Model temelli zorluk etiketi ile insan zorluğu

Model temelli etiket: **kolay** = en ucuz model (`gemma-4-31b`) doğru; **zor** = `gemma-4-31b` yanlış ama `glm-5.3` doğru; **çözülemez** = ikisi de yanlış.

| İnsan zorluğu | kolay | zor | çözülemez |
|---|---|---|---|
| easy (n=64) | 60 | 2 | 2 |
| medium (n=68) | 55 | 5 | 8 |
| hard (n=68) | 49 | 7 | 12 |

## 5. EVREN `auto` yönlendirmesinin seçimleri

| Seçilen model | Gerekçe başlığı | Adet |
|---|---|---|
| `qwen3-vl-30b` | workload:balanced|picked:qwen3-vl-30b | 200 |

