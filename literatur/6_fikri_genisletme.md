# Fikri Genişletme: Literatür Haritası ve Eklenebilecekler

**Tarih:** 16 Aralık 2026
**Amaç:** SAYZEK konusuna "ucuzlatma"nın ötesinde, EVREN'in GPU'ları ve model havuzuyla yapılabilecek güçlü ve özgün eklemeleri belirlemek. Bu belge 5_secim_degerlendirmesi.md'nin devamıdır; oradaki çekirdek literatür burada tekrarlanmıyor.

**Yöntem:** 2025–2026 literatürü on iki eksende tarandı (öğrenilmiş ve RL tabanlı yönlendirme, düşünme bütçesi yönlendirmesi, doğrulamalı önbellek, önbelleğe özel gömme eğitimi, ajan önbellekleme, basamak eğitimi, istatistiksel garanti, güvenlik, enerji, ön ek önbelleği, Türkçe kaynaklar, uç–bulut). Her eksen için ne yapıldığı, nerede boşluk kaldığı ve bizim neyi ekleyebileceğimiz yazıldı. Kaynakların tamamı belgenin sonundaki listede.

---

## 0. Kısa özet

İki önemli bulgu var.

**Birincisi, bir önceki raporda "ana katkı" dediğim doğrulamalı önbellek fikri tek başına artık özgün değil.** Son on iki ayda bu alanda yoğun çalışma çıktı: Apple'ın Krites sistemi gri bölgedeki önbellek isabetlerini bir LLM hakemine asenkron olarak doğrulatıyor; Redis önbelleğe özel gömme ve yeniden sıralayıcı modeller eğitiyor; 30 Kasım 2026'da arXiv'e gönderilen bir çalışma da önbellek doğrulamasını sistematik olarak inceliyor. Bu alanda özgünlük ancak **Türkçe** ve **eklemeli dil** boyutundan, **güvenlik** boyutundan ve **ajan adımları** boyutundan gelebilir.

**İkincisi, en yeni çalışma bize yol gösteriyor.** 30 Kasım 2026'da arXiv'e gönderilen *Synchronous Verified Semantic Caching* çalışması, hazır (ince ayarsız) doğrulayıcıların neredeyse hiç fayda sağlamadığını, ama **hedef veriye ince ayar yapılmış küçük bir doğrulayıcının** her çalışma noktasında sabit eşiği geçtiğini gösteriyor. Türkçe için böyle bir doğrulayıcı yok. Bunu eğitmek GPU gerektiriyor ve tam olarak elinizdeki kaynakla yapılabilecek bir iş.

Bu iki bulgudan çıkan önerim, projeyi tek bir çatı altında toplamak:

> **"Türkçe LLM hatları için güvenilir orkestrasyon katmanı":** Türkçeye özel eğitilmiş bir önbellek doğrulayıcısı ve gömme modeli, model × düşünme bütçesi uzayında çalışan bir yönlendirici, ajan adımı düzeyinde uygulama ve bütün bunların saldırılara karşı dayanıklılığının ölçülmesi; dört açık Türkçe kaynak (iki veri seti, iki model) ile birlikte.

Önerilen paket Bölüm 3'te, öncelik sırası ve takvim Bölüm 4'te.

---

## 1. Literatür haritası: ne yapılmış, nerede boşluk var?

Aşağıdaki tabloda "doygunluk" sütunu, o eksende yeni bir şey söylemenin ne kadar zor olduğunu gösteriyor.

| Eksen | Doygunluk | Öne çıkan 2025–2026 çalışmaları | Türkçe / eklemeli dil | Bizim için boşluk |
|---|---|---|---|---|
| Doğrulamalı anlamsal önbellek | **Yüksek** | Krites (Apple, 2026), Synchronous Verified Semantic Caching (Kasım 2026), vCache (ICLR 2026), Redis LangCache | Yok | Türkçe ve biçimbilim duyarlı doğrulayıcı |
| Önbelleğe özel gömme eğitimi | Orta | Gill vd. 2025; Redis LangCache-Embed v1–v3 (yalnız İngilizce) | Yok | Türkçe zor negatiflerle eğitilmiş gömme modeli |
| Önbellek değerlendirme ölçütleri | Orta | Redis: P-CHR AUC ve ORR ölçütleri (2026) | Yok | Ölçütleri Türkçe kıyasta kullanmak |
| Önbellek güvenliği (zehirleme, çakışma, zamanlama yan kanalı) | **Aktif ve hızlı büyüyor** | NDSS 2026'da iki makale, Key Collision Attack (2026), LaCache, Similarity Is Not Validity, InputSnatch, KVGov | Yok | Türkçe biçimbilimsel bozulmalarla saldırı ve savunma |
| Yönlendirici güvenliği (yeniden yönlendirme) | Orta | Rerouting LLM Routers (2025), RerouteGuard (2026) | Yok | Türkçe yönlendiricinin dayanıklılığı |
| Düşünme bütçesi ve model birlikte yönlendirme | **Aktif** | RADAR (ICLR 2026), R2-Router (ICML 2026), Ares (2026), Route to Reason | Yok | EVREN'deki gerçek düşünme bütçeleriyle Türkçe ölçüm |
| RL ile eğitilmiş çok turlu yönlendirici | Orta | Router-R1 (NeurIPS 2025) | Yok | İsteğe bağlı, GPU yoğun |
| İstatistiksel garantili yönlendirme ve basamak | **Aktif** | RACER, Conformal Cascade, Compositional CRC, CP-Router (2025–2026) | Yok | Doğrulayıcı ve yönlendiriciye hata oranı garantisi |
| Ajan önbellekleme | Orta | Agentic Plan Caching (NeurIPS 2025), TweakLLM, MemBoost | Yok | Türkçe mevzuat ajanında adım ve plan önbelleği |
| Basamak farkındalıklı eğitim | Düşük–orta | Cascade-Aware Training (Google, 2024), Gatekeeper (2025), çevrimiçi damıtma (2025) | Yok | Küçük modeli basamağa göre eğitmek (GPU yoğun) |
| Enerji farkındalıklı yönlendirme | Orta | Measured Joules, Learned Routes (2026), Maliakel vd. (2025) | Yok | H200'de ölçülmüş enerjiyle Türkçe Pareto analizi |
| Ön ek önbelleği farkındalıklı yük dengeleme | **Yüksek** (sistem tarafı) | llm-d, NVIDIA Dynamo, CacheRoute (2026) | — | Ana katkı olmaz; kendi barındırmada ölçüm aracı olarak |
| Dile göre token maliyeti ("token vergisi") | Orta | Ahia vd. 2023, Petrov vd. 2023, Token Tax (2025) | Türkçe genel olarak anılıyor, yönlendirme bağlamında ölçülmemiş | Yönlendiricinin maliyet modeline Türkçe token verimliliğini katmak |
| Çok dilli yönlendirme | **Boş** | HyDRA (2026) gerçek trafikte dil bazlı sonuç veriyor ama Türkçe yalnız 39 konuşma | **Neredeyse hiç** | Türkçe yönlendirme veri seti başlı başına katkı |
| Türkçe parafraz ve benzerlik kaynakları | Zayıf | Turkish Paraphrase Corpus (2012, 1.270 çift), Alkurdi vd. 2022, STSb-TR (çeviri) | — | Önbelleğe özel Türkçe zor negatif kıyası |

**Tablodan çıkan sonuç:** Sistem ve yönlendirme tarafında İngilizce için neredeyse her fikir denenmiş. Ama **Türkçe ya da başka bir eklemeli dil için bu eksenlerin hiçbirinde kaynak yok.** Tezin özgünlüğü buradan gelmeli. Önerilen dört açık kaynak (Bölüm 3) bu boşluğu doğrudan dolduruyor.

---

## 2. Eksen eksen ayrıntı

Her alt bölümde şu sorular cevaplanıyor: Literatürde ne var? Bize ne kalıyor? Ne gerekiyor (GPU, veri, EVREN)? Risk nedir?

### 2.1 Türkçe önbellek doğrulayıcısı (öncelik: en yüksek)

**Literatürde ne var:** *Synchronous Verified Semantic Caching: An Empirical Study* (Xin ve Abouelseoud, arXiv'e gönderim 30 Kasım 2026) şu bulguları raporluyor:
- Gevşek bir sabit eşik, kıyaslara göre isteklerin %11–34'ünde yanlış cevap döndürüyor. Ancak yazarların kör insan kontrolü, yüksek benzerlik bölgesinde kıyas etiketlerinin gürültülü olduğunu gösteriyor; bu yüzden mutlak hata oranları olduğundan yüksek görünüyor, eşit hata oranındaki karşılaştırmalar ise geçerli.
- Kusursuz (kahin) bir doğrulayıcı aynı hata oranında isabet oranını 20–28 puan artırıyor; yani doğrulamanın büyük bir potansiyeli var.
- Hazır bir çapraz kodlayıcı (cross-encoder) yalnızca +0,9 ile +3,1 puan kazandırıyor (LmArena'da, dürüst kalibrasyonla), bir veri setinde ise net kayba yol açıyor.
- Hedef veriye ince ayar yapılınca AUC 0,72'den 0,88'e ve 0,60'tan 0,71'e çıkıyor; ince ayarlı doğrulayıcı üç veri setinde, dürüstçe kalibre edilmiş 18 çalışma noktasının hepsinde sabit eşiği geçiyor. Etiketlerdeki yaklaşık %30'luk gürültüye de dayanıyor.
- Taban oranı zamanla değişen (sürüklenen) trafikte ise ince ayar zarar veriyor; bunu basit bir değişim noktası testiyle tespit edebiliyorlar.

Apple'ın Krites sistemi doğrulamayı kritik yolun dışına taşıyor: eşiğin hemen altındaki adaylar için bir LLM hakemi asenkron çalışıyor ve kullanıcının gördüğü gecikme değişmiyor. Not: makalenin ana sonuçları gerçek bir LLM yerine kahin (oracle) hakemle alınmış.

**Bize kalan:** Bu çalışmaların hepsi İngilizce. cache_01, Türkçede olumsuzluk ve çekim varyantlarının gömme modellerini yanılttığını zaten gösterdi. Önerilen katkı:

1. **Türkçe çapraz kodlayıcı doğrulayıcı:** Tabanı mmBERT (laya'nın tabanı), Bilge-embedding-1B ya da Türkçe bir BERT olabilir. Etiketleri büyük modelin (`glm-5.3`) hakemliğiyle ve insan kontrolüyle üretilir; büyük modelin kararı küçük bir modele aktarılır (damıtma).
2. **Biçimbilim duyarlı özellikler:** cache_01'de normalizasyon gömme girdisi olarak işe yaramadı. Ama aynı bilgi doğrulayıcıya **ek özellik** olarak verilebilir: "iki sorgunun biçimbilimsel çözümlemesinde olumsuzluk eki farklı mı?", "sayılar ve tarihler aynı mı?", "kip/zaman eki farklı mı?". Biçimbilim, tezin "Türkçeye özgü" iddiasının merkezine böylece yeniden girer.
3. **Karşılaştırma kolları:** sabit eşik, vCache tarzı girdi başına eşik, hazır yeniden sıralayıcı (`qwen3-reranker-8b`), `clef`, LLM hakemi (Krites tarzı asenkron) ve ince ayarlı Türkçe doğrulayıcı.
4. **Ölçütler:** Yanlış kabul ve yanlış red oranları, Redis'in önerdiği P-CHR AUC (farklı önbellek kullanım düzeylerinde kesinlik) ve ORR (çevrimdışı sıralama kalitesinin dağıtımda ne kadarının korunduğu), eklenen gecikme.

**Gereken:** Etiketli veri (Bölüm 2.3'teki kıyas), tek bir H200'de birkaç saatlik ince ayar ya da daha küçük bir GPU. EVREN API'si yalnızca hakem etiketleri için.

**Risk:** Düşük. cache_01'in altyapısı hazır; ilk sonuç birkaç haftada alınabilir.

### 2.2 Türkçe önbellek gömme modeli (öncelik: yüksek)

**Literatürde ne var:** Gill vd. (2025), alana özel verilerle tek dönem (epoch) ince ayar yapılmış küçük gömme modellerinin, en iyi açık kaynak ve ticari modelleri önbellek kesinliği ve duyarlılığında geçtiğini gösteriyor; sentetik veri üretimi için de bir boru hattı öneriyor. Redis bu çizgide LangCache-Embed modellerini yayımladı; Ocak 2026'da çıkan v3-small yaklaşık 20 milyon parametreli ve 8 milyonun üzerinde etiketli çiftle eğitilmiş (v1'de bu sayı yaklaşık 323 bin idi). Redis'in 2026 çalışması ayrıca önemli bir uyarı yapıyor: çevrimdışı sıralama ölçütünde (PR-AUC) en iyi görünen modeller dağıtımda çoğu zaman en kötüsü oluyor; önbellek için model seçimi bir sıralama değil, eşik faydası problemi.

**Bize kalan:** LangCache modellerinin hepsi İngilizce. Türkçe zor negatiflerle (olumsuzluk, kip, sayı, aynı kök farklı niyet) karşıtlıklı öğrenmeyle eğitilmiş bir Türkçe önbellek gömmesi yok. Aday tabanlar: Bilge-embedding-1B (Türkçe tokenizer avantajı), mmBERT-base (hızlı) ve `qwen3-embedding-8b`'nin LoRA ile ince ayarı (en güçlü ama büyük).

**Gereken:** Birkaç bin ile birkaç on bin arası çift; H200'de birkaç saat.

**Risk:** Orta. Gömme modelinin ayrımı yalnız eşikle yapamaması temel bir sınır olabilir. Bu durumda 2.1'deki doğrulayıcı asıl katkı olur, gömme modeli yalnızca aday kalitesini artırır. Her iki sonuç da raporlanabilir.

### 2.3 Açık Türkçe kıyaslar: TR-CacheBench ve TR-RouterBench (öncelik: en yüksek)

**Literatürde ne var:** Türkçe parafraz kaynakları küçük ve eski: Turkish Paraphrase Corpus (2012) 1.270 çift içeriyor; Alkurdi vd. (2022) makine çevirisi ve benzerlik filtresiyle bir veri seti üretti; Aralık 2025 tarihli TrGLUE çalışması (Altinok) da parafraz, benzerlik ve çıkarım için çeviri STS dışında veri olmadığını belirtiyor (bu ifade, yukarıdaki iki parafraz kaynağını gözden kaçırıyor; ama genel tabloyu doğruluyor). Yönlendirme tarafında RouterBench, SPROUT ve R2-Bench gibi kıyaslar İngilizce. GitHub Copilot trafiğiyle çalışan HyDRA çalışmasında (Garg vd., 2026) Türkçe yalnızca 39 konuşmayla temsil ediliyor; bu kadar küçük bir örneklemle dile özgü sonuç güvenilir değil.

**Önerilen iki kıyas:**

- **TR-CacheBench:** Türkçe sorgu çiftleri ve "aynı cevabı hak ediyor mu?" etiketi. Kategoriler: yeniden ifade, çekim varyantı, aksansız yazım, Türkçe–İngilizce karışık yazım (olumlu); olumsuzluk eki, kip ve zaman eki, kişi eki, sayı ve tarih değişimi, aynı kök farklı niyet ("açar mısın" / "açabilir miyim") (olumsuz). Kısa komut tipi sorgular (TR-CBS-Komut) ve uzun bilgi soruları ayrı alt kümeler olarak. Kural tabanlı üretim + LLM üretimi + insan kontrolü.
- **TR-RouterBench:** Her Türkçe soru için EVREN'deki modellerin, farklı düşünme ayarlarıyla, k örneklemeli cevapları; doğruluk, girdi/çıktı/düşünme token'ı, gecikme ve fiyat. R2-Bench gibi bütçeyi sistematik olarak değiştiren ilk Türkçe kıyas olur.

**Neden önemli:** Kıyaslar tezden bağımsız atıf alır ve başkalarının üzerine çalışmasını sağlar.

**Risk:** Düşük; en çok emek isteyen kısım insan kontrolü. Etiketleyiciler arası uyum raporlanmalı.

### 2.4 Model × düşünme bütçesi yönlendiricisi (öncelik: yüksek)

**Literatürde ne var:**
- **RADAR (ICLR 2026):** Psikometriden esinlenerek farklı bütçelerle verilen cevaplardan bir madde tepki modeli öğreniyor; sorgu zorluğu ve "model–bütçe yeteneği" parametreleri yorumlanabilir.
- **R2-Router (ICML 2026):** Aynı modelin kalitesinin çıktı uzunluğuna göre değiştiğini hesaba katıp modeli ve uzunluk bütçesini birlikte seçiyor; bunun için bütçeyi sistematik değiştiren R2-Bench'i oluşturmuş.
- **Ares (2026):** Çok adımlı ajan görevlerinde her adım için düşünme çabasını hafif bir yönlendiriciyle seçiyor; her adımın başarısı için gereken en düşük çabayı bulan bir veri üretim süreci kuruyor.

**Bize kalan:** EVREN'de `deepseek-v4.1-flash` 1–100 arası düşünme bütçesi sunuyor, düşünme token'ları ayrı faturalanıyor ve pilot, düşünme kapalıyken amiral modelin en ucuz modelden iyi olmadığını gösterdi. Bu, RADAR/R2-Router tarzı yöntemleri **gerçek bir ulusal platformda, Türkçe ve gerçek fiyatla** ilk kez test etme fırsatı. Önerilen kollar: `laya` sıfır atış, Bilge/mmBERT tabanlı sınıflayıcı, IRT tabanlı (RADAR tarzı), doğruluk ve maliyeti ayrı tahmin eden (CARROT tarzı) ve margin tabanlı basamak (Ramirez vd.).

**Gereken:** TR-RouterBench verisi (EVREN kredisi); yönlendirici eğitimi küçük GPU'da bile yapılır.

**Risk:** Düşük–orta.

### 2.5 İstatistiksel garanti: "en fazla %x yanlış" sözü (öncelik: orta–yüksek)

**Literatürde ne var:** Uyumlu (conformal) tahmin ile yönlendirme ve basamak son bir yılda hızla çalışılıyor: RACER yönlendirmeyi yanlış yönlendirme riskini sınırlayan bir küme tahmini problemi olarak kuruyor; Conformal Cascade, kalibre edilmiş tahmin kümesi tek bir cevaba indiğinde kabul edip aksi halde üst modele geçiyor ve dağılımdan bağımsız bir doğruluk garantisi veriyor; çok aşamalı basamaklar için bileşimsel risk kontrolü de önerildi. vCache önbellek tarafında kullanıcı tanımlı hata sınırını garanti ediyor.

**Bize kalan:** Garantiyi **bütün hat için** vermek: önbellek doğrulayıcısı + yönlendirici + basamak birlikte. "Bu yapılandırma, %95 olasılıkla, yanıtların en fazla %2'sinde büyük modele göre doğruluk kaybı yaşar" gibi bir söz, savunma sanayii bağlamında "ucuz" olmaktan çok daha değerli. Uygulaması basit: ayrılmış bir kalibrasyon kümesi ve eşiklerin bu kümeyle seçilmesi.

**Risk:** Düşük; matematik hazır, emek kalibrasyon verisinde.

### 2.6 Güvenlik ve dayanıklılık (öncelik: yüksek — ekibin güçlü yanı ve SSB bağlamı)

**Literatürde ne var:**
- **Önbellek zehirleme:** NDSS 2026'da yayımlanan Wu vd. (Guanlong Wu) çalışması anlamsal önbelleğin zehirlenebildiğini ilk kez gösteriyor: saldırgan sıradan bir kullanıcı gibi hazırladığı benzer sorgularla önbelleğe kendi cevabını yerleştiriyor ve diğer kullanıcılar bu cevabı alıyor. Saldırı üç büyük genel bulutun hepsinde pratik, mevcut savunmalar (karşıt istem yöntemleri) etkisiz.
- **Anahtar çakışması:** Zhang vd. (2026) önbellek anahtarlarını bulanık özet (fuzzy hash) gibi ele alıp yanıt ele geçirmede yaklaşık %87 isabet ve gömme modelleri arasında yüksek aktarılabilirlik raporluyor (repoda var).
- **Savunmalar:** LaCache dayanıklı önbellek öneriyor; *Similarity Is Not Validity* zehirli anahtarların "yeniden yazım + artık" yapısını parça silme etkisiyle (Deletion Gain) tespit ediyor; %5 yanlış pozitifte zehirli girdilerin %82–98'ini engelliyor.
- **Zamanlama yan kanalları:** InputSnatch ve Song vd., ön ek ve anlamsal önbelleğin yanıt süresindeki farktan başka kullanıcıların girdilerinin çıkarılabildiğini gösteriyor. Addagada (2026, KVGov), güncel vLLM'deki 16 token'lık blok boyutunun serbest metin istemlerinde token token tahmin saldırısını pratikte etkisizleştirdiğini, ama şablon yapılı kurumsal istemlerde bu varsayımın çöktüğünü ve savunma gerektiğini belirtiyor (bu sonuç ölçümle değil akıl yürütmeyle veriliyor).
- **Yönlendirici saldırıları:** Shafran vd. (2025) sorgudan bağımsız "karıştırıcı" dizilerle yönlendiricinin her sorguyu pahalı modele gönderecek şekilde kandırılabildiğini, perplexity tabanlı savunmaların başarısız olduğunu gösteriyor. RerouteGuard (2026) bu saldırıları %99'un üzerinde tespit ediyor.

**Bize kalan:**
1. **Türkçe biçimbilimsel saldırı yüzeyi:** Bir ek değiştirerek anlamı tersine çeviren ama gömme benzerliğini koruyan sorgular (cache_01'de olumsuzlama varyantları kaynak soruya 0,97 benzerlikte çıktı) doğal bir zehirleme ve çakışma vektörü. Bu, literatürde hiç incelenmemiş, Türkçeye özgü bir tehdit.
2. **Tek mekanizmayla iki fayda:** 2.1'deki doğrulayıcının hem yanlış isabeti hem zehirlenmiş girdileri ne kadar engellediğini ölçmek. "Doğruluk için kurulan doğrulayıcı aynı zamanda güvenlik savunmasıdır" iddiası güçlü bir sonuç olur.
3. **Yönlendiricinin dayanıklılığı:** Eğitilen Türkçe yönlendiriciye karıştırıcı dizi saldırısı ve RerouteGuard tarzı bir savunma.
4. **Kiracı yalıtımı:** Önbelleğin kullanıcı ve kurum bazında bölümlenmesi (KVKK ve savunma sanayii gereksinimi) ile isabet oranı arasındaki ödünleşimin ölçülmesi.

**Gereken:** Kendi kurduğumuz önbellek ve yönlendirici; GPU gerektirmez.

**Etik sınır (önemli):** Saldırı deneyleri yalnızca **kendi kurduğumuz sistem** üzerinde yapılmalı. EVREN'in paylaşılan altyapısına (ör. başka kullanıcıların ön ek önbelleğine) yönelik zamanlama ya da zehirleme denemesi yapılmamalı. EVREN'e özgü bir zafiyet görülürse platformun resmî iletişim kanalı üzerinden sorumlu bildirim yapılmalı ve bu, tezde süreç olarak anlatılmalı.

### 2.7 Ajan adımı düzeyinde uygulama (öncelik: orta–yüksek)

**Literatürde ne var:** Agentic Plan Caching (NeurIPS 2025), tamamlanan ajan çalışmalarından plan şablonları çıkarıp benzer görevlerde küçük modellerle uyarlayarak maliyeti ortalama %50,31, gecikmeyi %27,28 düşürürken optimal doğruluğun %96,61'ini koruyor (arXiv v2; v1'de %46,62 ve %96,67). TweakLLM önbellekteki cevabı birebir döndürmek yerine küçük bir modelle yeni soruya uyarlıyor. Ares adım düzeyinde düşünme çabası seçiyor. TwinRouterBench (5_secim_degerlendirmesi, Bölüm 6) adım düzeyindeki kararların sonraki adımları bozup bozmadığını ölçüyor.

**Bize kalan:** Konu metni açıkça "çok adımlı ajan hatları" diyor; şu ana kadarki deneyler ise tek soruluk. Önerilen hat: TR-Mevzuat-SC üzerinde araç kullanan bir Türkçe mevzuat ajanı (arama, belge okuma, hesaplama). Üzerinde ölçülecekler: adım düzeyinde model ve düşünme bütçesi seçimi, adım ve plan önbelleği, önbellekteki cevabın küçük modelle uyarlanması ("2023 cirosu" sorusunun cevabını "2024 cirosu" için uyarlamak gibi). Konu metnindeki iki örnek ("belgedeki tarih nedir", "iki tabloyu karşılaştırıp yıllık artışı hesapla") tam olarak bu tür adımlar.

**Gereken:** Ajan çerçevesi ve TR-Mevzuat verisi; EVREN API'si.

**Risk:** Orta; ajan değerlendirmesi tek soruya göre daha gürültülü.

### 2.8 GPU yoğun, isteğe bağlı genişlemeler

Bu üç fikir ancak EVREN H200'lerinde kendi kodumuzu çalıştırabildiğimiz (açık soru, 5_secim_degerlendirmesi Bölüm 3.5) ve 2.1–2.4 tamamlandığı durumda değerlendirilmeli.

- **Basamak farkındalıklı eğitim:** Google'ın Cascade-Aware Training çalışması küçük modeli, basamaktaki yerini ve zor sorguların üst modele gideceğini bilerek eğitiyor; SuperGLUE, WMT22 ve FLAN2021'den 60'tan fazla görevde değerlendiriliyor. Türkçe bir küçük modeli (ör. Bilge-9B'nin talimat ince ayarlı hali ya da Qwen tabanlı bir model) bu şekilde eğitmek güçlü ama birkaç GPU-günü süren bir iş.
- **RL ile eğitilmiş yönlendirici:** Router-R1 (NeurIPS 2025) yönlendiricinin kendisini bir LLM yapıp "düşün" ve "yönlendir" eylemlerini RL ile öğretiyor; fiyat ve gecikme gibi basit model tanımlarıyla yeni modellere genelleşebiliyor. EVREN havuzu sürekli değiştiği için bu genelleme önemli, ama eğitim maliyeti yüksek.
- **Enerji ölçümü ve kendi barındırma laboratuvarı:** Modeller H200'de vLLM ya da SGLang ile kendimiz çalıştırılırsa NVML ile sorgu başına joule ölçülebilir. *Measured Joules, Learned Routes* (2026) ölçülmüş enerjiyle yönlendirme öğreniyor; Maliakel vd. (2025) sorguların %44,5'inde farklı boyuttaki modellerin benzer kalite verdiğini, GPU frekansını düşürmenin tek başına ortalama %42 enerji tasarrufunu yalnızca %1–6 gecikme artışıyla sağladığını raporluyor. Burada Pareto'nun eksenlerinden biri para yerine enerji olur; ayrıca P95 gecikme yük altında kontrollü ölçülebilir.

### 2.9 Türkçe token verimliliği (öncelik: orta, emeği düşük)

**Literatürde ne var:** Ahia vd. (2023) aynı içerik için dile göre API maliyetinin değiştiğini; "token vergisi" çalışmaları da token/kelime oranı (fertility) yükseldikçe maliyetin arttığını ve doğruluğun düştüğünü gösteriyor (Lundin vd. 2025'te bu ilişki Afrika dilleri üzerinde ve korelasyonel; Türkçe ölçülmemiş).
**Bize kalan:** EVREN'deki her modelin Türkçe token/kelime oranını ölçmek ve yönlendiricinin maliyet modeline eklemek. Aynı Türkçe soru iki modelde çok farklı sayıda token'a dönüşüyorsa, "ucuz model"in sıralaması değişebilir. Birkaç saatlik bir analizle tezde ayrı bir bulgu olarak yer alabilir.

### 2.10 Ana katkı olmayacak ama bilinmesi gerekenler

- **Ön ek önbelleği farkındalıklı yük dengeleme:** llm-d, NVIDIA Dynamo ve CacheRoute gibi sistemlerle olgunlaşmış bir sistem alanı. Kendi barındırma yapılırsa ölçüm aracı olarak kullanılabilir.
- **Anlamsal KV önbelleği yeniden kullanımı:** SemShareKV ve KVShare (ilk sürümü; güncel sürüm çok kiracılı KV yeniden kullanımına odaklanıyor) benzer ama birebir aynı olmayan istemlerin KV önbelleğini paylaşıyor. Model içi erişim gerektirdiği için ancak kendi barındırmada mümkün; kapsam dışı bırakılmalı.
- **Uç–bulut yönlendirme:** Cihazdaki küçük model ile buluttaki büyük model arasında yönlendirme (HybridFlow; ConsRoute bulut–uç–cihaz üç katmanlı) ekibin gömülü sistem deneyimine uyuyor ve SAYZEK-ATP'de uç cihazlara yönelik başka konular da var. Ancak bu tezin kapsamını dağıtır; ileride ayrı bir proje olarak düşünülebilir.

---

## 3. Önerilen paket

### 3.1 Tez cümlesi

> Türkçe LLM hatlarında önbellek, yönlendirme ve basamağı birlikte ele alan, **Türkçeye özel eğitilmiş doğrulama** ile yanlış isabeti ve saldırıları sınırlayan, **istatistiksel garantili** ve **adım düzeyinde** çalışan bir orkestrasyon katmanı; bunu mümkün kılan açık Türkçe kıyaslar ve modellerle birlikte.

### 3.2 Katkılar

| # | Katkı | Tür | Dayandığı bölüm | Özgünlük gerekçesi |
|---|---|---|---|---|
| K1 | **TR-CacheBench**: Türkçe önbellek eşdeğerliği ve zor negatif kıyası | Açık veri seti | 2.3 | Türkçe ya da eklemeli dil için yok |
| K2 | **Türkçe önbellek doğrulayıcısı** (biçimbilim duyarlı, damıtılmış çapraz kodlayıcı) ve **Türkçe önbellek gömmesi** | Açık model(ler) | 2.1, 2.2 | İnce ayarın gerekli olduğu gösterildi ama Türkçe doğrulayıcı yok |
| K3 | **TR-RouterBench** ve model × düşünme bütçesi yönlendiricisi, gerçek EVREN fiyatıyla | Açık veri seti + yöntem | 2.3, 2.4 | Türkçe yönlendirme verisi yok; düşünme bütçesi gerçek platformda ilk kez |
| K4 | Bütün hat için **hata oranı garantisi** ve doğruluk kaybının bileşenlere ayrıştırılması | Yöntem | 2.5 | Garanti önbellek + yönlendirici + basamak için birlikte verilmemiş |
| K5 | **Güvenlik değerlendirmesi**: Türkçe biçimbilimsel zehirleme ve çakışma saldırıları, yönlendirici dayanıklılığı, doğrulayıcının savunma olarak etkisi | Ampirik çalışma | 2.6 | Türkçe saldırı yüzeyi incelenmemiş; doğruluk ve güvenliği tek mekanizmayla bağlıyor |
| K6 | Türkçe mevzuat ajanında **adım düzeyinde** uygulama | Sistem + değerlendirme | 2.7 | Konu metninin "ajan hattı" şartını karşılıyor |

Destekleyici bulgular: Türkçe token verimliliği (2.9), `auto` yönlendirmeyle karşılaştırma ve EVREN'e öneri, varsa enerji ölçümü (2.8).

### 3.3 SAYZEK çıktılarıyla eşleşme

| Konu metnindeki çıktı | Karşılayan katkı |
|---|---|
| Zorluk tahminli yönlendirici modül | K3 (+ K5'teki dayanıklılık) |
| Anlamsal önbellek bileşeni | K1, K2 (+ K5'teki güvenlik) |
| Maliyet–doğruluk Pareto analizi | K3, K4; eksenler: doğruluk, P95, maliyet, isteğe bağlı enerji |
| Yapılandırma öneri raporu | K4'ün garantili yapılandırma seçimi ve EVREN'e öneriler |

Konu metnindeki "Türkçe çekimlenme varyantlarının kök çözümlemesiyle normalleştirilmesi" maddesi de karşılanıyor, ama farklı bir sonuçla: normalizasyonun gömme girdisi olarak zarar verdiği, doğrulayıcı özelliği olarak ise yeniden değerlendirileceği gösteriliyor. Bu, olumsuz ama dürüst ve öğretici bir bulgu.

### 3.4 Neden "ucuzlatma"dan daha güçlü bir hikâye

Önceki çerçeve "aynı doğruluğu daha ucuza" idi. Yeni çerçeve **"Türkçe LLM sistemlerini güvenilir kılmak"**: yanlış cevabı sınırlamak, saldırılara dayanmak, garantili yapılandırma önermek ve bunun için gereken açık kaynakları üretmek. Maliyet ve gecikme hâlâ ölçülüyor ama tek hedef değil. Bu çerçeve hem savunma sanayii bağlamına hem de ekibin güvenlik deneyimine daha iyi oturuyor.

---

## 4. Öncelik ve takvim

SAYZEK-ATP 2026–2027 akademik yılını kapsadığı için Haziran 2027'ye kadar zaman olduğu varsayıldı. Gerçek teslim tarihleri farklıysa takvim kaydırılmalı.

| Dönem | İş | Çıktı |
|---|---|---|
| **Aralık (2 hafta)** | Boşluk analizindeki yanlış iddianın düzeltilmesi; cache_02: hazır doğrulayıcılarla (reranker, `clef`, LLM hakemi) ilk doğrulama deneyi; TR-CacheBench kategorilerinin ve etiketleme rehberinin yazılması | Doğrulamanın Türkçede gerekliliğinin ilk kanıtı |
| **Ocak** | TR-CacheBench v1 (kural + LLM üretimi + insan kontrolü, etiketleyiciler arası uyum); Türkçe doğrulayıcının ilk ince ayarı; token verimliliği analizi | K1 taslağı, K2 ilk sonuç |
| **Şubat** | TR-RouterBench veri toplama (model × düşünme bütçesi × k örnekleme); yönlendirici kolları | K3 |
| **Mart** | Uyumlu kalibrasyon ve uçtan uca hat; kayıp ayrıştırması; Pareto analizi | K4 |
| **Nisan** | Güvenlik deneyleri (yalnız kendi sistemimizde); doğrulayıcının savunma etkisi; yönlendirici dayanıklılığı | K5 |
| **Mayıs** | Türkçe mevzuat ajanında adım düzeyinde uygulama; isteğe bağlı GPU genişlemeleri | K6 |
| **Haziran** | Yazım, açık kaynakların yayımlanması (Hugging Face ve EVREN), yapılandırma öneri raporu | Tez ve makale taslağı |

**Önce yapılmayacaklar:** RL ile eğitilmiş yönlendirici, basamak farkındalıklı eğitim, anlamsal KV paylaşımı, uç–bulut yönlendirme. Bunlar ancak takvim önde giderse ve H200'de özel iş çalıştırma izni varsa.

**Kaynak notu:** Bir H200 saati 10 CR ve başlangıç kredisi 100 CR, yani yaklaşık 10 GPU-saati. K2'deki ince ayarlar bu sınıra sığar; Bölüm 2.8'deki işler sığmaz ve ek kredi gerektirir.

---

## 5. Açık sorular

1. EVREN H200'lerinde kendi kodumuzu (ince ayar, vLLM) çalıştırabiliyor muyuz? K2'nin bir kısmı ve Bölüm 2.8 buna bağlı. Değilse K2 eğitimleri Colab ya da üniversite GPU'sunda da yapılabilir.
2. SAYZEK mentoru güvenlik boyutunu (K5) konuya uygun buluyor mu? Mentorla erkenden konuşulmalı.
3. TR-CacheBench ve TR-RouterBench hangi lisansla yayımlanacak? TurkishMMLU ve TR-Mevzuat'tan türetilen kısımlar kaynak lisanslarına bağlı.
4. Etiketleme için ekipte kaç kişi ve ne kadar zaman ayrılabilir? İnsan kontrolü K1'in kalitesini belirliyor.

---

## Kaynaklar

**Doğrulamalı önbellek ve önbellek modelleri**
- Xin ve Abouelseoud, *Synchronous Verified Semantic Caching: An Empirical Study*, arXiv 2611.40702 (gönderim 30 Kasım 2026) — https://arxiv.org/abs/2611.40702
- Singh vd. (Apple), *Asynchronous Verified Semantic Caching for Tiered LLM Architectures* (Krites), arXiv 2602.13165 — https://arxiv.org/abs/2602.13165
- Baral vd. (Redis ve NYU), *Closing the Operational Gap in Semantic Caching*, EMNLP 2026 Industry Track, arXiv 2606.19719 — https://arxiv.org/abs/2606.19719
- Gill vd., *Advancing Semantic Caching for LLMs with Domain-Specific Embeddings and Synthetic Data*, arXiv 2504.02268 (repoda var) — https://arxiv.org/abs/2504.02268
- Redis, *Introducing langcache-embed-v3-small* (Ocak 2026) — https://redis.io/blog/introducing-langcache-embed-v3-small/

**Güvenlik**
- Wu vd., *When Cache Poisoning Meets LLM Systems: Semantic Cache Poisoning and Its Countermeasures*, NDSS 2026 — https://www.ndss-symposium.org/ndss-paper/when-cache-poisoning-meets-llm-systems-semantic-cache-poisoning-and-its-countermeasures/
- Wu vd. (Xiangfan Wu; yukarıdaki Guanlong Wu'dan farklı), *Cache Me, Catch You: Cache Related Security Threats in LLM Serving Frameworks*, NDSS 2026; LLM servis çerçevelerinde önbellek kaynaklı altı saldırı vektörü — https://www.ndss-symposium.org/wp-content/uploads/2026-f2812-paper.pdf
- Zhang vd., *From Similarity to Vulnerability: Key Collision Attack on LLM Semantic Caching*, ICML 2026, arXiv 2601.23088 (repoda var) — https://arxiv.org/abs/2601.23088
- Liang vd., *LaCache: Robust Semantic Caching for LLM Serving*, NeurIPS 2026, arXiv 2608.01718 — https://arxiv.org/abs/2608.01718
- Zhang vd., *Similarity Is Not Validity: Defending LLM Semantic Caches Against Poisoning*, arXiv 2609.35908 — https://arxiv.org/abs/2609.35908
- Zheng vd., *InputSnatch: Stealing Input in LLM Services via Timing Side-Channel Attacks*, arXiv 2411.18191 — https://arxiv.org/abs/2411.18191
- Song vd., *The Early Bird Catches the Leak: Unveiling Timing Side Channels in LLM Serving Systems*, IEEE TIFS, arXiv 2409.20002 — https://arxiv.org/abs/2409.20002
- Addagada, *Governing the KV Cache: Preventing Timing Side-Channel Leakage in Multi-Tenant LLM Inference* (KVGov), arXiv 2608.09225 — https://arxiv.org/abs/2608.09225
- Shafran vd., *Rerouting LLM Routers*, arXiv 2501.01818 — https://arxiv.org/abs/2501.01818
- Zhang vd., *RerouteGuard: Understanding and Mitigating Adversarial Risks for LLM Routing*, arXiv 2601.21380 — https://arxiv.org/abs/2601.21380

**Yönlendirme ve düşünme bütçesi**
- Fernandez vd., *RADAR: Reasoning–Ability and Difficulty-Aware Routing for Reasoning LLMs*, ICLR 2026, arXiv 2509.25426 — https://arxiv.org/abs/2509.25426
- Xue vd., *R2-Router: A New Paradigm for LLM Routing with Reasoning*, ICML 2026, arXiv 2602.02823 — https://arxiv.org/abs/2602.02823
- Yang vd., *Ares: Adaptive Reasoning Effort Selection for Efficient LLM Agents*, arXiv 2603.07915 — https://arxiv.org/abs/2603.07915
- Zhang vd., *Router-R1: Teaching LLMs Multi-Round Routing and Aggregation via Reinforcement Learning*, NeurIPS 2025, arXiv 2506.09033 — https://arxiv.org/abs/2506.09033
- Garg vd., *HyDRA: Hybrid Dynamic Routing Architecture for Heterogeneous LLM Pools*, arXiv 2605.17106 (Türkçe sayısı: Ek G, Tablo 22) — https://arxiv.org/abs/2605.17106

**İstatistiksel garanti**
- Hao vd., *RACER: Risk-Aware Calibrated Efficient Routing for Large Language Models*, arXiv 2603.06616 — https://arxiv.org/abs/2603.06616
- Dou vd., *Conformal Cascade: Distribution-Free Accuracy Guarantees for Multi-Tier LLM Inference*, arXiv 2607.25018 — https://arxiv.org/abs/2607.25018
- Sun vd., *Compositional Conformal Risk Control for Multi-Stage LLM Cascades* (CompCRC), arXiv 2611.11114 — https://arxiv.org/abs/2611.11114
- Uddin ve Bauer, *Conformal LLM Routing with Distribution-Free Safety Guarantees*, ACL 2026 SRW — https://aclanthology.org/2026.acl-srw.70/
- Su vd., *CP-Router: An Uncertainty-Aware Router Between LLM and LRM*, arXiv 2505.19970 — https://arxiv.org/abs/2505.19970

**Ajan önbellekleme ve cevap uyarlama**
- Zhang (Qizheng) vd., *Agentic Plan Caching: Test-Time Memory for Fast and Cost-Efficient LLM Agents*, NeurIPS 2025, arXiv 2506.14852 — https://arxiv.org/abs/2506.14852
- *TweakLLM: A Routing Architecture for Dynamic Tailoring of Cached Responses*, arXiv 2507.23674 — https://arxiv.org/abs/2507.23674
- Köster vd., *MemBoost: A Memory-Boosted Framework for Cost-Aware LLM Inference*, ICML 2026 MemFM Workshop, arXiv 2603.26557 — https://arxiv.org/abs/2603.26557

**Basamak eğitimi**
- Wang (Congchao) vd. (Google), *Cascade-Aware Training of Language Models*, arXiv 2406.00060 — https://arxiv.org/abs/2406.00060
- Wu (Yu) vd., *From Deferral to Learning: Online In-Context Knowledge Distillation for LLM Cascades*, arXiv 2509.22984 — https://arxiv.org/abs/2509.22984

**Enerji ve servis sistemleri**
- *Measured Joules, Learned Routes: Learning to Route for Energy-Efficient LLM Serving*, arXiv 2609.23085 — https://arxiv.org/abs/2609.23085
- Maliakel vd., *Characterizing LLM Inference Energy-Performance Tradeoffs across Workloads and GPU Scaling*, arXiv 2501.08219 — https://arxiv.org/abs/2501.08219
- *CacheRoute: Planned Prefix-Affinity Routing for Large-Scale LLM Serving*, arXiv 2608.19677 — https://arxiv.org/abs/2608.19677
- Zhao ve Mastorakis, *SemShareKV: Efficient KVCache Sharing for Semantically Similar Prompts via Token-Level LSH Matching*, Findings of IJCNLP-AACL 2025 — https://aclanthology.org/2025.findings-ijcnlp.25/

**Türkçe ve çok dillilik**
- Altinok, *Introducing TrGLUE and SentiTurca: A Comprehensive Benchmark for Turkish General Language Understanding and Sentiment Analysis*, arXiv 2512.22100 — https://arxiv.org/abs/2512.22100
- Demir vd., *Turkish Paraphrase Corpus*, LREC 2012 — https://aclanthology.org/L12-1577/
- Alkurdi vd., *Semantic Similarity Based Filtering for Turkish Paraphrase Dataset Creation*, ICNLSP 2022 — https://aclanthology.org/2022.icnlsp-1.14/
- *TurkBench: A Benchmark for Evaluating Turkish Large Language Models*, arXiv 2601.07020 — https://arxiv.org/abs/2601.07020
- Ahia vd., *Do All Languages Cost the Same? Tokenization in the Era of Commercial Language Models*, arXiv 2305.13707 — https://arxiv.org/abs/2305.13707
- Petrov vd., *Language Model Tokenizers Introduce Unfairness Between Languages*, arXiv 2305.15425 — https://arxiv.org/abs/2305.15425
- Lundin vd., *The Token Tax: Systematic Bias in Multilingual Tokenization*, arXiv 2509.05486 — https://arxiv.org/abs/2509.05486

**Uç–bulut (kapsam dışı, bilgi için)**
- Dong vd., *HybridFlow: Resource-Adaptive Subtask Routing for Efficient Edge-Cloud LLM Inference*, ICML 2026, arXiv 2512.22137 — https://arxiv.org/abs/2512.22137
- Qiao vd., *ConsRoute: Consistency-Aware Adaptive Query Routing for Cloud-Edge-Device Large Language Models*, arXiv 2603.21237 — https://arxiv.org/abs/2603.21237

**Doğrulama notu (16 Aralık 2026):** Bu listedeki her kaynağın arXiv, ACL Anthology, NDSS ya da yayıncı sayfası açıldı ve başlık, yazar ve ana iddialar özetle karşılaştırıldı. Bulunan farklar metinde düzeltildi. Venue bilgileri çoğunlukla yazarların arXiv notlarından alındı, bildiri kitaplarından ayrıca kontrol edilmedi. Sayısal iddialar özetlerle doğrulandı; HyDRA, Agentic Plan Caching ve KVGov için tam metne de bakıldı; Synchronous Verified Semantic Caching'in sayıları yalnızca özetten doğrulandı.

**Program bilgisi**
- YÖK, *Academic Thesis Program Bears First Fruit* (Temmuz 2025); YÖK–SSB Akademik Tez Programı (ATP) ve SAYZEK — https://www.yok.gov.tr/en/news/academic-thesis-program-bears-first-fruit-nm4Ok
