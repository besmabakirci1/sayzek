# SAYZEK Akademik Tez Programı — 1. Gelişme Raporu (TASLAK)

> **Taslak notu (silinecek):** SAYZEK-ATP raporları için kamuya açık bir şablon yok; raporlar atp.sayzek.org.tr portalından yükleniyor. Portalda form ya da şablon varsa bu metin ona göre bölünmeli; yoksa mentora sorulmalı. Bölümler resmî konu listesindeki 46 numaralı konunun beklenen çıktılarına (yönlendirici modül, anlamsal önbellek bileşeni, Pareto analizi, yapılandırma öneri raporu) göre kuruldu. Köşeli parantezli yerler doldurulacak.

**Tez başlığı:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu
**Öğrenci:** [ad soyad, üniversite, program]
**Danışman:** [ad soyad]
**Ekip:** [ad soyad]
**Rapor dönemi:** Eylül – Aralık 2026
**Teslim:** 18 Aralık 2026

---

## 1. Özet

Bu dönemde tezin literatür temeli kuruldu, ulusal EVREN altyapısı incelendi, üç pilot deney yapıldı ve bulgulara dayanan uçtan uca bir prototipin ilk sürümü kuruldu. Literatür taramasında 153 çalışma incelendi, 37'si tam metin okundu ve 2025–2026 ön baskıları özgünlük iddialarına karşı tek tek kontrol edildi. Tarama, yönlendirme ve önbellekleme alanlarında İngilizce için yoğun çalışma olduğunu, **Türkçe ya da başka bir eklemeli dil için ise bu eksenlerin hiçbirinde akademik çalışma bulunmadığını** gösterdi.

Pilot deneylerden üç ana bulgu çıktı:

1. **Yönlendirme:** EVREN'deki beş model 200 Türkçe soruda karşılaştırıldı. Her soruyu onu doğru cevaplayan en ucuz modele gönderen kahin (oracle) yönlendirici, en pahalı modelin maliyetinin %11'iyle %94 doğruluğa ulaşıyor; en pahalı model tek başına %78'de kalıyor. İyi bir yönlendiricinin kazanabileceği alan büyük.
2. **Önbellek (cache_01):** Dört gömme modeli ve beş Türkçe normalizasyon yöntemi 1351 sorguda denendi. Hiçbir yapılandırma, yanlış isabet payını %5'in altına indirirken anlamlı bir isabet oranı sağlayamadı. Olumsuzlama ve tek kelime değişimi içeren sorular kaynak soruya 0,97'ye varan benzerlikte çıkıyor. Kök bulma gibi Türkçe normalizasyonlar sonucu kötüleştirdi.
3. **Doğrulama (cache_02):** Önbellek isabetini ikinci bir modelle doğrulamak sorunu büyük ölçüde çözüyor. EVREN'deki `clef` karar modeli ile, dürüst kalibrasyonda yanlış isabet payı %4,1'de tutulurken isabet oranı **%96,8**'e çıktı (yalnız gömme eşiğiyle bu hedefte isabet oranı %0). Ancak doğrulama çağrı başına ~1,2 sn ekliyor; bu, tezin bundan sonraki ana katkısını belirliyor: **Türkçeye özel, hızlı, damıtılmış bir doğrulayıcı**.

Bu bulgular üzerine dönemin sonunda üç altyapı bileşeni kuruldu (Bölüm 3.7): EVREN'in önüne konan, OpenAI uyumlu bir Türkçe doğrulamalı önbellek vekili; 4737 çiftlik Türkçe önbellek kıyas setinin ilk sürümü (TR-CacheBench v0); ve damıtılmış doğrulayıcının eğitim hattı. Bunlar henüz sonuç değil, bir sonraki dönemin deneylerinin zeminidir.

Bu bulgularla tezin çerçevesi "aynı doğruluğu daha ucuza" hedefinden **"Türkçe LLM hatlarını güvenilir ve verimli kılmak"** hedefine genişletildi (Bölüm 4).

---

## 2. Amaç ve kapsam

Çok adımlı LLM ajan hatlarında her adımın zorluğunu tahmin edip kolay adımları küçük modele, zor adımları büyük modele yönlendirmek; tekrar eden Türkçe sorguları anlamsal önbellekle karşılamak. Hedef, doğruluğu koruyarak gecikmeyi (ortalama ve P95) ve token maliyetini düşürmek.

Konu metnindeki çıktılar: zorluk tahminli yönlendirici modül, anlamsal önbellek bileşeni, maliyet–doğruluk Pareto analizi ve yapılandırma öneri raporu.

---

## 3. Bu dönemde yapılan çalışmalar

### 3.1 Literatür taraması

- **Kapsam:** Yönlendirme, basamaklı çağrı (cascade) ve anlamsal önbellek alanlarında 153 çalışma sekiz kategoride sınıflandırıldı; 37 temel çalışma tam metin okundu. Her çalışma için karar birimi, değerlendirme dili, maliyet modeli, gecikme ölçümü ve hata ayrıştırması karşılaştırıldı.
- **Güncel ön baskılar:** 2025–2026 ön baskıları özgünlük iddialarına karşı tarandı. Bu tarama iki iddianın artık özgün olmadığını gösterdi ve tez buna göre konumlandırıldı:
  - Ajan adımında model değiştirmenin ön ek önbelleği maliyeti (Eylül–Kasım 2026'da en az dört çalışma).
  - Doğrulamalı anlamsal önbellek (İngilizce için vCache, Apple Krites, Redis'in önbelleğe özel modelleri, Xin ve Abouelseoud 2026).
- **Açık kalan alanlar:** Türkçe ya da eklemeli dil için yönlendirme ve önbellek çalışması yok; önbellek, yönlendirme ve basamaklı çağrıyı birlikte ele alıp doğruluk kaybını bileşenlerine ayıran çalışma yok; Türkçe yönlendirme ve önbellek kıyas veri seti yok.
- **Kaynak doğrulama:** Kaynak listesindeki her çalışmanın kimliği, yazarları ve sayısal iddiaları birincil kaynaktan kontrol edildi.

### 3.2 EVREN altyapısının incelenmesi

EVREN LLM ağ geçidindeki model havuzu, fiyatlandırma ve platform davranışı incelendi. Tez açısından önemli özellikler:

- Fiyatı ~15 kat farklı sohbet modelleri (`gemma-4-31b`, `qwen3.8-flash-next`, `deepseek-v4.1-flash`, `glm-5.3`), gömme (`qwen3-embedding-8b`), yeniden sıralayıcı (`qwen3-reranker-8b`) ve karar modelleri (`clef`, `laya`).
- Hafta içi 09:00–18:00 arası ×2 yoğun saat fiyatı, önbellekli girdi indirimi (modele göre 5–50 kat ucuz) ve sunucu tarafı ön ek önbelleği.
- Yük temelli bir `auto` yönlendirici: pilot deneyde 200 isteğin 200'ünü aynı modele gönderdi, yani sorgu zorluğuna bakmıyor. Tezin yönlendiricisi için doğal bir karşılaştırma noktası.

### 3.3 Veri setleri

GitHub, Hugging Face ve EVREN Keşif Merkezi'nde 51'den fazla Türkçe veri seti boyut, lisans ve etiket kaynağı açısından incelendi. Üç veri setinden oluşan bir plan hazırlandı: zorluk/yönlendirme (D1), önbellek eşleşme (D2) ve iş yükü izi (D3). Kullanılacak başlıca kaynaklar: TurkishMMLU (insan zorluk etiketli), TR-Mevzuat-SC (belgeye dayalı soru-cevap) ve TR-CBS-Komut (komut varyantları).

### 3.4 Pilot deney 1: yönlendirme

200 TurkishMMLU sorusu (konu × insan zorluğu tabakalı) beş EVREN modeline düşünme kapalı olarak soruldu. Toplam maliyet ≈0,37 CR.

| Strateji | Doğruluk | `glm-5.3`'e göre maliyet |
|---|---|---|
| Hep `glm-5.3` (en pahalı) | %78 | %100 |
| Hep `gemma-4-31b` (en ucuz) | %82 | %7 |
| EVREN `auto` | %71 | %7 |
| **Kahin yönlendirici (üst sınır)** | **%94** | **%11** |

Bulgular:
- Düşünme kapalıyken en pahalı model en ucuzdan iyi değil; yönlendirme kararı **model × düşünme bütçesi** uzayında verilmeli.
- İnsanlar için "zor" olan 68 sorunun 49'unu en ucuz model doğru cevapladı; insan zorluk etiketi iyi bir yönlendirme sinyali değil, model temelli etiket gerekli.
- Gecikme fiyattan bağımsız: en ucuz modelin P95 gecikmesi 27,7 sn, en pahalınınki 5,5 sn. Bütçe duyarlı modda anlık yük sinyali gerekli.

### 3.5 Pilot deney 2 (cache_01): gömme tabanlı Türkçe önbellek

193 TurkishMMLU sorusu önbelleğe alındı. Her soru için LLM ile isabet etmesi gereken (yeniden ifade, biçimbilimsel varyant, aksansız yazım) ve etmemesi gereken (tek varlık/sayı değişimi, olumsuzlama) toplam 1351 sorgu üretildi. Dört gömme modeli (`qwen3-embedding-8b`, Bilge-embedding-1B, BGE-M3, multilingual-e5-large) beş normalizasyonla (ham, küçük harf, ASCII, kök bulma, ilk 5 harf) denendi.

- En iyi yapılandırmada (Bilge-embedding-1B, ham metin), isabet oranı en az %50 tutulduğunda dönen cevapların **en az %36,0'ı yanlış**; `qwen3-embedding-8b` %36,6 ile çok yakın. Yanlış isabet payını %5'e indiren bir eşik yok.
- **Veri düzeltmesi:** TurkishMMLU metinlerinin NFD Unicode biçiminde olduğu, LLM'in ürettiği varyantların ise NFC olduğu fark edildi. Bütün metinler NFC'ye çevrilip dört modelle deney yeniden çalıştırıldı; ana bulgu değişmedi. Düzeltme öncesinde `qwen3-embedding-8b` %29,5 ile öndeydi; bu üstünlük büyük olasılıkla kodlama uyuşmazlığından kaynaklanıyordu.
- Yanlış isabetlerin tamamı olumsuz varyantlardan geliyor: olumsuzlanmış ya da tek kelimesi değişmiş soru, kaynağa yeniden ifadeden daha benzer çıkabiliyor.
- Kök bulma ve diğer normalizasyonlar gömme girdisi olarak sonucu kötüleştirdi. Konu metnindeki "kök çözümlemesiyle normalleştirme" önerisi bu biçimiyle işe yaramıyor; biçimbilimsel bilgi doğrulayıcıya özellik olarak verilecek.
- Yerel donanımda çalışan Bilge-embedding-1B, EVREN'deki 8B'lik `qwen3-embedding-8b` kadar iyi (sorgu başına ~45 ms, Mac). Bu yüzden prototipte gömme modeli olarak Bilge kullanılıyor.

### 3.6 Pilot deney 3 (cache_02): önbellek isabetinin doğrulanması

cache_01'deki her sorgu için en yakın önbellek sorusu, EVREN'deki hazır doğrulayıcılara "aynı cevabı mı gerektirir?" diye soruldu. Eşikler veri yarısında seçilip öbür yarısında ölçüldü (dürüst kalibrasyon).

| Yöntem | AUC | Yanlış isabet ≤ %5 hedefinde isabet oranı | Ek gecikme (medyan) |
|---|---|---|---|
| Yalnız gömme eşiği | 0,67 | %0 | – |
| Sözcüksel kural (maliyetsiz) | 0,67–0,71 | %0,6 | ~0 |
| `qwen3-reranker-8b` (talimatlı) | 0,93 | %72 | 0,26 sn |
| **`clef` karar modeli** | **0,99** | **%97** (fiilî yanlış isabet payı %4,1) | 1,2 sn |
| `laya` karar modeli (mmBERT tabanlı) | 0,72 | %6 | 0,26 sn |
| `glm-5.3` hakemi (LLM) | 0,63 | %21 | 3,3 sn |
| `deepseek-v4.1-flash` hakemi (LLM) | 0,95 | %91 | 4,4 sn |

Gecikme ve maliyet simülasyonu (pilot 1'deki gerçek `glm-5.3` gecikme ve maliyetiyle):

| Senaryo | Medyan gecikme | P95 | Göreli maliyet |
|---|---|---|---|
| Önbelleksiz | 2,25 sn | 5,56 sn | %100 |
| Gömme → `clef` → (ret ise) LLM | 1,65 sn | 6,34 sn | %60 |
| `clef` ile LLM paralel | 1,47 sn | 5,00 sn | %117 |
| Damıtılmış küçük doğrulayıcı (varsayım: 30 ms) | 0,13 sn | 4,90 sn | %43 |

Yorum:
- Doğrulama, Türkçe önbelleğin yanlış isabet sorununu çözüyor; hazır bir karar modeli bile yeterli doğrulukta.
- Her doğrulayıcı işe yaramıyor: `laya` küçük (mmBERT tabanlı) bir karar modeli ve Türkçe zor negatiflerde başarısız (AUC 0,72). Yani küçük bir modelin bu işi kendiliğinden öğrenmesi beklenemez; Türkçe veriyle hedefli damıtma gerekir. LLM hakemleri ise hem yavaş hem tutarsız: `glm-5.3` ile `deepseek-v4.1-flash` kararlarının yalnızca %62'si uyuşuyor.
- Ancak doğrulama gecikmesi, kısa cevaplarda önbelleğin hız kazancını siliyor. Doğrulayıcıyı LLM ile paralel çalıştırmak gecikmeyi düşürüyor ama maliyeti artırıyor.
- En iyi senaryo, `clef`'in kararlarıyla eğitilmiş küçük bir Türkçe doğrulayıcı. Bu senaryo bir sonraki dönemin ana işi.
- **Sınırlılık:** cache_02, NFC düzeltmesinden önce çalıştırıldı: aday seçimi ve doğrulayıcılara giden metinler düzeltilmemiş haliyle. Önbellek soruları NFD, varyantların çoğu NFC olduğundan bu fark yüzeysel benzerliği düşürüp doğrulayıcıların işini kolaylaştırmış olabilir. Deney NFC'li metinlerle tekrarlanacak (~0,5 CR, LLM hakemleri hariç).
- **Sınırlılık:** Varyantlar LLM ile üretildi ve farklar belirgin. Gerçek trafikte farklar daha ince olacağından insan kontrollü, daha zor bir kıyas seti (TR-CacheBench) hazırlanacak.

### 3.7 Uçtan uca prototip ve TR-CacheBench v0

Pilot bulgularını bir sonraki dönemde ölçülebilir kılmak için üç bileşen kuruldu. Bu bölümdeki bileşenler çalışır durumda ama henüz değerlendirme sonucu üretmedi; sayısal iddia içermiyor.

**Doğrulamalı önbellek vekili (`src/sayzek/`).** EVREN ağ geçidinin önüne konan, OpenAI uyumlu bir ara katman. İstemci değişiklik yapmadan kullanabiliyor. Bir isteğin izlediği yol:

1. Sorgu yerelde Bilge-embedding-1B ile gömülür ve kurum (kiracı) bölümündeki en yakın önbellek girdisi bulunur.
2. Maliyetsiz bir sözcüksel kural sayı ve olumsuzluk gibi açık farklara itiraz eder.
3. Küçük yerel doğrulayıcı "aynı cevap" olasılığını verir; emin olduğu durumda önbellekten dönülür, emin olmadığı gri bölgede `clef`'e sorulur.
4. `clef` seri ya da LLM çağrısıyla **paralel (spekülatif)** çalışabilir; `clef` "aynı" derse LLM çağrısı iptal edilir.
5. Iskalanan sorgular yönlendiriciyle bir EVREN modeline gider; cevap önbelleğe yazılır.

Eşikler bölünmüş uyumlu (conformal) kalibrasyonla, yanlış isabet payının üst güven sınırı hedefin altında kalacak şekilde seçiliyor. Her karar katman, benzerlik, puan, gecikme ve kredi ile kaydediliyor; bu kayıtlar Pareto analizinin girdisi olacak. Ölçütler deneylerle aynı kodu kullanıyor ve 44 otomatik testle denetleniyor.

**TR-CacheBench v0 (`data/tr_cachebench/`).** Türkçe önbellek eşdeğerliği kıyas setinin ilk sürümü:

- 4737 çift (2504 "aynı cevap", 2233 "farklı cevap"), 1702 kaynak grup. Eğitim/geliştirme/test bölmesi gruba göre yapıldı (3289 / 729 / 719); aynı sorunun türevleri iki bölmeye düşmüyor.
- Kaynaklar: TR-CBS-Komut (3144 çift; etiket kesin, altın komut eşleşmesinden) ve TR-Mevzuat-SC (1593 çift; etiket LLM üreticinin niyetinden).
- Zor negatif kategorileri: komşu soru, parametre değişimi, sayı ve varlık değişimi, olumsuzlama, kip; olumlu kategoriler: yeniden ifade, biçimbilimsel varyant, aksansız yazım.
- cache_01'deki TurkishMMLU soruları test için kilitli; eğitim verisine girmedikleri programla denetleniyor.

**Damıtılmış doğrulayıcı hattı (`experiments/verifier_01/`).** `clef`'in kararlarını ve kesin etiketleri küçük bir çapraz kodlayıcıya aktaracak eğitim hattı. İki taban model karşılaştırılacak: mmBERT-base (307M) ve Bilge-embedding-1B (LoRA ile). Modele 14 Türkçe biçimbilim özelliği (olumsuzluk eki, kip, kişi eki, sayı farkı vb.) ayrıca veriliyor; katkıları ablasyonla ölçülecek. Hat küçük bir deneme verisiyle uçtan uca çalıştırıldı. Bilge lisansının türev model adlandırma ve "Built with Bilge" atıf koşulları hatta ve belgelerde karşılandı.

---

## 4. Tezin güncellenmiş konumlandırması

Literatür taraması ve pilot sonuçlarına göre tezin katkıları şöyle güncellendi:

| # | Katkı | Tür |
|---|---|---|
| K1 | **TR-CacheBench:** Türkçe önbellek eşdeğerliği ve zor negatif kıyası (olumsuzluk, kip, kişi eki, sayı değişimi, aynı kök farklı niyet) | Açık veri seti |
| K2 | **Türkçe önbellek doğrulayıcısı:** biçimbilim duyarlı, büyük modelden damıtılmış küçük çapraz kodlayıcı | Açık model |
| K3 | **TR-RouterBench** ve model × düşünme bütçesi yönlendiricisi, gerçek EVREN fiyatıyla | Açık veri seti + yöntem |
| K4 | Önbellek + yönlendirici + basamaklı çağrı için **hata oranı garantisi** ve doğruluk kaybının bileşenlerine ayrıştırılması | Yöntem |
| K5 | Türkçe biçimbilimsel önbellek zehirleme ve yönlendirici saldırılarına karşı dayanıklılık (yalnızca kendi kurduğumuz sistemde) | Ampirik çalışma |
| K6 | Türkçe mevzuat ajanında adım düzeyinde uygulama | Sistem + değerlendirme |

Konu metnindeki dört çıktı korunuyor: yönlendirici modül (K3), anlamsal önbellek bileşeni (K1, K2), Pareto analizi (K3, K4) ve yapılandırma öneri raporu (K4).

---

## 5. Karşılaşılan sorunlar ve riskler

| Sorun / risk | Durum ve önlem |
|---|---|
| Bazı özgünlük iddialarının 2025–2026 ön baskılarıyla örtüşmesi | Tez Türkçe, garanti ve birleşik hat boyutlarına odaklanacak şekilde yeniden konumlandırıldı. |
| Gömme modelinin Türkçe zor negatifleri ayıramaması | Doğrulama katmanı eklendi; ilk sonuçlar olumlu. |
| Doğrulama gecikmesi | Damıtılmış küçük doğrulayıcı ve paralel çalıştırma ile çözülecek; ikisinin de altyapısı kuruldu (Bölüm 3.7). |
| Küçük modele damıtmanın yetmemesi | `laya` sonucu (AUC 0,72) küçük bir modelin bu işi kendiliğinden öğrenmediğini gösteriyor. Önlem: Türkçe zor negatiflerle hedefli eğitim, biçimbilim özellikleri ve gri bölgede `clef`'e devreden kademeli hat. |
| Etiket gürültüsü | cache_02'de üç doğrulayıcının da etiketle çeliştiği 9 çift insan denetimine ayrıldı; TR-CacheBench'te kesin etiketli kaynak (TR-CBS-Komut) ağırlıkta tutuldu. |
| LLM ile üretilen varyantların gerçek trafiği temsil etmemesi | İnsan kontrollü TR-CacheBench hazırlanacak; etiketleyiciler arası uyum raporlanacak. |
| Bilge modellerinin EVREN'de olmaması | Bilge-embedding-1B yerelde çalıştırılıyor. |
| GPU erişimi (ince ayar için) | EVREN H200 üzerinde özel iş çalıştırma izni netleştirilecek; alternatif olarak üniversite GPU'su. |
| Kredi | Şu ana kadar ≈3,2 CR harcandı (en büyük kalem `glm-5.3` hakemi, 1,7 CR). `clef` öğretmen etiketleri ~1 CR tutacak; başlangıç kredisi bir sonraki dönem için yeterli. |

---

## 6. Sonraki dönem planı (2. rapor: 26 Şubat 2027)

Sonraki dönemin amacı, damıtılmış Türkçe doğrulayıcının ilk gerçek sonucunu almak ve prototipi uçtan uca ölçmek. Adımlar birbirine bağlı: önce veri tamamlanıyor, sonra model eğitiliyor, en son tüm hat ölçülüyor.

1. **TR-CacheBench'i tamamlamak.**
   - *Ne:* Veri setine TurkishMMLU kaynaklı soru çiftleri eklenecek. Her soru için LLM ile "aynı cevabı gerektiren" ve "farklı cevap gerektiren" varyantlar üretiliyor; 300 sorudan 161'i hazır.
   - *Neden:* Set şu an yalnızca komut (TR-CBS-Komut) ve mevzuat (TR-Mevzuat-SC) sorularından oluşuyor. Sınav tipi sorular çeşitliliği artırıyor ve pilot sonuçlarıyla karşılaştırmayı mümkün kılıyor.
   - *Kural:* Pilotta kullanılan sorular yalnızca testte kalıyor; eğitime girmedikleri programla denetleniyor.
2. **Öğretmen etiketlerini almak.**
   - *Ne:* Setteki yaklaşık 4700 çiftin her biri için `clef` modelinden "bu iki soru aynı cevabı gerektirir" olasılığı alınacak.
   - *Neden:* Küçük model iki kaynaktan öğrenecek: çiftin kesin etiketi ve büyük modelin ne kadar emin olduğu. Büyük modelin bilgisini küçük modele bu şekilde aktarmaya damıtma (distillation) deniyor.
   - *Maliyet:* Yaklaşık 1 CR.
3. **Pilot 3'ü düzeltilmiş metinlerle tekrarlamak ve etiketleri denetlemek.**
   - *Ne:* Kaynak metinlerdeki Türkçe karakterler farklı bir Unicode biçimiyle (NFD) saklanıyordu. Gömme deneyi (cache_01) düzeltilmiş metinle tekrarlandı; doğrulayıcı karşılaştırması (cache_02) da tekrarlanacak (~0,5 CR). Ayrıca üç doğrulayıcının da etiketle çeliştiği 9 çift elle incelenecek.
   - *Neden:* Sonuçların kodlama hatasından etkilenmediğini göstermek ve veri setindeki etiket hatası oranını raporlamak.
4. **Damıtılmış doğrulayıcıyı eğitmek (tezin ana katkısı, K2).**
   - *Ne:* Önbellekteki soru ile yeni soruyu birlikte okuyup "aynı cevap" olasılığı veren küçük bir model (çapraz kodlayıcı) eğitilecek.
   - *Karşılaştırma:* İki taban model denenecek: mmBERT-base (307M parametre) ve Bilge-embedding-1B (LoRA ile). Her biri Türkçe biçimbilim özellikleriyle (olumsuzluk eki, kip, kişi eki, sayı farkı vb.) ve bu özellikler olmadan eğitilecek; özelliklerin katkısı böylece ayrı ölçülecek.
   - *Başarı ölçütü:* `clef`'e (AUC 0,99) olabildiğince yakın ayırma gücü; çift başına 10–50 ms.
5. **Prototipi uçtan uca ölçmek.**
   - *Ne:* Vekil, TR-CacheBench test bölmesindeki sorgularla gerçekten çalıştırılacak. Her istek için gecikme, harcanan kredi ve yanlış isabet kaydedilecek.
   - *Çıktı:* Farklı eşik ayarlarında maliyet ile doğruluk arasındaki ödünleşimi gösteren eğri (Pareto analizi). Bu, konu metnindeki beklenen çıktılardan biri.
6. **İnsan kontrollü TR-CacheBench v1 (K1).**
   - *Ne:* Çiftlerden bir örneklem iki kişi tarafından bağımsız olarak etiketlenecek; etiketleyiciler arası uyum (Cohen kappa) raporlanacak.
   - *Neden:* LLM ile üretilen etiketlerin güvenilirliğini göstermek; veri setinin açık kaynak olarak yayımlanabilmesi için gerekli.
7. **Yönlendirici (K3).**
   - *Ne:* Türkçe sorular EVREN modellerine farklı düşünme ayarlarıyla birkaç kez sorulacak. Her soru için hangi modelin hangi maliyetle doğru cevap verdiği kaydedilecek (TR-RouterBench). Ardından bir yönlendirici, yeni bir soru için bunu önceden tahmin etmeyi öğrenecek.
   - *Neden:* Pilot 1'de ideal yönlendirici, en pahalı modelin maliyetinin %11'iyle daha yüksek doğruluğa ulaştı. Amaç, bu kazancın ne kadarının gerçekte alınabildiğini ölçmek.

| Dönem | Adımlar | Beklenen çıktı |
|---|---|---|
| Aralık sonu | 1, 2, 3 | Eğitime hazır TR-CacheBench; etiket hatası tahmini |
| Ocak | 4, 5, 6 | İlk doğrulayıcı sonucu (K2); ilk Pareto eğrisi; TR-CacheBench v1 taslağı (K1) |
| Şubat | 7 | İlk yönlendirici sonucu (K3) |

---

## Seçilmiş kaynaklar

- Chen vd., *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance*, TMLR 2024, arXiv 2305.05176.
- Ding vd., *Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing*, ICLR 2024.
- Ong vd., *RouteLLM: Learning to Route LLMs with Preference Data*, ICLR 2025, arXiv 2406.18665.
- Schroeder vd., *vCache: Verified Semantic Prompt Caching*, ICLR 2026, arXiv 2502.03771.
- Singh vd. (Apple), *Asynchronous Verified Semantic Caching for Tiered LLM Architectures*, arXiv 2602.13165.
- Xin ve Abouelseoud, *Synchronous Verified Semantic Caching: An Empirical Study*, arXiv 2611.40702.
- Gill vd., *Advancing Semantic Caching for LLMs with Domain-Specific Embeddings and Synthetic Data*, arXiv 2504.02268.
- Zhang vd., *From Similarity to Vulnerability: Key Collision Attack on LLM Semantic Caching*, ICML 2026, arXiv 2601.23088.
- Fernandez vd., *RADAR: Reasoning-Ability and Difficulty-Aware Routing for Reasoning LLMs*, ICLR 2026, arXiv 2509.25426.
- Yüksel vd., *TurkishMMLU: Measuring Massive Multitask Language Understanding in Turkish*, Findings of EMNLP 2024, arXiv 2407.12402.

Ayrıntılı literatür: repodaki `literatur/` klasörü (özellikle `2_literatur_boslugu.md` ve `6_fikri_genisletme.md`).
