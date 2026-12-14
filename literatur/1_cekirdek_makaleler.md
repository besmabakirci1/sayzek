# Çekirdek Makaleler: Ayrıntılı Özetler

**Tez:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu
**Güncelleme:** 15 Aralık 2026

## Bu dosya nedir?

153 makalelik geniş taramanın ([`3_tum_makaleler.md`](3_tum_makaleler.md)) hepsi tezin özgünlüğüne katkı sağlamaz. Bu dosyada **nokta atışı** seçilmiş 35 çalışma var, üç grup halinde:

| Grup | İçerik | Adet | Ne için okunmalı |
|---|---|---|---|
| **A. Temel taşlar** | Alanı kuran, en çok atıf alan çalışmalar | 10 | Problemi ve standart yöntemleri anlamak, "ilgili çalışmalar" bölümünün iskeleti |
| **B. Yöntemimize en yakın olanlar** | Bizim yapacaklarımıza benzer şeyler deneyen çalışmalar | 17 | Karşılaştırma noktası (baseline), farkımızı göstermek |
| **C. Güncel rakipler (2026 ön baskıları)** | Özgünlük iddialarımıza en çok yaklaşan yeni çalışmalar | 8 | Özgünlüğü korumak için mutlaka atıf yapılacaklar |

**Her makale için şu başlıklar var:**

- **Ne yapıyor?**
- **Deney ortamı**
- **Ana bulgular**
- **Sınırlılıklar**
- **Bizim için anlamı**

**Kaynaklar:**

- A ve B gruplarındaki makaleler tam metin okunarak özetlendi. PDF'leri [`makaleler_cekirdek/`](makaleler_cekirdek/) klasöründe. Sayfa numaraları yaklaşıktır.
- C grubundaki çalışmalar yalnızca özet (abstract) düzeyinde doğrulandı. Atıf öncesi tam metinden kontrol edilmeli.

**Okuma sırası önerisi:** A1 → A2 → A3 → A5 → A6 → A7 → B9 → B10 → B16 → C1 → C2 → ardından [`2_literatur_boslugu.md`](2_literatur_boslugu.md).

---

## A. Temel Taşlar (10)

### A1. FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance
*Chen, Zaharia, Zou, 2023 (TMLR 2024)* · 1.730 atıf · [PDF](makaleler_cekirdek/A1_FrugalGPT.pdf) · [çevrimiçi](https://arxiv.org/abs/2305.05176)

- **Ne yapıyor?** LLM basamaklı çağrısını (cascade) popülerleştiren makale.
  - Sorgu sırayla ucuzdan pahalıya LLM API'lerine gönderiliyor.
  - Bir DistilBERT puanlayıcı her cevaba 0–1 arası güven veriyor.
  - Puan aşamanın eşiğinin altındaysa bir sonraki modele geçiliyor.
  - Hangi modellerin zincirde olacağı ve eşikler birlikte öğreniliyor.
- **Deney ortamı:**
  - 12 ticari API, Mart 2023 gerçek fiyatlarıyla (girdi, çıktı, istek başı).
  - İngilizce veri setleri. CoQA tek soruya dönüştürülmüş.
  - Kaydedilmiş cevaplar üzerinde çevrimdışı değerlendirme.
- **Ana bulgular:** Ortalama maliyet ≤ b kısıtı altında doğruluğu en üst düzeye çıkarıyor. En iyi tek modelin doğruluğunu çok daha düşük maliyetle yakalayabiliyor.
- **Sınırlılıklar (s.10):**
  - Aynı dağılımdan etiketli veri gerekiyor.
  - Zinciri öğrenmenin bir başlangıç maliyeti var.
  - Gecikme ölçülmemiş; gecikme, adalet ve gizlilik gelecek çalışmaya bırakılmış.
  - Bir "completion cache" öneriliyor (s.5) ama **değerlendirilmiyor**.
- **Bizim için anlamı:**
  - Basamaklı çağrı bileşenimizin temel referansı.
  - Bütçe kısıtlı mod fikri burada var, ama fiyatlar sabit.
  - Tırmanmada istem yeniden ödeniyor, ama ön ek önbelleği kaybı ve P95 gecikme yok. Bizim farkımız bunlar.

### A2. Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing
*Ding vd., ICLR 2024* · 724 atıf · [PDF](makaleler_cekirdek/A2_Hybrid_LLM.pdf) · [çevrimiçi](https://arxiv.org/abs/2404.14618)

- **Ne yapıyor?** "Zorluk tahminli yönlendirme"nin temel makalesi.
  - Bir DeBERTa yönlendirici, küçük modelin cevabının büyük modelinkine yeterince yakın olup olmayacağını tahmin ediyor (t marjı içinde).
  - Sorgu buna göre iki modelden birine gidiyor.
  - Eşik test zamanında ayarlanabiliyor.
- **Deney ortamı:**
  - MixInstruct (İngilizce talimat verisi).
  - Sorgu başına 10 örnek cevap üzerinden çevrimdışı.
  - Etiketler iki modelin BART-score karşılaştırmasından üretilmiş.
- **Ana bulgular:**
  - Kalite kaybı küçükken çağrıların önemli bir kısmı küçük modele gidebiliyor.
  - Yönlendirici gecikmesi ihmal edilebilir: 0,036 sn, LLM'ler 0,46–14,6 sn.
- **Sınırlılıklar (s.15):**
  - Yalnızca iki model.
  - Göreve özgü sinyal yok.
  - Model çifti ya da veri değişince dağılım kayması.
  - Yük dengeleme gelecek çalışma olarak bırakılmış.
  - Maliyet "küçük modele giden sorgu oranı" ile ölçülmüş; mutlak fiyat yok.
  - Basamaklı çağrı açıkça kapsam dışı.
- **Bizim için anlamı:**
  - Zorluk sınıflayıcımızın doğrudan atası; "küçük model yeterli mi?" etiketleme fikri buradan.
  - Gerçek fiyat, çoklu model, ajan adımı ve Türkçe eksik.

### A3. RouteLLM: Learning to Route LLMs with Preference Data
*Ong vd., ICLR 2025* · 986 atıf · [PDF](makaleler_cekirdek/A3_RouteLLM.pdf) · [çevrimiçi](https://arxiv.org/abs/2406.18665)

- **Ne yapıyor?** Güçlü ve zayıf model arasında seçim yapan dört tür yönlendirici eğitiyor:
  - Benzerlik ağırlıklı sıralama
  - Matris ayrıştırma
  - BERT
  - Nedensel (causal) LLM

  Eğitim verisi Chatbot Arena insan tercihleri. Altın etiketler ve GPT-4 hakem etiketleriyle zenginleştiriliyor.
- **Deney ortamı:**
  - MT-Bench, MMLU, GSM8K (İngilizce). Eğitim verisinin %81'i İngilizce.
  - Sabit karma fiyat: 24,7 $ / 0,24 $ (milyon token).
  - Çevrimdışı. Açık kaynak kod ve eşik tarama aracı var.
- **Ana bulgular:**
  - Yönlendiriciler farklı model çiftlerine de aktarılabiliyor.
  - GPT-4 çağrılarının önemli bir kısmından tasarruf ederken kaliteyi büyük ölçüde koruyor.
- **Sınırlılıklar (s.10):**
  - Gerçek kullanım dağılımı benchmark'lardan farklı olabilir.
  - Yalnızca iki model.
  - LLM gecikmesi ölçülmemiş, yalnızca yönlendirici yükü ölçülmüş.
- **Bizim için anlamı:**
  - En güçlü açık kaynak baseline; matris ayrıştırma yönlendiricisi doğrudan karşılaştırılabilir.
  - Eşik tarama metodolojisini buradan alacağız.

### A4. RouterBench: A Benchmark for Multi-LLM Routing System
*Hu vd., 2024* · 451 atıf · [PDF](makaleler_cekirdek/A4_RouterBench.pdf) · [çevrimiçi](https://arxiv.org/abs/2403.12031)

- **Ne yapıyor?**
  - 11 LLM'in 8 veri setinde önceden üretilmiş ≈405 bin çıktısı.
  - Yönlendiriciler ve simüle basamaklar, maliyet–kalite dışbükey zarfı (convex hull) ve AIQ ölçütü ile değerlendiriliyor.
- **Deney ortamı:** Kaydedilmiş çıktılara gerçek token fiyatları uygulanmış; tamamen çevrimdışı.
- **Ana bulgular:**
  - Basit KNN ve MLP yönlendiriciler bile en iyi tek modeli maliyette geçebiliyor.
  - Basamaklı çağrıda hakem hatası ε > 0,2 olunca kalite çöküyor (s.8). Bu, güven sinyalinin kalitesinin kritik olduğunu gösteriyor.
- **Sınırlılıklar (s.8–9):**
  - Yalnızca maliyet ve kalite var; **gecikme ve verim gelecek çalışma**.
  - Düşük kaynaklı diller gelecek çalışma.
- **Bizim için anlamı:**
  - Değerlendirme çerçevemiz (maliyet–kalite eğrisi, oracle, tek model baseline'ları) buradan.
  - Biz gecikmeyi (P95) ve Türkçeyi ekliyoruz.

### A5. AutoMix: Automatically Mixing Language Models
*Aggarwal vd., NeurIPS 2024* · 330 atıf · [PDF](makaleler_cekirdek/A5_AutoMix.pdf) · [çevrimiçi](https://arxiv.org/abs/2310.12963)

- **Ne yapıyor?**
  - Küçük model kendi cevabını birkaç örnekli istemle doğruluyor ("bu cevap bağlamla destekleniyor mu?").
  - 8 örnekte "Doğru" oranı güven skoru oluyor.
  - Bir POMDP yönlendirici ya da basit eşik, cevabı kabul etmeye ya da tırmanmaya karar veriyor.
- **Deney ortamı:**
  - Bağlamlı soru-cevap veri setleri (İngilizce).
  - Maliyet soyut birimlerle: küçük = 1, büyük = 60–200.
- **Ana bulgular:**
  - Kendini doğrulama işe yarıyorsa maliyet–kalite dengesi belirgin iyileşiyor.
  - Doğrulayıcının olasılığı ile doğruluk her veri setinde monoton değil (Şekil 12).
- **Sınırlılıklar (s.10, s.24):**
  - Destekleyici bağlam gerektiriyor.
  - Kendini doğrulama zayıfsa kazanç kayboluyor.
  - Başarısız denemenin ve tırmanmanın gecikmesi ölçülmemiş.
- **Bizim için anlamı:**
  - Güven eşikli basamak bileşenimiz için güven sinyali seçeneği.
  - Belgeye dayalı soru-cevap (TR-Mevzuat-SC) senaryomuza çok uygun.

### A6. A Unified Approach to Routing and Cascading for LLMs
*Dekoninck vd., ICML 2025* · 148 atıf · [PDF](makaleler_cekirdek/A6_Unified_Routing_and_Cascading.pdf) · [çevrimiçi](https://arxiv.org/abs/2410.10347)

- **Ne yapıyor?**
  - Yönlendirme, basamaklı çağrı ve ikisinin birleşimi olan "cascade routing", tek bir optimizasyon problemi olarak formüle ediliyor: beklenen maliyet ≤ B iken beklenen kaliteyi en üst düzeye çıkar.
  - Kalite tahmini model çalıştırılmadan önce ve sonra yapılıyor. Özellikler: log-olasılık, entropi, perplexity, modeller arası uyuşma.
- **Deney ortamı:**
  - İngilizce benchmark'lar; Together API token fiyatları.
  - SWE-Bench ajanları bütün olarak ele alınıyor (adım düzeyinde değil).
- **Ana bulgular:**
  - Kuramsal olarak optimal strateji veriliyor.
  - Kalite tahminleri gürültülüyse kazanç en fazla %1,2'ye iniyor.
- **Sınırlılıklar (s.8–9):** Kalite tahmini temel açık problem olarak kalıyor.
- **Bizim için anlamı:**
  - Yönlendirme ve basamak bileşenlerimizi birleştirirken kuramsal çerçeve olarak kullanılacak.
  - "Kalite tahmini kilit" bulgusu, zorluk sınıflayıcısına yatırım yapmamızı destekliyor.

### A7. GPTCache: An Open-Source Semantic Cache for LLM Applications
*Bang, NLP-OSS @ EMNLP 2023* · 267 atıf · [PDF](makaleler_cekirdek/A7_GPTCache.pdf) · [çevrimiçi](https://doi.org/10.18653/v1/2023.nlposs-1.24)

- **Ne yapıyor?** Anlamsal önbelleğin referans mimarisi.
  - Gömme: paraphrase-albert-small-v2.
  - Vektör deposu: Milvus.
  - top-K arama ve sabit kosinüs eşiği (0,7).
  - İnce ayarlı ALBERT "benzerlik değerlendirici" ile doğrulama.
- **Deney ortamı:**
  - ChatGPT ile üretilmiş "benzer / zıt / ilgisiz" çiftler (İngilizce).
  - Tüm pozitifler önceden önbellekte (sentetik iş yükü).
- **Ana bulgular:**
  - 1.000 sorguda 876 isabet, bunların 39'u yanlış.
  - İsabet ≈0,2 sn, LLM çağrısı ≈3 sn.
- **Sınırlılıklar (s.5–6):**
  - Arama gömmeleri **zıt anlamlı metinleri benzer** sıralıyor.
  - İsabeti kaybetmeden %99 kesinlik mümkün değil.
  - Küçük reranker'lar iyi ve kötü isabeti zor ayırıyor.
  - Gelecek çalışma: sorgu kanonikleştirme.
- **Bizim için anlamı:**
  - Önbellek bileşenimizin temel mimarisi.
  - "Zıt anlam benzer görünüyor" sorunu, Türkçe olumsuzluk ekiyle (-me/-ma) daha da keskinleşecek. Bu, normalleştirme deneyimizin motivasyonu.

### A8. On Calibration of Modern Neural Networks
*Guo vd., ICML 2017* · 15.634 atıf · [PDF](makaleler_cekirdek/A8_Calibration_of_Modern_Neural_Networks.pdf) · [çevrimiçi](https://arxiv.org/abs/1706.04599)

- **Ne yapıyor?** Modern derin ağların aşırı güvenli olduğunu gösteriyor. Beklenen Kalibrasyon Hatası (ECE) ölçütünü ve sıcaklık ölçekleme (temperature scaling) düzeltmesini yaygınlaştırıyor.
- **Bizim için anlamı:**
  - Güven eşikli basamakta eşiğin anlamlı olması için güvenin kalibre olması gerekir.
  - Küçük modelin güven skorlarının ECE'si raporlanacak.

### A9. Language Models (Mostly) Know What They Know
*Kadavath vd., 2022* · 3.575 atıf · [PDF](makaleler_cekirdek/A9_LMs_Mostly_Know_What_They_Know.pdf) · [çevrimiçi](https://arxiv.org/abs/2207.05221)

- **Ne yapıyor?**
  - Büyük dil modellerinin çoktan seçmeli sorularda iyi kalibre olduğunu gösteriyor.
  - Kendi cevaplarının doğru olma olasılığını (P(True)) tahmin edebildiklerini gösteriyor.
- **Bizim için anlamı:**
  - Küçük modelin kendine güvenini sorma (self-evaluation) yaklaşımının temeli.
  - Pilot verimiz (TurkishMMLU, çoktan seçmeli) bu ayara uygun.

### A10. Surveyler: Doing More with Less (Varangot-Reille vd., JAIR 2026) ve A Systematic Survey of LLM Routing (Chang vd., EMNLP Findings 2026)
[PDF 1](makaleler_cekirdek/A10_Varangot_Reille_Survey.pdf) · [çevrimiçi](https://arxiv.org/abs/2502.00409) · [PDF 2](makaleler_cekirdek/A10_Chang_Survey.pdf) · [çevrimiçi](https://doi.org/10.18653/2026.findings-emnlp.2072)

- **Neden önemli?** "İlgili çalışmalar" bölümünün iskeleti ve alanın kendi kabul ettiği açık problemler.
- **Varangot-Reille vd. (s.20–22) açık problemler:**
  - Hattın her adımını (gömme, erişim, istem, bağlam boyu) bir yönlendirme noktası olarak görmek.
  - Kaynak durumuna uyum sağlayan özerk yönlendiriciler.
  - Standart baseline'lar: rastgele, kahin (oracle), en iyi tek model.
- **Chang vd. (s.8–9, s.31) açık problemler:**
  - Çok turlu yönlendirme.
  - Gecikme SLA'lı basamaklar.
  - **Önbellek davranışı ve hız sınırı duyarlılığına dair ortak ölçütlerin eksikliği**, bu yüzden benchmark'ların üretim davranışını öngörememesi.
  - Kalite, maliyet ve gecikme Pareto cepheleri.
  - Kendi sınırlılığı: literatür araması yalnızca İngilizce yapılmış (s.16).
- **Bizim için anlamı:** Bu iki survey'in açık problem listesi, tezin motivasyon paragrafında doğrudan atıf yapılacak kaynak.

---

## B. Yöntemimize En Yakın Olanlar (17)

### B-1. Yönlendirme ve basamaklı çağrı

#### B1. IRT-Router: Effective and Interpretable Multi-LLM Routing via Item Response Theory
*Song vd., ACL 2025* · 97 atıf · [PDF](makaleler_cekirdek/B1_IRT_Router.pdf) · [çevrimiçi](https://arxiv.org/abs/2506.01048)

- **Ne yapıyor?**
  - Madde Tepki Kuramı (IRT) ile LLM yeteneğini ve sorgu zorluğunu/ayırt ediciliğini birlikte modelliyor.
  - Soğuk başlangıç için anlamsal benzerlikle ısınma yapıyor.
- **Deney ortamı:**
  - İngilizce ve Çince (CMMLU, C-Eval dağılım dışı test).
  - Sabit token fiyatları; çevrimdışı.
- **Sınırlılıklar (s.9):**
  - Sorgular kısa benchmark maddeleri, gerçek kullanım değil.
  - Yönlendirici maliyet ağırlığına az duyarlı.
- **Bizim için anlamı:**
  - **Zorluğu açıkça modelleyen en yakın yöntem.**
  - TurkishMMLU'daki insan zorluk oranı (correctness ratio) ile IRT zorluk parametresini karşılaştırmak ilginç bir analiz olur.

#### B2. BEST-Route: Adaptive LLM Routing with Test-Time Optimal Compute
*Ding vd., ICML 2025* · 111 atıf · [PDF](makaleler_cekirdek/B2_BEST_Route.pdf) · [çevrimiçi](https://arxiv.org/abs/2506.22716)

- **Ne yapıyor?**
  - Hem modeli hem de best-of-n örnek sayısını (n) seçiyor.
  - Örnekler arasından en iyisini bir vekil ödül modeli seçiyor.
- **Deney ortamı:**
  - Sabit girdi/çıktı fiyatları.
  - n örnek için girdi tek sefer ücretleniyor. **Bu, incelenen sette ortak ön ek faturalamasına yapılan tek gönderme.**
- **Bizim için anlamı:**
  - Pilotta "düşünme açık/kapalı" ayarının önemli çıktığını gördük.
  - Yönlendirmeyi **model × test zamanı hesaplama** uzayında yapmak için örnek çalışma. EVREN'deki `reasoning_effort` ayarı buna denk geliyor.

#### B3. MixLLM: Dynamic Routing in Mixed Large Language Models
*Wang vd., NAACL 2025* · 137 atıf · [PDF](makaleler_cekirdek/B3_MixLLM.pdf) · [çevrimiçi](https://arxiv.org/abs/2502.18482)

- **Ne yapıyor?**
  - Bağlamsal bandit yönlendirici. Model başına kalite ve maliyet tahmincisi var.
  - Belirsizlik bonusu ve **bekleme süresi cezası** ekliyor (her 10 sn'de güncellenen model yükü).
  - Sürekli çevrimiçi öğreniyor.
- **Deney ortamı:**
  - RouterBench verisi.
  - Yük **simülasyonla** modellenmiş: 10 sn'de 100 sorguluk akış, en fazla 30 sn bekleme kısıtı.
- **Bizim için anlamı:**
  - **Yük farkındalıklı yönlendirmeye en yakın klasik çalışma.**
  - Biz yükü gerçek EVREN ölçümleriyle (ve yoğun saat fiyatıyla) ele alıyoruz. Pilotta en ucuz modelin P95 gecikmesinin 27,7 sn olması bu farkın neden önemli olduğunu gösteriyor.

#### B4. C3PO: Optimized LLM Cascades with Probabilistic Cost Constraints for Reasoning
*Valkanas vd., NeurIPS 2025* · 17 atıf · [PDF](makaleler_cekirdek/B4_C3PO.pdf) · [çevrimiçi](https://arxiv.org/abs/2511.07396)

- **Ne yapıyor?**
  - Etiket gerektirmeyen çok aşamalı basamak.
  - Her aşamada 5 CoT örneğinin öz-tutarlılığı, eşik τ_j ile karşılaştırılıyor.
  - Konformal garanti var: Pr(maliyet > C*) ≤ α. 300 koşuda yalnızca 1 ihlal.
- **Deney ortamı:**
  - Gerçek token fiyatları; fiyatların sabit olduğu varsayılıyor (s.24).
  - Gecikme ölçülmemiş.
- **Bizim için anlamı:**
  - **Bütçe duyarlı modumuzun en güçlü baseline'ı.**
  - Biz sabit fiyat yerine yoğun saat ×2 ve gecikme bütçesini ekliyoruz.

#### B5. When Does Confidence-Based Cascade Deferral Suffice?
*Jitkrittum vd., NeurIPS 2023* · 120 atıf · [PDF](makaleler_cekirdek/B5_Confidence_Based_Cascade_Deferral.pdf) · [çevrimiçi](https://arxiv.org/abs/2307.02764)

- **Ne yapıyor?**
  - Optimal erteleme kuralını kuramsal olarak türetiyor: büyük modelin doğru olma olasılığı küçük modelinkini c'den fazla aşıyorsa ertele.
  - Basit "max-softmax güveni"nin ne zaman yeterli, ne zaman yetersiz olduğunu gösteriyor. Yetersiz durumlar: uzman büyük model, etiket gürültüsü, dağılım kayması.
- **Deney ortamı:** Görüntü sınıflandırma. LLM'e genişletme gelecek çalışma.
- **Bizim için anlamı:**
  - Doğruluk kaybını ayrıştırırken "küçük yanlış ve büyük doğru" ile "ikisi de yanlış" ayrımının kuramsal temeli (C5).

#### B6. Language Model Cascades: Token-level Uncertainty and Beyond
*Gupta vd., ICLR 2024* · 183 atıf · [PDF](makaleler_cekirdek/B6_Language_Model_Cascades.pdf) · [çevrimiçi](https://arxiv.org/abs/2404.10136)

- **Ne yapıyor?** Token düzeyindeki olasılıkların özetlerinden erteleme sinyali çıkarıyor (Chow-Sum, Chow-Avg, kantiller, MLP).
- **Deney ortamı:**
  - FLAN-T5.
  - **TyDiQA'da Fince (eklemeli), Endonezce ve Svahili**, WMT çeviri.
- **Bulgu:** Svahili sonuçları kararsız. Morfoloji analizi yapılmamış.
- **Bizim için anlamı:**
  - Eklemeli bir dili (Fince) içeren tek basamak çalışması.
  - Türkçede token olasılığına dayalı güvenin nasıl davrandığı açık bir soru.

#### B7. Cost-Saving LLM Cascades with Early Abstention
*Zellinger ve Thomson, 2025* · 21 atıf · [PDF](makaleler_cekirdek/B7_Cascades_with_Early_Abstention.pdf) · [çevrimiçi](https://arxiv.org/abs/2502.09054)

- **Ne yapıyor?**
  - Her modele bir erteleme eşiği ve bir **çekimser kalma** eşiği veriyor.
  - Hata, maliyet ve çekimser kalma oranını **ayrı ayrı** raporluyor.
- **Bizim için anlamı:** Hata ayrıştırması (C5) için raporlama biçimine örnek.

#### B8. Gatekeeper: Improving Model Cascades Through Confidence Tuning
*Rabanser vd., NeurIPS 2025* · 27 atıf · [PDF](makaleler_cekirdek/B8_Gatekeeper.pdf) · [çevrimiçi](https://arxiv.org/abs/2502.19335)

- **Ne yapıyor?** Küçük modeli ince ayarlıyor: doğru tahminlerde güvenli, yanlış tahminlerde düzgün dağılıma yakın olacak şekilde. Böylece güven sinyali basamak için daha ayırt edici oluyor.
- **Bizim için anlamı:**
  - EVREN H200'lerinde küçük modeli kendimiz ince ayarlarsak uygulanabilir.
  - Zorluk sınıflayıcısına alternatif bir yol.

### B-2. Anlamsal önbellek

#### B9. MeanCache: User-Centric Semantic Caching for LLM Web Services
*Gill vd., IPDPS 2025* · 74 atıf · [PDF](makaleler_cekirdek/B9_MeanCache.pdf) · [çevrimiçi](https://arxiv.org/abs/2403.02694)

- **Ne yapıyor?**
  - Kullanıcı cihazında önbellek.
  - Gömmeler (MPNet/ALBERT) federe öğrenmeyle ince ayarlanıyor; PCA ile 768 → 64 boyut.
  - Eşik τ, F-skoru en üst düzeye çıkaracak şekilde öğreniliyor (MPNet için 0,83).
  - Bağlam zinciri kontrolü yapılıyor.
- **Deney ortamı:**
  - GPTCache verisi ve GPT-4 ile üretilmiş 450 bağlamsal sorgu (İngilizce).
  - Tekrar oranı %30 olarak sabitlenmiş. 20 ChatGPT kullanıcısının ≈27 bin sorgusunda ≈%31 benzer sorgu gözlemlenmiş.
- **Ana bulgular:**
  - Yanlış isabet sayısı GPTCache'e göre 233'ten 89'a iniyor.
  - Bağlamsal sorgularda 54'ten 3'e iniyor.
  - **Fβ, β=0,5** kullanılıyor, çünkü yanlış isabet bir ıskadan daha pahalı (s.7).
- **Sınırlılıklar:** Yalnızca 20 kullanıcı; tekrar oranı akademi dışında farklı olabilir.
- **Bizim için anlamı:**
  - False hit odaklı değerlendirme ve Fβ seçimi doğrudan kullanılacak.
  - %31 tekrar oranı, D3 iş yükü varsayımımız için referans.

#### B10. Efficient Prompt Caching via Embedding Similarity
*Zhu vd., 2024* · 23 atıf · [PDF](makaleler_cekirdek/B10_Prompt_Caching_via_Embedding_Similarity.pdf) · [çevrimiçi](https://arxiv.org/abs/2402.01173)

- **Ne yapıyor?**
  - e5-large-v2 gömmesini, iki istemin **aynı cevabı paylaşıp paylaşamayacağını** tahmin edecek şekilde ince ayarlıyor. Sadece "benzer mi?" diye bakmıyor.
  - Sonlu örneklem garantisi veriyor.
- **Deney ortamı:**
  - Natural Questions.
  - 37 bin çiftlik **zor set** var. Örnek: "SAT 2400'den 1600'e" ile "1600'den 2400'e" çiftinin kosinüs benzerliği 0,997, ama cevapları farklı.
- **Ana bulgular:**
  - Zor sette AUC 0,51'den 0,81'e çıkıyor.
  - En iyi eşik modelden modele 0,82–0,92 arasında değişiyor.
- **Bizim için anlamı:**
  - **Zor negatif (sayı değişimi) örneği veren tek çalışma.**
  - D2'deki zor negatif tasarımımızın dayanağı.
  - Eşiğin gömme modeline göre değişmesi, Türkçe için ayrıca kalibrasyon gerektiğini gösteriyor.

#### B11. Advancing Semantic Caching for LLMs with Domain-Specific Embeddings and Synthetic Data
*Gill vd., 2025* · 12 atıf · [PDF](makaleler_cekirdek/B11_Domain_Specific_Semantic_Caching.pdf) · [çevrimiçi](https://arxiv.org/abs/2504.02268)

- **Ne yapıyor?**
  - ModernBERT'i karşıtlık kaybıyla (contrastive loss) bir epoch ince ayarlıyor.
  - ≈35 bin sentetik tıbbi çift üretiyor: eş anlamlı ifadeler ve konuca ilişkili zor negatifler.
- **Ana bulgular:**
  - Kesinlik Quora'da 0,64'ten 0,84'e, tıpta 0,78'den 0,92'ye çıkıyor.
  - **Yalnız sentetik veriyle eğitim, gerçek veride 0,87 kesinlik** veriyor.
- **Bizim için anlamı:**
  - Türkçe önbellek gömmesini sentetik çiftlerle ince ayarlama yolu.
  - Bu sonuç, D2'yi kısmen sentetik üretmemizi meşrulaştırıyor.

#### B12. SCALM: Towards Semantic Caching for Automated Chat Services
*Li vd., IWQoS 2024* · 59 atıf · [PDF](makaleler_cekirdek/B12_SCALM.pdf) · [çevrimiçi](https://arxiv.org/abs/2406.00025)

- **Ne yapıyor?** GPTCache üzerine anlamsal örüntü kümelemesiyle saklama ve önbellekten çıkarma (eviction) politikası.
- **Deney ortamı:** **Gerçek loglar** (LMSYS-Chat, MOSS).
- **Ana bulgular:**
  - Gerçek loglarda temel isabet oranı yalnızca %3,8–6,4.
  - Stop-word çıkarmak token tasarrufunda %46–48 göreli kazanç sağlıyor, ama false hit ölçülmemiş.
  - Yanıt uzunlukları çok değiştiği için **isabet oranı maliyetin kötü bir göstergesi** (önemli uyarı).
- **Bizim için anlamı:**
  - Gerçek iş yükünde isabet oranının düşük olabileceği uyarısı.
  - Literatürde test edilen tek normalleştirme örneği (stop-word). Biz kök bulmayı ve false hit'i ekliyoruz.
  - Maliyeti isabet oranıyla değil, gerçek token maliyetiyle raporlamalıyız.

#### B13. Category-Aware Semantic Caching for Heterogeneous LLM Workloads
*Wang/Chen vd. (IBM/Red Hat), 2025* · 10 atıf · [PDF](makaleler_cekirdek/B13_Category_Aware_Semantic_Caching.pdf) · [çevrimiçi](https://arxiv.org/abs/2510.26835)

- **Ne yapıyor?**
  - Kategori başına eşik, TTL ve kota.
  - **Yönlendiriciyle bağlantılı:** model başına, yüke göre değişen eşik. Formül: τ(λ) = τ0 − λ·δmax.
  - Model maliyetine göre ağırlıklı önbellek kotası.
  - Alt sınır τmin = 0,80. İzlenen false hit oranı ≈%5'i geçerse gevşetme azaltılıyor.
- **Deney ortamı:** **Yalnız analitik ve teorik**; gerçek iş yükü doğrulaması yok (s.10).
- **Bizim için anlamı:**
  - **Önbellek ile yönlendirmeyi birleştirmeye en yakın çalışma.**
  - Biz bunu gerçek ölçümle yapıyoruz ve hata ayrıştırmasını ekliyoruz.

#### B14. Krites: Asynchronous Verified Semantic Caching for Tiered LLM Architectures
*Singh vd. (Apple), 2026* · 11 atıf · [PDF](makaleler_cekirdek/B14_Krites.pdf) · [çevrimiçi](https://arxiv.org/abs/2602.13165)

- **Ne yapıyor?**
  - Statik (küratörlü) ve dinamik iki katmanlı önbellek.
  - Belirsiz bölgedeki eşleşmeler **servis yolunun dışında, asenkron olarak** bir LLM hakemiyle doğrulanıyor.
  - Hakemin rubriği varlık, sayı, zaman ve kısıt tutarlılığını kontrol ediyor.
- **Deney ortamı:** Gerçek loglardan türetilmiş SemCacheLMArena (≈60 bin) ve SemCacheSearchQueries (≈150 bin).
- **Ana bulgular:**
  - Küratörlü cevapla servis edilen istek oranı %8,2'den %19,4'e çıkıyor.
  - Servis yolundaki gecikme değişmiyor.
- **Bizim için anlamı:** Doğrulamalı önbellek tasarımımız için örnek. EVREN'de doğrulayıcı olarak `qwen3-reranker-8b` ya da `laya` kullanılabilir.

#### B15. GenCache: Generative Caching for Structurally Similar Prompts and Responses
*Chakraborty vd., NeurIPS 2025* · 12 atıf · [PDF](makaleler_cekirdek/B15_GenCache.pdf) · [çevrimiçi](https://arxiv.org/abs/2511.17565)

- **Ne yapıyor?**
  - Yapısal olarak benzer istemleri kümeliyor.
  - GPT-4o her küme için bir regex programı yazıyor; böylece önbellekten parametreye uyarlanmış cevap üretiliyor.
  - **Ajan eylemlerini** de önbellekliyor.
- **Ana bulgular:**
  - GPTCache 0,95 eşikte isabetlerin ≈%90'ında **tamamen yanlış** cevap veriyor.
  - GenCache: %97,8 isabet, %1,97 yanlış.
  - Ajanlarda isabet oranı %34,4'ten %54,7'ye çıkıyor.
- **Bizim için anlamı:**
  - Ajan içi önbellek için en yakın çalışma.
  - Aynı şablon ama farklı parametre (zor negatif) sorununu çarpıcı biçimde gösteriyor.
  - TR-CBS-Komut verisi (aynı komut, farklı parametre) için doğrudan ilgili.

#### B16. From Similarity to Vulnerability: Key Collision Attack on LLM Semantic Caching
*Zhang vd., ICML 2026* · 12 atıf · [PDF](makaleler_cekirdek/B16_From_Similarity_to_Vulnerability.pdf) · [çevrimiçi](https://arxiv.org/abs/2601.23088)

- **Ne yapıyor?**
  - Saldırgan sonekler ekleyerek kötü niyetli istemin önbellek anahtarını kurbanınkiyle çakıştırıyor.
  - Hedefler: GPTCache, AWS Bedrock ve Azure APIM'in anlamsal önbellekleri.
- **Ana bulgular:**
  - ≈%87 ele geçirme isabeti.
  - Ajanlarda araç seçimi doğruluğu 84,5 puan düşüyor.
  - Eşiği yükseltmek yalnızca kademeli fayda sağlıyor.
  - "İsabet olduğunda false hit" için alt sınır veren bir lemma var.
- **Bizim için anlamı:**
  - False hit'in yalnızca doğruluk değil **güvenlik** sorunu da olduğunu gösteriyor.
  - Tezin tartışma bölümünde ve EVREN'e entegrasyon önerisinde (kullanıcı başına izolasyon) atıf yapılacak.

### B-3. Türkçe

#### B17. Türkçe kaynaklar (4 çalışma)

**(a) Information Retrieval on Turkish Texts.** *Can vd., JASIST 2008* · 133 atıf · [PDF](makaleler_cekirdek/B17a_Turkish_Information_Retrieval.pdf) · [çevrimiçi](https://doi.org/10.1002/asi.20750)

- **Ne yapıyor?** 408.305 belge ve 72 sorguluk büyük bir Türkçe test derleminde farklı kök bulma seçeneklerinin erişim başarısına etkisini ölçüyor.
- **Ana bulgu:** Üç yöntem benzer başarı veriyor:
  - Basit kelime kırpma (ilk 5 karakter, F5)
  - Derlem istatistiğine dayalı kırpma (LV)
  - Lemmatizer tabanlı kök bulucu

  F5 ve LV, kök bulmamaya göre %33 ve %38 daha iyi.
- **Bizim için anlamı:**
  - Türkçede "basit kırpma ≈ ağır morfolojik çözümleme" bulgusu.
  - Önbellek normalleştirmesinde F5 kırpmayı da bir koşul olarak denemeliyiz.
  - Ama bu bulgu erişim (recall) için. Önbellekte false hit riski (olumsuzluk ekinin kesilmesi) ayrıca ölçülmeli. **Bizim katkımız tam bu nokta.**

**(b) Impact of Tokenization on Language Models: An Analysis for Turkish.** *Toraman vd., ACM TALLIP 2023* · 214 atıf · [PDF](makaleler_cekirdek/B17b_Turkish_Tokenization.pdf) · [çevrimiçi](https://arxiv.org/abs/2204.08832)

- **Ne yapıyor?** Türkçe RoBERTa modellerini beş farklı tokenizer ile eğitip karşılaştırıyor: BPE, WordPiece, morfolojik düzey, karakter, kelime.
- **Ana bulgu:**
  - Morfolojik düzey tokenizer, BPE ve WordPiece ile **rekabetçi**.
  - Sözlük büyüdükçe morfolojik ve kelime düzeyi tokenizer'lar daha çok kazanıyor.
- **Bizim için anlamı:**
  - Morfolojik bilginin Türkçe temsillere değer kattığının kanıtı.
  - Gömme öncesi morfolojik normalleştirme hipotezimizi destekliyor.

**(c) TurkishMMLU.** *Yüksel vd., EMNLP Findings 2024* · 74 atıf · [PDF](makaleler_cekirdek/B17c_TurkishMMLU.pdf) · [çevrimiçi](https://arxiv.org/abs/2407.12402)

- **Ne yapıyor?**
  - Müfredat uzmanlarınca yazılmış, 9 lise dersinden 10 binden fazla çoktan seçmeli soru.
  - Her soruda öğrenci doğru cevap oranına dayalı **zorluk göstergesi** (correctness ratio) var.
  - 20'den fazla LLM değerlendirilmiş: sıfır-atış, birkaç-atış ve CoT.
- **Bizim için anlamı:**
  - Pilot deneyimizin verisi.
  - İnsan zorluğu ile model temelli zorluk farklı çıktı. Bu bulgu tezde raporlanacak.

**(d) Semantic Similarity Based Evaluation for Abstractive News Summarization (STSb-TR).** *Beken Fikri, Oflazer, Yanıkoğlu, GEM 2021* · 33 atıf · [PDF](makaleler_cekirdek/B17d_STSb_TR.pdf) · [çevrimiçi](https://doi.org/10.18653/v1/2021.gem-1.3)

- **Ne yapıyor?**
  - İngilizce STSb'yi Türkçeye çevirerek **ilk Türkçe anlamsal metin benzerliği veri setini (STSb-TR)** oluşturuyor.
  - Bu veriyle eğitilmiş benzerlik modellerini özetleme değerlendirmesinde kullanıyor.
- **Ana bulgu:** Eklemeli dillerde sözcük örtüşmesine dayalı ölçütler (ROUGE) yetersiz. Makaledeki örnek: *"Büyükelçiliği aramak istiyorum"* ile *"Büyükelçiliğe telefon etmek istiyorum"* aynı anlamda ama farklı çekim ve kelimelerle yazılmış.
- **Bizim için anlamı:**
  - Önbellek eşiği kalibrasyonu için hazır Türkçe veri seti.
  - Makaledeki örnek, tez giriş bölümünde motivasyon örneği olarak kullanılabilir.

---

## C. Güncel Rakipler: 2026 Ön Baskıları (8)

> Bu çalışmalar **yalnızca özet (abstract) düzeyinde** doğrulandı. Hakemli değiller. Tezde atıf yapmadan önce tam metinlerini okuyun. Hepsi özgünlük iddialarımıza doğrudan dokunduğu için **mutlaka okunmalı**.

| # | Çalışma | Kaynak | Ne yapıyor? | Bizim farkımız |
|---|---|---|---|---|
| C1 | **ShadowPrefill**: Keeping Your Next Model Warm for Per-Step Model Routing in Agentic LLM Serving (Qiu vd., Microsoft) | arXiv 2611.13176 | Ajan adımında model değişince ön ek önbelleği isabetinin %80–89'dan %44–65'e düştüğünü ve çağrıların 1,5–3,2 kat yavaşladığını ölçüyor. Çözümü servis katmanında: seçilmeyen modeli boştaki GPU ile önceden ısıtıyor. | Yönlendirme politikasını değiştirmiyor. Sağlayıcı fiyatı, anlamsal önbellek ve Türkçe yok. |
| C2 | **Whose turn is it?** Context-guided model routing for stateful agents (Parashar vd., Microsoft) | arXiv 2610.19292 | Önbellek maliyetinin kapalı form analizi. Ucuz modele geçiş önbellek maliyetini ≈2 çağrıda telafi ediyor, pahalıya geçiş telafi etmiyor. Yönlendirme ardışık bir karar problemi. | Yalnızca kullanıcı turu sınırlarında yönlendiriyor (tablo görevleri). Değişken fiyat, yük ve anlamsal önbellek yok. |
| C3 | **MultiTurnRoute** (Xue vd.) | arXiv 2611.10848, NeurIPS 2026 | Çok turlu yönlendirici platformu. Model maliyetini yeniden kullanılabilir önbellekli ön eke göre tahmin ediyor. | Sohbet verisi (WildChat/LMSYS); araç kullanan ajan yok. Anlamsal önbellek ve Türkçe yok. |
| C4 | **TurnCost**: Cache-Aware Loop Engineering for Coding Agents (Kumar ve Pandey) | arXiv 2610.15093 | Kodlama ajanlarında girdi token'larının %98,6'sı önbellekten geliyor; düz fiyatlandırma maliyeti ≈7 kat abartıyor. Daha ucuz modele devretmenin başabaş koşulu: zayıf modelin tam girdi fiyatı < güçlü modelin önbellekli okuma fiyatı. | Bir yönlendirici değil, kayıtlı ajan izleri üzerinde analiz. Anlamsal önbellek yok. |
| C5 | **Mind the Delay (BEAR)**: Latency-aware Query Routing for Heterogeneous LLM Pools (Patel vd., CMU/Microsoft) | arXiv 2607.18253 | Farklı modeller arasında canlı yük anlık görüntüsüyle ilk token süresini tahmin edip yönlendiriyor. | Sabit fiyat; önbellek indirimi ve yoğun saat fiyatı yok. |
| C6 | **AgentRouter**: Heterogeneous Model Routing for Multi-Step Agentic Workflows (Paul ve Nandy) | arXiv 2609.22951, ICML 2026 AgenticUQ çalıştayı | Her ajan adımını dört model katmanından birine yönlendiriyor. | Önbellek, değişken fiyat ve yük yok. Adım düzeyinde yönlendirme için doğrudan baseline. |
| C7 | **When Semantic Caches Lie**: false hits, downstream cost, and calibration (Patel) | Zenodo 10.5281/zenodo.20532711 | Anlamsal önbellek false hit'lerinin görev kalitesine etkisini izliyor; maliyet farkındalıklı eşik öneriyor. | Yalnızca İngilizce (QQP/MRPC/PAWS). Yönlendirme ve ön ek önbelleği yok. Hata ayrıştırması yalnız önbellek için. |
| C8 | **SafeCache**: Beyond Query Similarity: Safety-Conditioned Cache Routing (Pan vd.) | arXiv 2611.10418 | Önbellekteki cevabı yeniden kullan, doğrula ya da yeniden üret kararını veriyor. | Modeller arası yönlendirme yok. İngilizce. |

**Komşu çalışmalar (kısa):**

- **TR-CBS-Komut ve önbellek kanonikleştirme için ilgili:**
  - *Why Agent Caching Fails* (Basu, arXiv 2602.18922): niyet kanonikleştirme, 63 dilli NyayaBench v2.
  - *Semantic Caching for OLAP via Query Canonicalization* (Bindschaedler, arXiv 2602.19811): kesin niyet imzasıyla sıfır false hit.
- **İki katmanlı önbellek (C2) için fiyat tarafı:** *Cache-Aware Prompt Compression* (Song, arXiv 2607.15516).
- **Aynı modelin kopyaları arasında yük dengeleme:** Preble, llm-d, NVIDIA Dynamo. Önbellek farkındalıklı ama modeller arasında kalite dengesi yok. "Bizimki farklı modeller arasında" ayrımını yapmak için atıf yapılmalı.

---

## Özet: hangi makale hangi bileşenimize karşılık geliyor?

| Tez bileşeni | Temel referans | En yakın benzer | Güncel rakip |
|---|---|---|---|
| Zorluk sınıflayıcısı ve yönlendirici | A2 Hybrid LLM, A3 RouteLLM | B1 IRT-Router, B2 BEST-Route | C6 AgentRouter |
| Güven eşikli basamak | A1 FrugalGPT, A5 AutoMix | B5 Jitkrittum, B6 Gupta, B8 Gatekeeper | – |
| Yönlendirme ve basamak birlikte | A6 Dekoninck | – | – |
| Anlamsal önbellek | A7 GPTCache | B9 MeanCache, B10 Zhu, B11 Gill, B14 Krites | C7, C8 |
| Türkçe normalleştirme | B17a Can vd., B17b Toraman vd. | – | – (açık alan) |
| Önbellek ve yönlendirme birlikte | – | B13 Category-Aware (teorik) | – (açık alan) |
| Ön ek önbelleği ve model değişimi | – | – | C1 ShadowPrefill, C2, C3, C4 |
| Yük ve bütçe duyarlı mod | – | B3 MixLLM, B4 C3PO | C5 BEAR |
| Hata ayrıştırması | – | B5, B7 (kısmi) | C7 (yalnız önbellek) |
| Değerlendirme çerçevesi | A4 RouterBench, A10 surveyler | – | – |
| Türkçe veri | B17c TurkishMMLU, B17d STSb-TR | – | – |
