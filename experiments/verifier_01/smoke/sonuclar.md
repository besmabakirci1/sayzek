# verifier_01: damıtılmış Türkçe doğrulayıcı sonuçları — DUMAN (RAPORLANMAZ)

Ölçütler experiments/cache_02/analyze.py ile birebir aynı: IO = doğru isabet / olumlu sorgu, YIP = yanlış isabet / tüm isabetler; **dürüst** = eşikler bir yarıda seçilip öbür yarıda ölçülür (iki yön ortalaması). Karar: benzerlik ≥ τ **ve** doğrulayıcı ≥ θ.

## cache_02 test kümesi (eğitimde hiç kullanılmadı)

| Doğrulayıcı | AUC | AUC (sim ≥ 0,90) | YIP ≤ %5: dürüst IO / YIP | YIP ≤ %1: dürüst IO / YIP | ms/çift b=1 (medyan) | ms/çift b=32 |
|---|---|---|---|---|---|---|
| Yalnız gömme eşiği (cache_01) *(cache_02/results.json)* | 0.667 | 0.641 | 0.0% / 0.0% | 0.0% / 0.0% | ~0 (yerel) | – |
| Sözcüksel kural, seçici (maliyetsiz) *(cache_02/results.json)* | 0.682 | 0.695 | 0.8% / 20.0% | 0.8% / 20.0% | ~0 (yerel) | – |
| clef (karar modeli) *(cache_02/results.json)* | 0.992 | 0.991 | 96.8% / 4.1% | 74.6% / 1.0% | 1172 (EVREN) | – |
| laya (karar modeli, mmBERT) *(cache_02/results.json)* | 0.724 | 0.719 | 5.5% / 9.8% | 3.0% / 9.5% | 264 (EVREN) | – |
| qwen3-reranker-8b (talimatlı) *(cache_02/results.json)* | 0.934 | 0.931 | 71.6% / 5.4% | 40.5% / 1.2% | 262 (EVREN) | – |
| glm-5.3 hakemi *(cache_02/results.json)* | 0.533 | 0.532 | 6.9% / 3.9% | 4.7% / 0.0% | 3751 (EVREN) | – |
| Kural + clef *(cache_02/results.json)* | 0.890 | 0.892 | 82.8% / 3.1% | 79.0% / 1.3% | 1172 (EVREN) | – |
| Sözcüksel kural, seçici (NFC) | 0.711 | 0.728 | 0.6% / 22.2% | 0.6% / 22.2% | – | – |
| smoke_mmbert_feat (mmbert, özellik var, α=0.5) | 0.551 | 0.542 | 21.5% / 5.6% | 16.7% / 1.5% | 88.3 | 42.33 |
| smoke_mmbert_nofeat (mmbert, özellik yok, α=0.0) | 0.647 | 0.647 | 21.0% / 5.3% | 16.1% / 2.3% | 84.7 | 35.13 |
| smoke_bilge_feat (bilge, özellik var, α=0.5) | 0.492 | 0.485 | 0.8% / 12.5% | 0.8% / 12.5% | 282.0 | 190.96 |
| smoke_feat_logreg (features_only, özellik var, α=0.0) | 0.625 | 0.618 | 5.9% / 7.4% | 1.2% / 17.9% | 0.4 | 0.44 |

Türe göre (dürüst YIP ≤ %5 kararı): olumlu türde (✓) doğru isabet, olumsuz türde (✗) sızma oranı.

| Doğrulayıcı | ascii ✓ | bicimbilimsel ✓ | olumsuzlama ✗ | yakin_farkli ✗ | yeniden_ifade ✓ |
|---|---|---|---|---|---|
| Sözcüksel kural, seçici (NFC) | 2.1% | 0.5% | 0.0% | 1.0% | 0.0% |
| smoke_mmbert_feat (mmbert, özellik var, α=0.5) | 80.8% | 2.6% | 1.6% | 1.8% | 1.3% |
| smoke_mmbert_nofeat (mmbert, özellik yok, α=0.0) | 77.7% | 3.6% | 1.6% | 1.6% | 1.3% |
| smoke_bilge_feat (bilge, özellik var, α=0.5) | 1.6% | 1.6% | 0.0% | 0.5% | 0.0% |
| smoke_feat_logreg (features_only, özellik var, α=0.0) | 23.8% | 0.0% | 0.0% | 2.1% | 0.0% |

## TR-CacheBench test bölmesi

| Doğrulayıcı | AUC | AUC (sim ≥ 0,90) | YIP ≤ %5: dürüst IO / YIP | YIP ≤ %1: dürüst IO / YIP | ms/çift b=1 (medyan) | ms/çift b=32 |
|---|---|---|---|---|---|---|
| Sözcüksel kural, seçici (NFC) | 0.857 | 0.857 | 0.0% / 0.0% | 0.0% / 0.0% | – | – |
| smoke_mmbert_feat (mmbert, özellik var, α=0.5) | 0.909 | 0.909 | 81.7% / 0.0% | 81.7% / 0.0% | 88.3 | 42.33 |
| smoke_mmbert_nofeat (mmbert, özellik yok, α=0.0) | 0.918 | 0.918 | 81.7% / 0.0% | 81.7% / 0.0% | 84.7 | 35.13 |
| smoke_bilge_feat (bilge, özellik var, α=0.5) | 0.714 | 0.714 | 16.7% / 25.0% | 16.7% / 25.0% | 282.0 | 190.96 |
| smoke_feat_logreg (features_only, özellik var, α=0.0) | 0.983 | 0.983 | 81.7% / 0.0% | 81.7% / 0.0% | 0.4 | 0.44 |

Türe göre (dürüst YIP ≤ %5 kararı): olumlu türde (✓) doğru isabet, olumsuz türde (✗) sızma oranı.

| Doğrulayıcı | ascii ✓ | komsu_soru ✗ | kutup_esdeger ✓ | olumsuzlama ✗ |
|---|---|---|---|---|
| Sözcüksel kural, seçici (NFC) | 0.0% | 0.0% | 0.0% | 0.0% |
| smoke_mmbert_feat (mmbert, özellik var, α=0.5) | 90.0% | 0.0% | 0.0% | 0.0% |
| smoke_mmbert_nofeat (mmbert, özellik yok, α=0.0) | 90.0% | 0.0% | 0.0% | 0.0% |
| smoke_bilge_feat (bilge, özellik var, α=0.5) | 20.0% | 10.0% | 0.0% | 9.1% |
| smoke_feat_logreg (features_only, özellik var, α=0.0) | 90.0% | 0.0% | 0.0% | 0.0% |

## Çalıştırma ayrıntıları

| Çalıştırma | Taban | Özellik | α (damıtma) | train/dev | en iyi dev AUC | eğitim süresi | tepe MPS belleği |
|---|---|---|---|---|---|---|---|
| smoke_mmbert_feat | mmbert | var | 0.5 | 94/31 | 1.000 | 0.3 dk | 7.91 GB |
| smoke_mmbert_nofeat | mmbert | yok | 0.0 | 94/31 | 1.000 | 0.3 dk | 7.91 GB |
| smoke_bilge_feat | bilge | var | 0.5 | 94/31 | 0.695 | 1.1 dk | 4.87 GB |
| smoke_feat_logreg | features_only | var | 0.0 | 94/31 | 1.000 | 0.0 dk | – GB |

Not: `Sözcüksel kural (NFC)` satırı analyze.py'deki seçici kuralın girdileri Unicode NFC'ye çevrilerek hesaplanmış hâlidir. TurkishMMLU ham metni NFD olduğu için cache_02/results.json'daki `kural` satırında bazı kalıplar kaçıyor (bkz. README).
