# Literatür Boşluğu (Research Gap) Analizi

**Tarih:** 15 Aralık 2026 (düzeltme: 16 Aralık 2026)
**Tez:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu

## Yöntem

İki aşamada yapıldı:

1. **Makale okuma.** 153 makalelik taramadan ([`3_tum_makaleler.md`](3_tum_makaleler.md)) 37 temel makale tam metin okundu:
   - Yönlendirme: 13 makale (2 survey dahil)
   - Basamaklı çağrı: 11 makale
   - Anlamsal önbellek: 13 makale

   Her makale için aynı sorular cevaplandı:
   - Karar birimi nedir (sorgu / tur / ajan adımı)?
   - Hangi dillerde değerlendirilmiş?
   - Maliyet modeli nasıl? Önbellekli girdi fiyatı, değişken fiyat ve yük var mı?
   - Gecikme ölçülmüş mü? Ortalama mı, P95 mi?
   - Hata kaynakları ayrıştırılmış mı?
   - Yazarlar hangi sınırlılıkları belirtmiş?
2. **Güncel çalışma taraması.** 2024–2026 ön baskıları (arXiv, ACL, OpenReview, GitHub) tarandı. Amaç, tezin özgünlük iddialarını çürütebilecek çalışmaları bulmaktı.

> **Düzeltme (16 Aralık 2026):** İlk sürümde C3 "açık" sayılmış ve "doğrulamalı anlamsal önbellek" ana katkı olarak sunulmuştu. Bu yanlıştı: önbellek isabetini ayrı bir modelle doğrulamak İngilizce için 2025–2026'da yoğun biçimde çalışıldı (vCache, Krites, Redis'in önbelleğe özel modelleri, Xin ve Abouelseoud 2026). C3 satırı ve Bölüm 3'teki 1. katkı buna göre düzeltildi. Açık kalan kısım Türkçe ve biçimbilim boyutu. Ayrıntılar: [`6_fikri_genisletme.md`](6_fikri_genisletme.md), Bölüm 2.1.

> **Uyarı:** Bölüm 3'teki 2026 ön baskılarının çoğu yalnızca özet (abstract) düzeyinde doğrulandı. Hakemli değiller. Tezde atıf yapmadan önce arXiv numaraları ve iddiaları tam metinden yeniden kontrol edilmeli.

---

## 1. Temel literatürdeki ortak varsayımlar (okunan 37 makale)

Bu tablodaki değerler, okunan makalelerin kendilerinde yazanlara dayanır. "Yok" ifadesi, ilgili makale setinde hiç ele alınmadığı anlamına gelir.

| Eksen | Yönlendirme (13) | Basamaklı çağrı (11) | Anlamsal önbellek (13) |
|---|---|---|---|
| **Karar birimi** | Tamamı tek sorgu (Shnitzer: tüm görev). Ajan adımı yalnızca survey'lerde "açık problem" olarak geçiyor. | Tamamı tek sorgu. Dekoninck SWE-Bench ajanlarını bütün olarak ele alıyor, adım düzeyinde değil. | Çoğu tek sorgu. GenCache ajan eylemlerini önbellekliyor. |
| **Dil** | İngilizce. IRT-Router ve MixLLM'de Çince var. Türkçe ya da eklemeli dil yok. | İngilizce. Gupta vd.'de Fince (eklemeli) var ama morfoloji analizi yapılmamış. Türkçe yok. | Tamamı İngilizce ya da dil belirtilmemiş. |
| **Maliyet modeli** | Sabit token fiyatı ya da çağrı oranı. 11 yöntem makalesinin hiçbirinde "cache" kelimesi geçmiyor. | Sabit fiyat. Tırmanmada istem yeniden ödeniyor ama ön ek önbelleği kaybı modellenmiyor. | Maliyet çoğunlukla "kaçınılan API çağrısı". Sağlayıcının önbellekli girdi indirimi hiç modellenmemiş. |
| **Değişken fiyat / canlı yük** | Değişken fiyat yok. MixLLM'de yük simülasyonla modellenmiş. | Yok. | Category-Aware'de yüke göre eşik var, ama yalnız teorik. |
| **Gecikme ölçümü** | Ortalama ya da hiç ölçülmemiş. **P95 hiçbir makalede yok.** | Ortalama ya da yok. **P95 yok.** Yue vd. tırmanma gecikmesini sınırlılık olarak belirtiyor. | Ortalama, ya da isabet ile ıska karşılaştırması. P95 yok. |
| **Değerlendirme ortamı** | Neredeyse tamamı kaydedilmiş çıktılar üzerinde çevrimdışı. | Çevrimdışı. | Çoğu sentetik iş yükü. SCALM ve Krites gerçek log kullanıyor. |
| **Yönlendirme + önbellek birlikte** | Yok. | FrugalGPT bir "completion cache" öneriyor ama değerlendirmiyor. | Category-Aware'de yalnızca teorik. |
| **Hata ayrıştırması** | Sistematik değil. Shnitzer tahmin hatasını, CARROT doğruluk ve maliyet tahmini payını kısmen ayırıyor. | Kısmi. Jitkrittum'da teorik ve görüntü verisinde. Soiffer'de oracle eğrileri. | Kısmi. GenCache yanlış isabeti ayırıyor. Uçtan uca doğruluk kaybını önbellek ve yönlendirme arasında bölen çalışma yok. |
| **Normalleştirme** | – | – | Yalnızca stop-word çıkarma (SCALM; false hit ölçülmemiş). Kök bulma ya da lemmatizasyon hiç denenmemiş. |
| **Zor negatifler** | – | – | Kısmi. Zhu vd.'de tek bir sayı değişimi örneği var. GPTCache'te "zıt anlamlı" çiftler var. Olumsuzluk, sayı ve tarih değişimlerinden sistematik bir set kuran çalışma yok. |
| **Bütçe duyarlı yapılandırma** | Maliyet ağırlığı λ ile. | **Var:** FrugalGPT, C3PO (konformal garanti), Dekoninck (B bütçesi altında optimal). Hepsi sabit fiyatlı. Gecikme bütçesi ile değişken fiyat birlikte yok. | Eşik tarama. Krites'te hata bütçesi var. |

**Makalelerin kendi belirttiği açık problemler:**

- **Hybrid LLM** (s.15): Yük dengeleme ve N modele genişletme.
- **RouterBench** (s.8–9): Gecikme ve verimi ekleme, düşük kaynaklı diller.
- **LLM Bandit** (s.8): Gerçekte maliyetin sabit olmadığını kabul ediyor.
- **Chang vd. 2026 survey** (s.31): Önbellek davranışı ve hız sınırı duyarlılığına dair ortak ölçütlerin eksik olduğunu söylüyor. Bu yüzden laboratuvar benchmark'ları üretim davranışını öngörmeyebilir. Aynı survey literatür aramasını yalnızca İngilizce yaptığını da belirtiyor.
- **Varangot-Reille vd. 2026 survey**: Hattın her adımını bir yönlendirme noktası olarak görmeyi ve yönlendiricinin kaynak durumuna uyum sağlamasını öneriyor.

---

## 2. Güncel çalışmalar (2025–2026): özgünlük iddialarının durumu

| # | İddia | Durum | Örtüşen çalışmalar | Kalan boşluk |
|---|---|---|---|---|
| C1 | Ajan adımında model değiştirince ön ek önbelleğinin kaybı ve yönlendirme kararına "önbellek yakınlığı" maliyetinin eklenmesi | **Büyük ölçüde kapsanmış** | ShadowPrefill (arXiv 2611.13176), "Whose turn is it?" (2610.19292), MultiTurnRoute (2611.10848, NeurIPS 2026), TurnCost (2610.15093), Unified AI Gateway (2609.06940) | Bu maliyeti *gerçek sağlayıcı indirimleri, yoğun saat fiyatı ve anlık yükle birlikte* hesaba katan ve canlı ortamda değerlendirilen adım düzeyinde bir yönlendirici yok. Türkçe yok. Anlamsal önbellek ile birlikte değerlendirilmemiş. |
| C2 | Anlamsal önbellek ile sağlayıcının ön ek önbelleği arasındaki etkileşim ve fiyatlandırma | **Açık** | Yalnızca fiyat tarafı: TurnCost, Cache-Aware Prompt Compression (2607.15516). Yalnızca anlamsal tarafı: When Semantic Caches Lie, SafeCache (2611.10418), vLLM Semantic Router | İki katmanın birlikte maliyet modeli yok. Örneğin anlamsal isabet modeli çağırmadığı için bir sonraki adımda ön ek önbelleği soğuk kalabilir; bu etki ölçülmemiş. |
| C3 | Eklemeli dilde biçimbilim farkındalıklı, doğrulamalı anlamsal önbellek | **Doğrulama kapsanmış; Türkçe ve biçimbilim boyutu açık** | Doğrulamalı önbellek (İngilizce): vCache (ICLR 2026), Krites (Apple, 2602.13165), Xin ve Abouelseoud (2611.40702; ince ayarlı doğrulayıcının hazır olanlardan çok daha iyi olduğunu gösteriyor), Redis'in önbelleğe özel gömme modelleri ve ölçütleri (Baral vd., 2606.19719). Komşu çalışmalar: amaç kanonikleştirme (2602.18922, 2602.19811). İngilizcede olumsuzluk ve sayı değişimiyle önbelleğin yanıldığını gösterenler (When Semantic Caches Lie, SafeCache, Zhu vd.). | İsabeti bir doğrulayıcıyla denetleme fikri yeni değil. Açık olan: Türkçe ya da başka bir eklemeli dil için eğitilmiş doğrulayıcı ve önbellek gömmesi, biçimbilimsel bilginin (olumsuzluk, kip, kişi eki) doğrulayıcıya özellik olarak verilmesi ve bunun isabet ile false hit oranına etkisinin ölçülmesi. Kök bulma ile normalleştirmenin gömme girdisi olarak etkisi cache_01'de ölçüldü: zarar verdi. |
| C4 | Değişken fiyat ve anlık yük altında bütçe duyarlı yapılandırma seçimi | **Kısmen kapsanmış** | Modeller arası canlı yük: BEAR / Mind the Delay (2607.18253), RouteBalance (2606.17949). Çevrimiçi bütçe: BARouter (WWW '26). Aynı model için değişen sağlayıcı piyasası: FACET (2609.37902). Sabit fiyatla bütçe: C3PO, FrugalGPT, Dekoninck. | Yoğun saat (×2) fiyatı, önbellekli girdi indirimi, canlı yük ve farklı kalitedeki modeller arası seçim aynı anda ele alınmamış. Platformun kendi yük temelli `auto` yönlendirmesiyle karşılaştırma da yok. |
| C5 | Uçtan uca doğruluk kaybının bileşenlere ayrıştırılması: önbellek false hit'i, yönlendirme hatası, kaçırılan tırmanma | **Açık** | Yalnızca önbellek için: When Semantic Caches Lie, SafeCache, GenCache. Yalnızca yönlendirme ve basamak için kısmi: Shnitzer, Jitkrittum, Soiffer. | Önbellek, yönlendirici ve basamaklı çağrının birleştiği bir hatta kaybı bu bileşenlere bölen çalışma yok. |
| C6 | Türkçe LLM yönlendirme ya da anlamsal önbellek | **Açık** | Akademik çalışma bulunamadı. Yalnızca 15 sorguluk bir GitHub hobi prototipi var (atıf yapılamaz). | Tamamen açık. |

---

## 3. Sonuç: tezin konumlandırılması

**Ana katkılar (literatürde açık):**

1. **(C3) Türkçe için biçimbilim farkındalıklı, doğrulamalı anlamsal önbellek.**
   - Doğrulamalı önbellek tek başına özgün değil (bkz. C3 satırı). Katkı, doğrulayıcının ve önbellek gömmesinin Türkçe zor negatiflerle eğitilmesi ve biçimbilimin doğrulayıcıya özellik olarak katılması.
   - Karşılaştırılacak yaklaşımlar: ham gömme, kök bulma, anlam taşıyan ekleri (olumsuzluk, zaman, kişi) koruyan normalleştirme, sabit eşik, girdi başına eşik (vCache tarzı), hazır reranker ile doğrulama, LLM hakemi (Krites tarzı), ince ayarlı Türkçe doğrulayıcı.
   - Ölçülecekler: isabet oranı **ve** false hit oranı.
   - Kullanılacak veri: sistematik zor negatif seti (olumsuzluk, sayı ve tarih değişimi, aynı kök farklı niyet).
2. **(C5) Birleşik hatta doğruluk kaybının ayrıştırılması.** Önbellek false hit'i, yönlendirme hatası, kaçırılan tırmanma ve düşünme bütçesinin yetmemesi ayrı ayrı nicelendirilecek. Yöntem: her bileşeni tek tek kapatarak (ablasyon) etkisini ölçmek ve kahin (oracle) karşılaştırmaları.
3. **(C2) İki katmanlı önbellek ekonomisi.** Anlamsal önbellek ile sağlayıcının ön ek önbelleğinin etkileşimi gerçek fiyatlarla ölçülecek. EVREN'de önbellekli girdi, modele göre 5 ile 50 kat arasında daha ucuz.
4. **(C6) Türkçe değerlendirme.** İlk Türkçe yönlendirme ve anlamsal önbellek çalışması. Kullanılacak veriler: TurkishMMLU (insan zorluk etiketli), TR-Mevzuat-SC (belgeye dayalı soru-cevap), TR-CBS-Komut (komut varyantları).

**Destekleyici katkılar (kısmen kapsanmış; yeni çalışmalara atıf yapılarak konumlandırılacak):**

5. **(C4) Gerçek bir ulusal altyapıda bütçe duyarlı seçim.** Yoğun saatte fiyat ×2, canlı yük ve önbellek indirimi birlikte ele alınacak. Karşılaştırma noktaları: EVREN `auto` (yük temelli), BEAR / RouteBalance tarzı yük farkındalıklı yönlendirme, C3PO / FrugalGPT tarzı bütçe yöntemleri.
6. **(C1) Önbellek yakınlığı maliyeti.** Bu artık yeni bir *içgörü* değil (ShadowPrefill, "Whose turn is it?", MultiTurnRoute, TurnCost). Tezde yönlendirme kararının bir *bileşeni* olarak kullanılacak ve bu çalışmalara atıf yapılacak. Katkı, bu maliyetin gerçek ağ geçidi fiyatlarıyla ve anlamsal önbellekle birlikte değerlendirilmesi olur.

**Pilot deneyden destekleyici gözlemler** ([`raporlar/pilot_01_notlar.md`](../raporlar/pilot_01_notlar.md)):

- EVREN `auto` sorgu zorluğuna bakmıyor: 200 isteğin 200'ünü aynı modele gönderdi.
- Kahin yönlendirme, amiral modelin maliyetinin %11'iyle %94 doğruluğa ulaşıyor. Amiral model tek başına %78'de kalıyor.
- En ucuz modelin P95 gecikmesi en yüksek çıktı (27,7 sn), yani gecikme fiyattan bağımsız ve yüke bağlı.
- Ön ek önbelleği isabeti modele göre çok farklı: bir modelde 199/200, diğer dördünde 0/200.

**Önerilen tez cümlesi (güncellenmiş):**

> Bu çalışma, Türkçe çok modelli ajan hatları için zorluk temelli yönlendirme, güven eşikli basamaklı çağrı ve Türkçe biçimbilim farkındalıklı, doğrulamalı bir anlamsal önbelleği tek bir hatta birleştirmektedir. Sistem, ulusal EVREN altyapısında önbellekli girdi indirimi, yoğun saat fiyatı ve canlı yük altında gerçek maliyet ve P95 gecikme ile değerlendirilmektedir. Uçtan uca doğruluk kaybı önbellek false hit'i, yönlendirme hatası ve kaçırılan tırmanma bileşenlerine ayrıştırılmaktadır.

---

## Ek: 2025–2026 ön baskıları (atıf öncesi doğrulanacak)

| Çalışma | Kaynak | İlgili iddia |
|---|---|---|
| ShadowPrefill: Keeping Your Next Model Warm for Per-Step Model Routing in Agentic LLM Serving (Qiu vd.) | arXiv 2611.13176 | C1 |
| Whose turn is it? Context-guided model routing for stateful agents (Parashar vd.) | arXiv 2610.19292 | C1 |
| MultiTurnRoute: A Platform for Building and Evaluating Multi-Turn LLM Routers (Xue vd.) | arXiv 2611.10848, NeurIPS 2026 | C1 |
| TurnCost: Turns, Not Observations: Cache-Aware Loop Engineering for Coding Agents (Kumar ve Pandey) | arXiv 2610.15093 | C1, C2 |
| Unified AI Gateway: Joint Model Routing and KV Cache Management (Lu vd.) | arXiv 2609.06940 | C1, C4 |
| Routing and Cache Retention for Multi-Turn LLM Inference (PARK; Miao vd.) | arXiv 2611.34584 | C1, C4 (aynı modelin kopyaları) |
| Mind the Delay: Latency-aware Query Routing for Heterogeneous LLM Pools (BEAR; Patel vd.) | arXiv 2607.18253 | C4 |
| RouteBalance: Fused Model Routing and Load Balancing (Da ve Kalyvianaki) | arXiv 2606.17949 | C4 |
| BARouter: A Budget-adaptive Online LLM Router Framework (Zu vd.) | WWW '26, doi:10.1145/3774904.3792725 | C4 |
| You Cannot Pick a Provider From the Price List (FACET; He vd.) | arXiv 2609.37902 | C4 |
| Not All Tokens Are Equal: Inflation-Aware Routing for Agentic LLM Systems (Fu vd.) | arXiv 2608.13571 | Ajan yönlendirme (önbellek yok) |
| AgentRouter: Heterogeneous Model Routing for Multi-Step Agentic Workflows (Paul ve Nandy) | arXiv 2609.22951 | Adım düzeyinde yönlendirme için karşılaştırma noktası (önbellek yok) |
| vCache: Verified Semantic Prompt Caching | arXiv 2502.03771, ICLR 2026 | C3 (doğrulamalı önbellek) |
| Asynchronous Verified Semantic Caching for Tiered LLM Architectures (Krites; Singh vd., Apple) | arXiv 2602.13165 | C3 (doğrulamalı önbellek) |
| Closing the Operational Gap in Semantic Caching (Baral vd., Redis ve NYU) | arXiv 2606.19719, EMNLP 2026 Industry | C3 (önbelleğe özel model ve ölçütler) |
| Synchronous Verified Semantic Caching: An Empirical Study (Xin ve Abouelseoud) | arXiv 2611.40702 | C3 (doğrulamalı önbellek) |
| Why Agent Caching Fails and How to Fix It (Basu) | arXiv 2602.18922 | C3 (komşu çalışma) |
| Semantic Caching for OLAP via LLM-Based Query Canonicalization (Bindschaedler) | arXiv 2602.19811 | C3 (komşu çalışma) |
| When Semantic Caches Lie (Patel) | Zenodo 10.5281/zenodo.20532711 | C5 (yalnız önbellek) |
| Beyond Query Similarity: Safety-Conditioned Cache Routing (SafeCache; Pan vd.) | arXiv 2611.10418 | C5 (yalnız önbellek) |
| Cache-Aware Prompt Compression: A Two-Tier Cost Model (Song) | arXiv 2607.15516 | C2 (yalnız fiyat tarafı) |
| vLLM Semantic Router (Liu vd.) | arXiv 2603.04444 | Önbellek + model seçimi (çerçeve) |
| Preble (Srivatsa vd.), llm-d, NVIDIA Dynamo | arXiv 2407.00023, dokümantasyon | Aynı modelin kopyaları arasında önbellek farkındalıklı yük dengeleme (kalite dengesi yok) |
