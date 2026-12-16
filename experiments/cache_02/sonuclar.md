# Önbellek pilotu 02: hazır doğrulayıcılar Türkçe önbellek isabetini düzeltebiliyor mu?

- Veri: cache_01'in 1351 sorgusu (772 olumlu, 579 olumsuz); aday = `qwen3-embedding-8b` (ham) ile en yakın önbellek sorusu.
- Etiket: olumlu varyant ve aday kendi kaynağı ise "isabet etmeli" (757 çift).
- Karar: benzerlik ≥ τ **ve** doğrulayıcı puanı ≥ θ. IO: isabet oranı; YIP: yanlış isabet payı.
- **Dürüst**: (τ, θ) kaynak soruların yarısında seçildi, öbür yarısında ölçüldü (iki yön ortalaması). **İyimser**: aynı veride seçilip ölçüldü (üst sınır).

## Özet

| Doğrulayıcı | AUC (tümü) | AUC (sim ≥ 0,90) | YIP ≤ %5: dürüst IO / YIP | YIP ≤ %5: iyimser IO | YIP ≤ %1: dürüst IO / YIP | ms/çağrı (medyan) | CR / 1000 çağrı |
|---|---|---|---|---|---|---|---|
| Yalnız gömme eşiği (cache_01) | 0.667 | 0.641 | 0.0% / 0.0% | 0.1% | 0.0% / 0.0% | 0 | 0 |
| Sözcüksel kural, kaba (maliyetsiz) | 0.667 | 0.670 | 0.6% / 22.2% | 0.0% | 0.6% / 22.2% | 0 | 0 |
| Sözcüksel kural, seçici (maliyetsiz) | 0.711 | 0.728 | 0.6% / 22.2% | 0.0% | 0.6% / 22.2% | 0 | 0 |
| qwen3-reranker-8b (talimatlı) | 0.934 | 0.931 | 71.6% / 5.4% | 71.6% | 40.5% / 1.2% | 262 | 0.100 |
| clef (karar modeli) | 0.992 | 0.991 | 96.8% / 4.1% | 96.9% | 74.6% / 1.0% | 1172 | 0.232 |
| laya (karar modeli, mmBERT) | 0.724 | 0.719 | 5.5% / 9.8% | 3.0% | 3.0% / 9.5% | 264 | 0.164 |
| glm-5.3 hakemi | 0.633 | 0.631 | 21.1% / 5.2% | 19.4% | 5.6% / 2.7% | 3282 | 1.608 |
| deepseek-v4.1-flash hakemi | 0.951 | 0.950 | 90.7% / 2.0% | 90.7% | 25.5% / 1.2% | 4425 | 0.175 |
| Kural + clef | 0.866 | 0.869 | 78.6% / 4.6% | 78.6% | 71.1% / 0.9% | 0 | 0 |
| Kural + reranker | 0.848 | 0.851 | 67.5% / 5.2% | 67.7% | 43.5% / 3.2% | 0 | 0 |

## Varyant türüne göre (iyimser YIP ≤ %5 çalışma noktası)

Olumlu türlerde (✓) doğru isabet oranı yüksek, olumsuz türlerde (✗) sızma oranı düşük olmalı.

| Doğrulayıcı | τ / θ | yeniden_ifade ✓ | bicimbilimsel ✓ | ascii ✓ | yakin_farkli ✗ | olumsuzlama ✗ |
|---|---|---|---|---|---|---|
| Yalnız gömme eşiği (cache_01) | 0.7 / 1.00 | 0% | 0% | 1% | 0% | 0% |
| qwen3-reranker-8b (talimatlı) | 0.83 / 0.55 | 69% | 76% | 73% | 7% | 2% |
| clef (karar modeli) | 0.83 / 0.29 | 96% | 95% | 100% | 8% | 2% |
| laya (karar modeli, mmBERT) | 0.996 / 0.93 | 0% | 7% | 5% | 0% | 0% |
| glm-5.3 hakemi | 0.97 / 1.00 | 11% | 25% | 31% | 0% | 3% |
| deepseek-v4.1-flash hakemi | 0.7 / 1.00 | 88% | 89% | 98% | 2% | 3% |
| Kural + clef | 0.81 / 0.24 | 77% | 76% | 84% | 6% | 0% |
| Kural + reranker | 0.86 / 0.48 | 63% | 70% | 75% | 7% | 0% |

glm-5.3 ile deepseek-v4.1-flash hakemlerinin uyumu: 62.0%.

## Gecikme ve maliyet: hat senaryoları

Her sorgu için kaynak sorusunun pilot_01'de `glm-5.3`'e sorulduğunda ölçülen gerçek gecikmesi ve token maliyeti kullanıldı (1351 sorgu). `clef` süresi her çift için ölçülen değer. Karar: `clef`, YIP ≤ %5 hedefi, dürüst kalibrasyon. Gömme süresi 104 ms (cache_01). Pilottaki cevaplar kısa (tek şık) olduğu için LLM gecikmesi düşük; uzun cevaplarda önbelleğin gecikme kazancı daha büyük olur.

| Senaryo | Ortalama gecikme | Medyan | P95 | Göreli maliyet | Önbellek kaynaklı yanlış cevap |
|---|---|---|---|---|---|
| Önbelleksiz (her sorgu glm-5.3'e) | 2.71 sn | 2.25 sn | 5.56 sn | 100% | 0.0% |
| Seri: gömme → clef → (ret ise) LLM | 2.72 sn | 1.65 sn | 6.34 sn | 60% | 2.4% |
| Paralel: clef ile LLM aynı anda, isabette LLM iptal | 2.25 sn | 1.47 sn | 5.00 sn | 117% | 2.4% |
| Damıtılmış küçük doğrulayıcı (varsayım: clef kalitesi, 30 ms) | 1.36 sn | 0.13 sn | 4.90 sn | 43% | 2.4% |

İsabet (önbellekten dönen) sorgu oranı: 57.7%. Paralel senaryoda isabet olan sorgularda iptal edilen LLM çağrısının girdi token'larının tamamı ve çıktı token'larının `clef` süresine düşen kesri faturalanmış sayıldı (EVREN'in iptal faturalaması henüz ölçülmedi).
