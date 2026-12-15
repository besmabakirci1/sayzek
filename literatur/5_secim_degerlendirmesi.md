# Makale Seçimlerinin Değerlendirmesi

**İlk sürüm:** 15 Aralık 2026 · **Güncellemeler:** 16 Aralık 2026 (dört kez)
**Kapsam:** `literatur/makaleler_tumu/` altındaki 140 benzersiz PDF (çekirdek klasördeki 31 PDF bunların kopyası), `1_cekirdek_makaleler.md`, `2_literatur_boslugu.md` ve `3_tum_makaleler.md`.

**Nasıl yapıldı?**

- Her PDF'in ilk iki sayfası (başlık, yazarlar, özet) okundu. Dosya adının PDF içeriğiyle eşleşip eşleşmediği ve kopya dosyalar kontrol edildi.
- Her makale tezin beş bileşenine göre değerlendirildi: zorluk yönlendiricisi, güven eşikli basamak, Türkçe anlamsal önbellek, iki katmanlı önbellek ekonomisi, bütçe duyarlı mod.
- Boşluk analizindeki üç sayısal iddia, makalelerin **tam metninde** arama yapılarak kontrol edildi.
- Eksik olduğundan şüphelenilen çalışmaların varlığı web'de doğrulandı.

> **16 Aralık güncellemesinde neler değişti?**
>
> - **EVREN platformu incelendi (Bölüm 3).** Herkese açık model filosu sayfası, resmi Python SDK'sı (`evren-sdk` 0.14.0) ve ekibin API üzerinde yaptığı logprob testi bu belgeye işlendi.
> - **Logprob sorusu cevaplandı (Bölüm 4).** EVREN dört sohbet modelinde de logprob döndürüyor. Önceki sürümde "koşullu" bırakılan yöntemlerin durumu buna göre güncellendi; logprob'un doğru okunması için gereken dört yeni çalışma eklendi.
> - **BİLGE'nin durumu netleşti (Bölüm 5).** EVREN'de yok; üç modeli Hugging Face'te lisans onaylı erişimle dağıtılıyor. Bilge-embedding-1B anlamsal önbellek için güçlü bir aday.
> - **Eklenecek çalışmalar listesi 17'den 23'e çıktı (Bölüm 6).** İlk sürümde künyesi doğrulanamayan üç çalışma (Matryoshka, SGLang, Zemberek) doğrulandı. Kullanılan modellerin teknik raporları somut künyelerle eklendi.
> - **Yeni küçük düzeltmeler (Bölüm 9).** EVREN'deki reranker'ın gerçek kimliği ve Zemberek'in biçimbilimsel belirsizlik sorunu.
> - **İkinci güncelleme: ilk önbellek deneyinin sonuçları (Bölüm 5.3 ve 5.4).** Ekibin 1351 sorguluk deneyi, gömme benzerliğinin tek başına zor negatifleri ayıramadığını gösterdi. Bölüm 5.1'deki iki ifade bu deneye göre düzeltildi; BİLGE lisansının yükümlülükleri eklendi.
> - **Üçüncü güncelleme: 5.3'teki yorum veriyle sınandı.** Yüzey değişimi ile benzerlik arasındaki ilişki doğrulandı, ama "Türkçe çekim varyantları ham gömmeyle zaten yakalanıyor" yorumu yalnız `qwen3-embedding-8b` için geçerli çıktı. Bölüm 1, 5 ve 5.1–5.3'teki ilgili ifadeler düzeltildi.
> - **Dördüncü güncelleme: Bilge-embedding-1B deneye eklendi (Bölüm 5.1 ve 5.3).** Yanlış isabette `qwen3-embedding-8b`'nin ardından ikinci sırada; Mac'te sorunsuz çalıştı.

---

## 1. Karar

Seçimlerin omurgası doğru. A grubundaki temel taşlar (FrugalGPT, Hybrid LLM, RouteLLM, RouterBench, AutoMix, Dekoninck, GPTCache, kalibrasyon makaleleri) bu tezin olmazsa olmazları ve hiçbirinin çıkarılmasını önermiyorum. Ancak seçim "kesin doğru" değil. Beş ayrı sorun var:

1. **Bir özgünlük iddiası literatürle çelişiyor.** Boşluk analizi "yönlendirme ve önbellek birlikte: yok" diyor. Oysa NeurIPS 2023'te bu ikisini birlikte optimize eden bir çalışma yayımlanmış ve repodaki GraphRouter makalesi buna atıf yapıyor (Bölüm 2). Bu, jüri karşısında en kolay yakalanacak hata; düzeltilmesi şart.
2. **Pilotun en önemli bulgusunu destekleyen literatür yok.** Pilot, yönlendirmenin "model × düşünme modu" uzayında yapılması gerektiğini gösterdi. Düşünme modları arasında yönlendirme yapan çalışmalar listede yer almıyor (Bölüm 6).
3. **Ana katkılardan ikisinin çekirdeği zayıf.** C2 (iki katmanlı önbellek) ana katkı olarak ilan edilmiş, ama çekirdek listede tek bir ön ek önbelleği makalesi yok. C3 (Türkçe önbellek) için de seçilen gömme modelinin kendi makalesi ve Türkçe gömme kıyasları eksik (Bölüm 6 ve 7).
4. **Logprob tabanlı güvenin nasıl okunacağına dair literatür yok.** EVREN logprob veriyor, ama ham logprob'u güven sinyali olarak kullanmanın bilinen üç tuzağı var: aşırı güven, aynı cevabın farklı yazımlarının olasılığı bölmesi ve çoktan seçmelide şık harfi önyargısı. Bunları ele alan çalışmalar listede yok (Bölüm 4).
5. **Geniş listede tezle bağı zayıf 33 makale var.** Bunlar çoğunlukla model içi erken çıkış, spekülatif kod çözme ve kuramsal learning-to-defer çalışmaları. Atıf sayısına göre seçim yapılmasının yan etkisi gibi görünüyor (Bölüm 8 ve 10).

Ekibin ilk önbellek deneyi (Bölüm 5.3) C3'ün ağırlık merkezini de kaydırıyor: hiçbir gömme modeli zor negatifleri (yüzeyi az değişip anlamı değişen sorgular) yalnız eşikle ayıramadı. Bu yüzden C3'te **doğrulama katmanı** öne çıkmalı ve vCache, olumsuzluk körlüğü literatürü (Bölüm 6) çekirdeğin parçası olmalı. Biçimbilim sorusu ise kapanmadı, gömme modelinin seçimine bağlı hale geldi: Türkçe çekim varyantlarını olumsuzlamadan ayırma oranı modele göre büyük farklılık gösteriyor (Bölüm 5.3). Biçimbilimsel normalizasyonun gömme girdisi olarak işe yaramadığı ise bu deneyde görüldü.

**Sayısal özet** (ekteki tabloya göre):

| Karar | Sayı |
|---|---|
| Çekirdekte kalsın | 31 (mevcut çekirdeğin tamamı) |
| Repoda var, çekirdeğe alınsın | 7 |
| Geniş listede kalsın | 69 |
| Listeden çıkarılsın (gerekirse tek cümlelik atıf) | 33 |
| Repoda yok, eklenmeli | 23 çalışma + kullanılan modellerin teknik raporları + Bilge-embedding-1B model kartı |

---

## 2. Boşluk analizinde düzeltilmesi gereken iddialar

### 2.1 "Yönlendirme + önbellek birlikte: Yok" iddiası yanlış

`2_literatur_boslugu.md` tablosunda yönlendirme sütunu için *"Yönlendirme + önbellek birlikte: Yok."* yazıyor. GraphRouter makalesinin kaynakçasında şu çalışma geçiyor:

> Zhu, Sheng, Zheng, Barrett, Jordan, Jiao. *On Optimal Caching and Model Multiplexing for Large Model Inference.* arXiv 2306.02003. NeurIPS 2023'te *Towards Optimal Caching and Model Selection for Large Model Inference* başlığıyla yayımlandı.

Bu makale önbellek ve model seçimini (küçük/büyük model) **birlikte** optimize eden bir algoritma öneriyor ve kuramsal optimallik sonuçları veriyor. Dolayısıyla "birlikte ele alan çalışma yok" demek yanlış.

Ancak bu, tezin özgünlüğünü ortadan kaldırmıyor; sadece iddianın daha dikkatli kurulması gerekiyor. O çalışma tam eşleşmeli önbellek ve tablo (tabular) ayarında kuramsal bir analiz yapıyor. Anlamsal önbellek, yanlış isabet (false hit), güven eşikli basamak, gerçek sağlayıcı fiyatı ve Türkçe orada yok. Önerilen ifade:

> "Önbellek ile model seçimini birlikte optimize eden kuramsal çalışmalar var (Zhu vd., 2023). Ancak anlamsal önbelleğin yanlış isabetlerini, öğrenilmiş zorluk yönlendiricisini ve güven eşikli basamağı tek bir hatta birleştirip gerçek fiyat ve gecikmeyle ölçen bir çalışma bulunmuyor."

Aynı kaynakçalarda bir çalışma daha var: Ramírez vd.'nin *Cache & Distil: Optimising API Calls to Large Language Models* makalesi. Bu çalışma büyük modelin cevaplarıyla yerel bir öğrenci modeli eğitip "sinirsel önbellek" olarak kullanıyor. Önbellek ve model çağrısı optimizasyonunun kesiştiği yerde durduğu için bu da listeye eklenmeli.

### 2.2 "P95 hiçbir makalede yok" iddiası yumuşatılmalı

Tam metin aramasında anlamsal önbellek grubunda üç makale çıktı:

- **Category-Aware Semantic Caching**, P95 gecikmeyi önbellek politikasının bir parametresi olarak kullanıyor.
- **Krites** ve **Key Collision Attack**, kuyruk gecikmesini (tail latency) tartışıyor ama ölçüp raporlamıyor.

Yönlendirme ve basamak gruplarında hiçbir makalede P95 ya da kuyruk gecikmesi geçmiyor. Yani iddianın özü doğru, ama ifade şöyle olmalı: *"Okunan makalelerin hiçbiri P95 gecikmeyi ölçüp raporlamıyor."* Bölüm 6'daki yük farkındalıklı yönlendirme çalışmaları (ör. Aragog) kuyruk gecikmesini raporluyor olabilir; bu iddia onlar okunduktan sonra yeniden kontrol edilmeli.

### 2.3 "11 yöntem makalesinin hiçbirinde 'cache' kelimesi geçmiyor" iddiası kırılgan

Boşluk analizi okunan 11 yöntem makalesinin hangileri olduğunu listelemiyor, bu yüzden iddia o küme için birebir doğrulanamadı. Ancak repodaki yönlendirme klasörünün tam metninde arama yapınca GraphRouter, Ramirez ve RouterEval'in kaynakçalarında önbellek çalışmalarına atıf çıktı; MetaLLM ise metin içinde önbellekten söz ediyor. Jüriden biri bu makalelerden birini açarsa iddia çürür. Daha sağlam ifade şu olur: *"Hiçbiri önbelleği yönlendiricinin maliyet modeline katmıyor."* Bu hem doğrulanabilir hem de tezin argümanı için daha anlamlı bir iddia.

---

## 3. EVREN platformundan doğrulanan bilgiler

Bu bölüm 16 Aralık 2026'da üç kaynaktan derlendi:

- EVREN'in girişsiz açılan **LLM Çıkarımı** sayfası ([evren.ssyz.org.tr/llm-inference](https://evren.ssyz.org.tr/llm-inference)). Sayfadaki kullanım göstergeleri beş dakikada bir güncelleniyor; aşağıdaki sayılar o anki değerler.
- Resmi Python SDK'sı **`evren-sdk` 0.14.0** (PyPI; kaynak kodu [github.com/speker/evren-sdk](https://github.com/speker/evren-sdk), Apache-2.0).
- Ekibin 16 Aralık'ta API üzerinde yaptığı logprob testi.

`/llm/models` sayfası ve API dokümantasyonu e-Devlet girişi gerektirdiği için incelenemedi.

### 3.1 Model filosu

Sayfa 15 çevrimiçi model gösteriyor; filo bölümünde `auto` yönlendiricinin yanında 14 model kartı var. Tezle ilgili olanlar:

| Model | API kimliği | Parametre | Bağlam / maks. çıktı | Tezdeki rolü |
|---|---|---|---|---|
| `gemma-4-31b` | `google/gemma-4-31b` | 31,3B yoğun (dense) | 256K / 16K | Ucuz katman |
| `qwen3.8-flash-next` | `qwen/qwen3.8-flash-next` | 180B, ~6B aktif, MoE | 256K / 16K | Ucuz katman, en yüksek eşzamanlılık |
| `deepseek-v4.1-flash` | `deepseek/deepseek-v4.1-flash` | 763B (552B omurga + 196B Engram), ~16B aktif | 1M / 64K | Orta katman; 1–100 arası ayarlanabilir düşünme bütçesi |
| `glm-5.3` | `zai/glm-5.3-fp8` | 753B, ~40B aktif, MoE | 512K / 16K | Amiral (büyük) model |
| `qwen3-embedding-8b` | `qwen/qwen3-embedding-8b` | 7,6B | 40K | Önbellek gömmesi; kartta TR-TEB 64,58 ve Matryoshka 32–4096 |
| `qwen3-reranker-8b` | `qwen/qwen3-vl-reranker-8b` | 8,8B | 4K | Önbellek isabeti doğrulayıcı adayı (Bölüm 9'daki nota bakın) |
| `laya` | `evren/laya-tr-v5` | 0,32B, mmBERT-base + EVREN Türkçe ince ayarı | 1K (`max_len` ile 8K) | Zorluk sınıflayıcısı tabanı |
| `clef` | `Cloudflare/clef` | 27B, Qwen3.8-27B omurga + karar başlığı | 16K | Güçlü karar modeli |

`laya` ve `clef` metin üretmiyor. Tanımlanan seçim (`choice`), puan (`score`) ve evet/hayır (`noul`) sorularını **olasılıklarıyla birlikte** tek geçişte yanıtlıyor ve yalnızca `POST /v1/systemone` ucundan çağrılıyor. Bu, logprob'a alternatif ikinci bir güven kaynağı sağlıyor (Bölüm 4.4).

### 3.2 Fiyatlandırma ve kota

- Fiyatlar CR/1M token. **Girdi, önbellekten girdi, çıktı ve düşünme token'ı ayrı kalem** olarak fiyatlanıyor. Dört sohbet modelinde düşünme token'ının fiyatı çıktı fiyatına eşit.
- Hafta içi 09:00–18:00 (TSİ) arasında tüm fiyatlar ×2.
- Günlük kota hesap başına 25M token; LLM, OCR, gömme, rerank ve karar modelleri dahil tüm modellerin toplamı. **Ön ek önbelleğinden karşılanan istem token'ı kotaya yalnız %3 ağırlıkla yazılıyor.**
- Dakikalık hacim 500K token; aynı API anahtarıyla en fazla 32 eşzamanlı istek.
- Kalan kota her yanıtta `x-ratelimit-*` başlıklarında, kalan kredi `x-evren-credits-remaining` başlığında, `auto` kipinin seçtiği model `x-evren-routed-model` başlığında dönüyor.

### 3.3 C2 (iki katmanlı önbellek) için güçlü bir gerekçe

Sayfadaki canlı telemetriye göre son 7 günde platformda işlenen yaklaşık 455,7 milyar girdi token'ının **423,8 milyarı (%93) ön ek önbelleğinden** karşılanmış; çıktı yalnız 7,4 milyar token. Yani platformun gerçek iş yükünde girdi maliyetinin büyük kısmı önbellek fiyatından ödeniyor. Bu, TurnCost'un kodlama ajanlarında bulduğu tabloyla (girdi token'larının ~%98,6'sı önbellekten) aynı yönde ve C2'nin "önbellek fiyatını hesaba katmayan maliyet modeli gerçeği yansıtmaz" argümanını ulusal bir platformun kendi verisiyle destekliyor. Tezde bu sayının ekran görüntüsü ve tarihiyle birlikte kullanılması önerilir.

Son 30 günün model kullanım dağılımı da ilgi çekici: `deepseek-v4.1-flash` 1,7 trilyon token ile açık ara birinci, `glm-5.3` 109,5 milyar, `qwen3.8-flash-next` 100,6 milyar, `auto` 56,7 milyar, `gemma-4-31b` 31,6 milyar token.

### 3.4 `auto` yönlendirme

Sayfa `auto` kipini "isteğin yetenek, bağlam ve anlık filo yükünü değerlendirerek" model seçen bir yönlendirici olarak tanımlıyor. Pilotta 200 isteğin tamamının `workload:balanced` gerekçesiyle tek modele gitmesiyle tutarlı: yönlendirme sorgu zorluğuna değil yüke dayalı. Tez için doğal bir karşılaştırma noktası olmaya devam ediyor.

### 3.5 SDK'dan çıkan teknik ayrıntılar

- `/v1/models` her model için hangi istek parametrelerinin kabul edildiğini bir `capabilities` nesnesinde bildiriyor: `tools`, `thinking`, `reasoning_effort` (izin verilen değerler ve takma adlarıyla), `vision`, `max_images_per_request`, `response_format`, `seed`, `top_k`, `stop`. **Bu listede `logprobs` yok, ama ekibin testinde dört modelde de çalıştı.** Yani logprob belgelenmemiş bir özellik; geçit sürümü değiştiğinde davranışı değişebilir. Her deney koşusunun başında kısa bir doğrulama isteği atılması önerilir.
- Kullanım şartlarının güncel sürümü (v1) onaylanmamış bir hesabın anahtarıyla yapılan isteklere `403` dönüyor. Ekipteki her hesabın şartları kendisinin onaylaması gerekiyor.

---

## 4. Güven sinyali: logprob var, ama doğru okunmalı

### 4.1 Test sonucu

Ekip 16 Aralık'ta dört sohbet modelini (`gemma-4-31b`, `qwen3.8-flash-next`, `deepseek-v4.1-flash`, `glm-5.3`) `logprobs: true` ve `top_logprobs: 5` ile test etti. Dördü de logprob döndürdü. Gözlemler:

1. **Düşünme açıkken (varsayılan) ilk logprob'lar cevaba değil düşünme metnine ait.** Örneğin `gemma-4-31b` için ilk token `'<|channel>'`, `deepseek-v4.1-flash` için `'We'`, `glm-5.3` için `'The'`.
2. **`thinking: false` ile cevabın kendisi geliyor.** "Türkiye'nin başkenti neresidir?" sorusunda dört modelin ilk token'ı `'An'` ve logprob'u 0'a çok yakın (olasılık ≈ 1).
3. **Alternatifler aynı cevabın başka yazımları ya da biçimlendirme token'ları.** `gemma-4-31b`'de `' Ankara'` (−16,9) ve `'ANK'` (−20,4), `glm-5.3`'te ise `'**'` (−4,6) ve `'#'` (−6,9) gibi Markdown token'ları.

Bu sonuçla, ilk sürümde logprob gerektirdiği için "koşullu" bırakılan yöntemler API üzerinden uygulanabilir hale geldi. Ancak gözlemlerin her biri literatürde bilinen bir tuzağa karşılık geliyor:

### 4.2 Üç tuzak ve ilgili literatür

**Aşırı güven.** Tian vd. (2023, repoda var) insan geri bildirimiyle ince ayarlanmış (RLHF) modellerde koşullu olasılıkların kötü kalibre olabildiğini ve modelin kendi beyan ettiği (sözlü) güvenin TriviaQA, SciQ ve TruthfulQA'da beklenen kalibrasyon hatasını genellikle görece %50 civarında azalttığını raporluyor. Testteki 0,000 logprob'lar bu riskin işareti. **Sonuç:** Logprob tabanlı güven, sözlü güvenle aynı veri üzerinde kıyaslanmalı ve gerekiyorsa sıcaklık ölçekleme (Guo vd., A8) ile kalibre edilmeli. Bu yüzden Tian vd. çekirdeğe alınacaklar listesinde kalıyor, ama gerekçesi değişti (Bölüm 7).

**Aynı cevabın farklı yazımları olasılığı bölüyor.** Holtzman vd. (EMNLP 2021) buna *yüzey biçimi rekabeti* (surface form competition) diyor: model, aynı kavramı ifade eden farklı dizgilere ("computer" ve "PC" gibi, ya da yalnız büyük harf farkıyla) olasılığı paylaştırdığı için doğru cevabın tekil olasılığı olduğundan düşük görünüyor. Testteki `'An'` / `' Ankara'` / `'ANK'` tam olarak bu durum. **Sonuç:** Açık uçlu cevaplarda ilk token'ın ya da en olası iki token arasındaki farkın (Ramirez vd.'nin margin'i) ham hali yanıltıcı. Aynı cevaba karşılık gelen varyantların olasılıkları toplanmalı ya da cevabın tüm token'ları üzerinden bir özet (ortalama veya en düşük logprob) kullanılmalı.

**Çoktan seçmelide şık harfi önyargısı.** Zheng vd. (ICLR 2024) LLM'lerin belirli şık kimliklerini (ör. "A") içerikten bağımsız olarak daha olası bulduğunu (*token bias*) gösteriyor ve PriDe adında, az sayıda örnekte şıkların yerini değiştirerek bu önceliği tahmin edip çıkaran, etiket gerektirmeyen bir düzeltme öneriyor. Pilot_01'in "yalnızca şık harfini yazdır" kurgusu güven ölçümüne uygun, ama şık harfi logprob'u bu önyargıyı taşıyor. **Sonuç:** Şık bazında güven hesaplanırken (`A`, `' A'`, `**A` gibi varyantlar toplandıktan sonra) PriDe benzeri bir öncelik düzeltmesi uygulanmalı. Aksi halde zorluk etiketi kısmen "hangi harfin doğru cevap olduğuna" bağlı olur.

### 4.3 Düşünme modu: kapatmak yerine cevap token'larını ayırın

"Her istekte `thinking: false`" kuralı pratik ama pilotun ana bulgusuyla çelişiyor: yönlendirme model × düşünme modu uzayında yapılacaksa düşünme açık kollar da ölçülmeli. Önerilen yol, düşünme açıkken logprob dizisinde düşünme bölümünün bittiği yeri bulup **yalnızca cevap token'larının** logprob'unu kullanmak. Gemma 4'ün model kartı, düşünme açıkken çıktının `<|channel>thought` ile başlayan ve `<channel|>` ile kapanan bir düşünme bloğundan sonra nihai cevabı verdiğini belgeliyor ([model kartı](https://ai.google.dev/gemma/docs/core/model_card_4)); testteki ilk token `'<|channel>'` bununla tutarlı. Diğer modeller için aynı ayırıcı token'lar test çıktılarından belirlenmeli.

Düşünmenin güvenin kalitesini nasıl etkilediği de literatürde açık bir soru ve tezde ölçülmeye değer:

- *Reasoning Models Better Express Their Confidence* (arXiv 2505.14489) akıl yürüten modellerin 36 ayarın 33'ünde düşünmeyen karşılıklarından daha iyi kalibre olduğunu raporluyor.
- Zeng vd., *Thinking Out Loud* (arXiv 2504.06564) akıl yürütme ağırlıklı kıyaslarda kalibrasyonun iyileştiğini, ama bilgi (factuality) kıyaslarında modellerin daha az "bilmiyorum" dediğini buluyor.
- Mei vd., *Reasoning about Uncertainty* (arXiv 2506.18183) akıl yürüten modellerin tipik olarak aşırı güvenli olduğunu raporluyor.

Bu üç çalışma ağırlıkla sözlü güvene bakıyor. "Düşünme açık/kapalı iken cevap token'larının logprob'u ne kadar kalibre?" sorusunu Türkçe veride ve gerçek bir API'de ölçmek, tezin güven tarafına küçük ama özgün bir katkı olur.

### 4.4 Güven sinyalleri: güncel durum

| Sinyal | API ile uygulanabilir mi? | Dayanak | Not |
|---|---|---|---|
| Token düzeyi belirsizlik (uzunluk normalize, kantil) | **Evet** | Gupta vd. (B6) | Cevap token'larıyla sınırlanmalı |
| Margin (ilk iki seçenek farkı) | **Evet** | Ramirez vd. | Yüzey biçimi varyantları toplandıktan sonra |
| Şık bazında olasılık | **Evet** | Zheng vd. (PriDe) | Şık harfi önyargısı düzeltilmeli |
| Sözlü güven | Evet | Tian vd. | Logprob'a karşı kalibrasyon kıyası için |
| Çoklu örnekleme tutarlılığı / anlamsal uzlaşı | Evet (k kat maliyet) | Wang vd., Soiffer vd., Yue vd. | Açık uçlu cevaplarda ana aday |
| Kendi kendini doğrulama | Evet | AutoMix (A5) | Ek bir model çağrısı |
| Ayrı karar modeliyle doğrulama | **Evet, EVREN'e özgü biçimde** | AutoMix (A5), LLM-as-a-judge (Zheng vd. 2023) | `clef`/`laya`'ya "Bu cevap doğru mu?" sorusu; olasılıklı `noul` yanıtı |
| Gizli katman durumları | Hayır, yalnız kendi barındırmada | Kossen vd. | H200 gerekir |
| Güven ince ayarı | Hayır, yalnız kendi barındırmada | Gatekeeper (B8) | Küçük modelin ağırlıkları gerekir |

Cevabı ayrı bir modelle doğrulama fikri yeni değil (AutoMix'in kendi kendini doğrulaması, LLM-as-a-judge). Platforma özgü olan, doğrulamanın metin üretmeyen ve doğrudan olasılık döndüren tipli bir karar modeliyle, ucuz bir fiyattan yapılabilmesi. Bu olasılığın küçük modelin kendi logprob'una göre daha iyi kalibre olup olmadığı tezde ayrı bir alt deney olarak ölçülebilir.

---

## 5. BİLGE'nin durumu

- **EVREN filosunda yok.** 16 Aralık itibarıyla model filosu sayfasında BİLGE ailesinden hiçbir model listelenmiyor.
- **Hugging Face'te üç model var.** `BILGEM-AI` organizasyonu altında `Bilge-embedding-1B`, `Bilge-gemma3-27b-translate` ve `Bilge-9B-base` listeleniyor. Bilge-1B ve Bilge-gemma3-27B-it henüz yayımlanmadı.
- **Erişim lisans onayına bağlı.** Bilge-embedding-1B'nin model kartı, dosyalara erişmeden önce *TÜBİTAK Bilge Community License Agreement* ve *Trademark and Naming Policy* metinlerinin kabul edilmesini istiyor. Lisans `bilge-community-1.0`; kart bunu Apache 2.0 artı ek şartlar olarak tanımlıyor. Onayı hesap sahibinin kendisinin vermesi gerekiyor. Lisans akademik kullanımı ve modeli başka bir platformda (ör. EVREN H200) çalıştırmayı kısıtlamıyor; yükümlülükler Bölüm 5.4'te. Onaydan sonra indirme bir Hugging Face erişim anahtarıyla (`HF_TOKEN`) yapılabilir.
- **Teknik rapor yok.** Bu tarihte BİLGE ailesi için hakemli bir makale ya da teknik rapor bulunamadı. Atıf için model kartı ve [bilge.gov.tr](https://bilge.gov.tr) kullanılmalı.

### 5.1 Bilge-embedding-1B: anlamsal önbellek için güçlü aday

Model kartına göre:

| Özellik | Değer |
|---|---|
| Parametre | ~1,3B (BİLGE-1B dekoderinden çift yönlü kodlayıcıya uyarlanmış, karşıtlıklı öğrenmeyle eğitilmiş) |
| Vektör boyutu | 2048, **Matryoshka desteklenmiyor** (tam boyutta kullanılmalı) |
| Girdi uzunluğu | 8192 token'a kadar (eğitim 2048 token ile yapılmış) |
| İstem biçimi | Erişimde (asimetrik) sorgular `Yönerge: ...\nSorgu: ` önekiyle, belgeler öneksiz. Önbellekte ise karşılaştırma sorgu-sorgu (simetrik) olduğu için **iki tarafta da `sts` istemi** kullanılmalı |
| TR-TEB (LREC 2026) | Görev türü ortalaması **68,22** (veri seti ortalaması 70,44); STS 80,15, Pair Classification 73,55, Retrieval 60,86 |

EVREN'deki `qwen3-embedding-8b`'nin kartında TR-TEB puanı 64,58 olarak verilmiş. Bu iki sayı doğrudan karşılaştırılırsa 6 kat daha küçük olan Bilge-embedding-1B önde görünüyor. Ancak iki sayı da yayıncıların kendi beyanı ve hangi TR-TEB sürümü ve ortalamasıyla hesaplandıkları belli değil. Bu yüzden karar D2 veri setinde verilmeli.

Önbellek kararı yapısal olarak bir **çift sınıflandırma** (pair classification) problemi: "bu iki sorgu aynı cevabı hak ediyor mu?" Kartta bu görev için ayrı bir puan (73,55) olması, karşılaştırmada hangi alt skora bakılacağını da gösteriyor.

**Öneri:** D2 deneyine Bilge-embedding-1B'yi ek gömme modeli olarak katın. Model BF16'da yaklaşık 2,5 GB. İlk önbellek deneyinde Mac'te (MPS) sorunsuz çalıştı, sorgu başına 38–59 ms sürdü; GPU kredisi gerekmiyor. Model kendi kodunu (`modeling_llama_bidirect.py`) `trust_remote_code` ile yüklüyor; kod incelendi, standart Llama koduna göre tek fark nedensel maskenin kaldırılması. Dikkat edilecek iki nokta:

1. Yerelde çalışan gömme modelleri ile EVREN API'si aynı koşulda ölçülmüyor. İlk deneyde yerel BGE-M3 ve e5 sorgu başına 13–18 ms, EVREN'deki `qwen3-embedding-8b` ağ dahil 93–114 ms sürdü. Önbellek araması her isteğin önüne eklendiği için bu fark yerel gömme lehine bir argüman, ama tezde model hızı olarak değil, **ağ dahil uçtan uca gecikme** olarak raporlanmalı.
2. Matryoshka desteklenmediği için EVREN raporundaki "gömme boyutu ayar düğmesi" yalnız `qwen3-embedding-8b` kolunda denenebilir.

### 5.2 Bilge-9B-base ana hatta küçük model olarak önerilmiyor

Talimat takibi için eğitilmemiş bir temel (base) model. Kullanmak için few-shot istem ya da LoRA ile talimat ince ayarı gerekiyor; GSM8K-TR matematik testinde Qwen3-8B-Base'in gerisinde kaldığı da raporlanıyor. Asıl sorun ise EVREN fiyat ve yük yapısının dışında kalması: tezin "gerçek fiyat ve canlı yük altında optimizasyon" iddiası EVREN API'sine dayandığı için ana deneylere katılması argümanı zayıflatır. İsteğe bağlı bir ek deney olarak düşünülebilir.

### 5.3 İlk önbellek deneyi (cache_01, 16 Aralık)

Bu bölüm ekibin Claude Code oturumunda yapılan deneyin raporundan (`experiments/cache_01/sonuclar.md`, repo dışında) özetlendi. Sayılar ekibin raporladığı değerler; burada yeniden hesaplanmadı. Düzenleme mesafesi ve soru bazında karşılaştırma analizi aynı rapora eklendi.

**Kurulum:**
- Önbellek: Pilot_01'deki TurkishMMLU sorularından 193'ü.
- Sorgular: Her soru için LLM ile üretilmiş varyantlar; toplam 1351 sorgu (772 olumlu, 579 olumsuz). Olumlu türler: yeniden ifade, biçimbilimsel varyant, aksansız (ASCII) yazım. Olumsuz türler: olumsuzlama ve cevabı değiştiren küçük değişiklik ("yakın-farklı").
- Gömme modelleri: `qwen3-embedding-8b` (EVREN API), Bilge-embedding-1B (`sts` istemi), BGE-M3 ve e5-large (yerel, Mac/MPS).
- Normalizasyon kolları: ham metin, küçük harf, ASCII, Snowball kök bulma, ilk 5 harf. Toplam 4 model × 5 kol.
- Toplam EVREN harcaması 1 CR'ın altında.

**Sonuçlar:**

| Ölçüt | Sonuç |
|---|---|
| Doğru kaynağı en yakın komşu olarak bulma (top-1) | Tüm kollarda %91–99; en iyisi ham metinde e5 (%98,6) ve BGE-M3 (%98,3) |
| İsabet oranı en az %50 tutulurken en düşük yanlış isabet payı | `qwen3-embedding-8b`, ham metin: %29,5 (eşik 0,98; bu eşikte isabet oranı %51,8, olumsuz varyantların yanlış kabul oranı %28,8). İkinci sırada Bilge-embedding-1B, ham metin: %37,9 (eşik 0,87; isabet oranı %52,6). Diğer 18 kol %39–46 |
| %5 yanlış isabet sınırı | Hiçbir gerçek kolda sağlanamadı. ASCII kollarında sağlanmış görünmesi bir yapaylık: ASCII varyantı normalize edilince kaynak sorunun birebir aynısı oluyor |
| Normalizasyonun etkisi | Küçük harf, kök bulma ve ilk 5 harf, ham metne göre top-1'i 2–7 puan düşürdü; zor negatifleri ayırmaya da yardım etmedi |
| Sorgu başına gecikme | Yerel BGE-M3/e5 13–18 ms, yerel Bilge-embedding-1B 38–59 ms; EVREN `qwen3-embedding-8b` 93–114 ms (ağ dahil) |

Ekibin ilk analizinde, ham metinde kaynak soruya ortanca benzerlik `qwen3-embedding-8b` için şöyle çıktı: yeniden ifade 0,964; biçimbilimsel varyant 0,990; ASCII 0,993; yakın-farklı 0,967; olumsuzlama 0,969. BGE-M3 ve e5'te de olumsuz varyantlar yeniden ifadelerden daha benzer çıktı.

**Yorum ve dikkat edilmesi gerekenler:**

1. **Benzerliği büyük ölçüde yüzey değişimi belirliyor.** Kaynak soruya göre karakter düzeyinde değişim oranının ortancası varyant türüne göre şöyle: olumsuzlama %9, yakın-farklı %12, biçimbilimsel %25, yeniden ifade %55 (ASCII %3). Benzerlik ile bu değişim oranı arasındaki korelasyon üç modelde tüm sorgularda −0,50 ile −0,68 arasında; olumlu ve olumsuz varyantların kendi içinde ise genellikle daha da güçlü (−0,59 ile −0,79). Bilge-embedding-1B dahil dört modelde de aynı tablo var. Yani olumsuz varyantlar anlamları değiştiği halde yüzeyde en az değiştikleri için en benzer çıkıyor. Bu, olumsuzluk körlüğü literatürünün (Bölüm 6, satır 12) öngördüğü tablo ve C3'ün ağırlık merkezini **doğrulama katmanına** kaydırıyor.

   **Ancak Türkçe çekim varyantlarının ham gömmeyle yakalanıp yakalanmadığı modele bağlı.** Ortancalara bakıldığında `qwen3-embedding-8b`'de biçimbilimsel varyantlar (0,990) olumsuzların (0,967–0,969) üstünde kalıyor. Soru bazında bakıldığında ise tablo modelden modele değişiyor:

   | Model | Olumsuzlama, biçimbilimsel varyanttan daha benzer | En benzer olumsuz varyant, biçimbilimsel varyanttan daha benzer |
   |---|---|---|
   | `qwen3-embedding-8b` | Soruların %10'unda | %35 |
   | BGE-M3 | %43 | %63 |
   | e5-large | %47 | %65 |
   | Bilge-embedding-1B | %33 | %54 |

   BGE-M3 ve e5'te bu ayrım neredeyse yazı-tura. Dolayısıyla biçimbilim sorusu kapanmış değil; gömme modelinin seçimine bağlı. Bilge-embedding-1B bu iki grubun arasında kaldı (%33): Türkçeye özel olması çekim varyantlarını ayırmada BGE-M3 ve e5'ten daha iyi, 6 kat büyük ve çok dilli `qwen3-embedding-8b`'den ise daha kötü sonuç verdi. Bu sonuç TR-TEB'deki sıralamayla (Bilge 68,22 > Qwen 64,58) çelişiyor; önbellek kararı bir çift sınıflandırma problemi olduğundan genel TR-TEB ortalaması model seçimi için yeterli bir gösterge değil. Bir uyarı: LLM'nin ürettiği "biçimbilimsel" varyantlar karakterlerin ortanca %25'ini değiştirmiş, yani saf çekim değişikliği değil, kısmen yeniden ifade de içeriyorlar. D2'de kuralla üretilmiş, yalnız eki değişen varyantlar ayrıca denenmeli.
2. **Normalizasyonun gömme girdisi olarak zarar vermesi şaşırtıcı değil.** Sinir ağı tabanlı gömme modelleri doğal metinle eğitildi; köke indirgenmiş ya da kesilmiş metin onlar için dağılım dışı. Normalizasyonun doğru yeri büyük olasılıkla gömmeden önce çalışan ucuz bir **tam eşleşme katmanının anahtarı** (normalize edilmiş metin birebir aynıysa model çağırmadan cevap ver) ya da doğrulayıcıya verilen ek bir özellik. Bu iki kullanım ayrı kollar olarak denenmeli.
3. **Yanlış isabet payı sorgu setindeki olumlu/olumsuz oranına bağlı.** Bu deneyde oran 772/579; gerçek trafikte olumsuz sorguların payı çok farklı olabilir. Yanlış isabet payının yanında, olumsuz sorgular üzerinde **yanlış kabul oranı** ve olumlu sorgular üzerinde **isabet oranı** ayrı ayrı raporlanmalı. Deney raporu bu ikisini zaten veriyor; en iyi kolda (`qwen3-embedding-8b`, ham metin, eşik 0,98) isabet oranı %51,8, yanlış kabul oranı %28,8. Gerçekçi oranlar D3'teki Zipf dağılımlı iş yüküyle elde edilecek.
4. **Veri sınırlılıkları.** TurkishMMLU soruları uzun olduğu için tek kelimelik bir değişiklik metinde seyreliyor; sonuç kısa sorgularla (D2, TR-CBS-Komut) tekrarlanmalı. Varyantlar LLM ile üretildiği için rastgele bir örneklem elle kontrol edilmeli: olumsuzlama gerçekten cevabı değiştiriyor mu, yeniden ifade gerçekten anlamı koruyor mu? (Düzenleme mesafesi analizi yapıldı, sonuçlar 1. maddede.)
5. **Sıradaki deney doğrulama katmanı.** En yakın adayın bir doğrulayıcıya "aynı soru mu?" diye sorulması: `qwen3-reranker-8b` (gerçek kimliği `qwen3-vl-reranker-8b`; bağlam penceresi 4K token, uzun soru çiftlerinin sığdığı kontrol edilmeli), `clef` (olasılıklı evet/hayır) ve vCache tarzı girdi başına öğrenilen eşik. Ölçülecekler: yanlış isabetteki düşüş, isabet oranındaki kayıp, doğrulamanın eklediği gecikme ve maliyet. Bu deney C3'ün asıl katkısı olabilir.

### 5.4 BİLGE lisansının yükümlülükleri ve ikinci bir rol

Ekibin lisans metnini okumasına göre (tezde lisans metninin kendisine atıf yapılmalı):

- Lisans süresiz ve dünya çapında kullanım, çoğaltma ve türetme hakkı veriyor; belirli bir platformda çalıştırma kısıtı yok. Yani Bölüm 5'teki "EVREN H200'de çalıştırma lisansa uygun mu?" sorusu olumlu cevaplanmış görünüyor.
- Modelin kullanıldığı yerde "Built with Bilge" ibaresi ve lisans bağlantısı bulunmalı.
- Türetilmiş bir modele (ör. ince ayarlı bir sınıflayıcı) verilecek isimde kendi adımız önde olmalı; "Embedding", "Base" gibi son ekler Bilge'ye ayrılmış.
- TÜBİTAK'ın projeyi desteklediği ya da onayladığı ima edilmemeli.
- Erişim: Hugging Face'te şartlar onaylanınca indirme hemen açılıyor; bilge.gov.tr formuna gerek yok. Hugging Face'te modeller için bir çıkarım sağlayıcısı (API) tanımlı değil.

**İkinci rol: zorluk sınıflayıcısı tabanı.** Bilge-embedding-1B'nin kartında TR-TEB sınıflandırma puanı 81,05. Aynı vektör hem önbellekte hem zorluk sınıflayıcısında kullanılabilir; bu, sorgu başına tek bir gömme hesaplanması demek. Bölüm 3.1'de sınıflayıcı tabanı olarak yalnızca `laya` var; Bilge gömmesi üzerine basit bir doğrusal sınıflayıcı (lojistik regresyon) alternatif bir kol olarak `laya` ile karşılaştırılabilir. Bir uyarı: TR-TEB'deki sınıflandırma görevleri konu ve duygu gibi etiketler içeriyor; soru zorluğu farklı bir sinyal olduğu için bu puan zorluk tahmininde başarıyı garanti etmiyor.

---

## 6. Repoda olmayan, eklenmesi gereken çalışmalar

"Doğrulandı" sütunu, çalışmanın bu değerlendirme sırasında web'de bulunup bulunmadığını gösteriyor. 16–23. satırlar ve model raporları 16 Aralık güncellemesinde eklendi.

| # | Çalışma | Nereye | Neden gerekli | Doğrulandı |
|---|---|---|---|---|
| 1 | Zhu vd., *Towards Optimal Caching and Model Selection for Large Model Inference*, NeurIPS 2023 ([arXiv 2306.02003](https://arxiv.org/abs/2306.02003)) | Çekirdek | Bölüm 2.1'deki iddiayı düzeltmek için zorunlu. | ✔ |
| 2 | Schroeder vd., *vCache: Verified Semantic Prompt Caching*, ICLR 2026 ([arXiv 2502.03771](https://arxiv.org/abs/2502.03771)) | Çekirdek | Sabit benzerlik eşiği yerine her önbellek girdisi için çevrimiçi öğrenilen eşik kullanıyor ve kullanıcının belirlediği hata oranı sınırını garanti ediyor. Tezin "doğrulamalı önbellek" ve "false hit" ekseninin doğrudan rakibi. Repo bu çalışmanın benchmark veri setini `acik_veri_setleri.md`'de listeliyor, ama makalenin kendisi literatürde yok. | ✔ |
| 3 | *Route to Reason: Adaptive Routing for LLM and Reasoning Strategy Selection* ([arXiv 2505.19435](https://arxiv.org/abs/2505.19435)) | Çekirdek | Aynı modelin düşünen ve düşünmeyen modları arasında yönlendirme yapıyor. Pilotun "model × düşünme modu" bulgusunun literatürdeki karşılığı. | ✔ |
| 4 | *SynapseRoute: An Auto-Route Switching Framework on Dual-State LLM* ([arXiv 2507.02822](https://arxiv.org/abs/2507.02822)) | Geniş | Düşünme/düşünmeme modu arasında yönlendirme; tıbbi sorularda soruların önemli bir kısmının düşünmeden doğru cevaplanabildiğini gösteriyor. | ✔ |
| 5 | *When to Reason: Semantic Router for vLLM*, NeurIPS 2025 ML for Systems çalıştayı ([arXiv 2510.08731](https://arxiv.org/abs/2510.08731)) | Geniş | Düşünmenin yalnızca gerektiğinde açıldığı semantik yönlendirici. Repodaki vLLM Semantic Router atfıyla aynı ekosistem. | ✔ |
| 6 | Dai vd., *Aragog: Just-in-Time Model Routing for Scalable Serving of Agentic Workflows* ([arXiv 2511.20975](https://arxiv.org/abs/2511.20975)) | Çekirdek (C grubu) | Ajan iş akışında aşama başına model seçiyor ve güncel sistem gözlemlerini (yük) kullanıyor. Katkı 4 (canlı yük altında seçim) ile doğrudan örtüşüyor. | ✔ |
| 7 | *TwinRouterBench: Fast Static and Live Dynamic Evaluation for Realistic Agentic LLM Routing* ([arXiv 2605.18859](https://arxiv.org/abs/2605.18859)) | Çekirdek (C grubu) | Adım düzeyinde yönlendirme kıyası; bir adımdaki kararın sonraki adımları bozup bozmadığını test ediyor. Ajan adımı değerlendirmesi için hazır bir karşılaştırma noktası. | ✔ |
| 8 | *PrefillShare: A Shared Prefill Module for KV Reuse in Multi-LLM Disaggregated Serving* ([arXiv 2602.12029](https://arxiv.org/abs/2602.12029)) | Geniş | Çok modelli sistemlerde aynı istemin her modelde ayrı ayrı ön doldurulmasının maliyeti; C1/C2'nin servis tarafındaki karşılığı. | ✔ |
| 9 | Baysan ve Güngör, *TR-MTEB*, Findings of EMNLP 2025 ([ACL Anthology](https://aclanthology.org/2025.findings-emnlp.471/)) | Çekirdek (B17) | Türkçe cümle gömmeleri için ilk büyük kıyas. Gömme modeli seçiminin gerekçesi buraya dayanmalı. Repo bu kıyasın bir veri setini kullanıyor, ama makale literatürde yok. | ✔ |
| 10 | Arslan vd., *TR-TEB: Turkish Text Embedding Benchmark*, LREC 2026 ([ACL Anthology](https://aclanthology.org/2026.lrec-1.862/)) | Çekirdek (B17) | Hem `qwen3-embedding-8b`'nin EVREN kartındaki hem de Bilge-embedding-1B'nin kartındaki Türkçe gömme puanları bu kıyasa dayanıyor (Bölüm 5.1). | ✔ |
| 11 | Marone vd., *mmBERT: A Modern Multilingual Encoder with Annealed Language Learning*, ICML 2026 ([arXiv 2509.06888](https://arxiv.org/abs/2509.06888)) | Geniş | EVREN'deki `laya` sınıflayıcısı mmBERT-base tabanlı ve zorluk sınıflayıcısının tabanı olarak düşünülüyor. | ✔ |
| 12 | Olumsuzluk duyarlılığı: *Semantic Adapter for Universal Text Embeddings: Diagnosing and Mitigating Negation Blindness* ([arXiv 2504.00584](https://arxiv.org/abs/2504.00584)) ve Anschütz vd., *This is not correct! Negation-aware Evaluation of Language Generation Systems* ([arXiv 2307.13989](https://arxiv.org/abs/2307.13989)) | Çekirdek (birincisi) | C3 hipotezi ("kök bulma olumsuzluk ekini silerse false hit doğar") gömme modellerinin olumsuzluğu zaten zayıf temsil ettiği bulgusuna dayanmalı. İkinci çalışma kural tabanlı olumsuzlaştırma aracıyla zor negatif seti (CANNOT) üretiyor; D2 için aynı tarif Türkçeye uyarlanabilir. | ✔ |
| 13 | Kusupati vd., *Matryoshka Representation Learning*, NeurIPS 2022 ([arXiv 2205.13147](https://arxiv.org/abs/2205.13147)) | Geniş | EVREN raporu Matryoshka gömme boyutunu yeni bir ayar düğmesi olarak öneriyor; yöntemin kaynağı bu makale. | ✔ |
| 14 | Zheng vd., *SGLang: Efficient Execution of Structured Language Model Programs* (RadixAttention), NeurIPS 2024 ([arXiv 2312.07104](https://arxiv.org/abs/2312.07104)) | Geniş | Otomatik ön ek önbelleğinin (KV önbelleği yeniden kullanımı) en yaygın uygulaması; C2'de sağlayıcının ön ek önbelleğinin nasıl çalıştığını açıklamak için gerekli. | ✔ |
| 15 | Akın ve Akın, *Zemberek, an Open Source NLP Framework for Turkic Languages* (2007) | Geniş | Veri planı ve EVREN raporu kök çözümleme için Zemberek'i kullanıyor, ama aracın kendi atfı yok. Literatürde bu künyeyle atıf alıyor (ör. TurkicNLP, arXiv 2602.19174). | ✔ (atıf biçimi) |
| 16 | Holtzman vd., *Surface Form Competition: Why the Highest Probability Answer Isn't Always Right*, EMNLP 2021 ([ACL Anthology](https://aclanthology.org/2021.emnlp-main.564/)) | Çekirdek | Aynı cevabın farklı yazımlarının olasılığı bölmesi; logprob testindeki `'An'` / `' Ankara'` durumu (Bölüm 4.2). | ✔ |
| 17 | Zheng vd., *Large Language Models Are Not Robust Multiple Choice Selectors*, ICLR 2024 ([arXiv 2309.03882](https://arxiv.org/abs/2309.03882)) | Çekirdek | Şık harfi önyargısı ve PriDe düzeltmesi; çoktan seçmeli sorularda logprob güveninin önyargısız hesaplanması için (Bölüm 4.2). | ✔ |
| 18 | *Reasoning Models Better Express Their Confidence* ([arXiv 2505.14489](https://arxiv.org/abs/2505.14489)) | Geniş | Düşünmenin kalibrasyonu iyileştirdiği bulgusu (Bölüm 4.3). | ✔ |
| 19 | Zeng vd., *Thinking Out Loud: Do Reasoning Models Know When They're Right?* ([arXiv 2504.06564](https://arxiv.org/abs/2504.06564)) | Geniş | Akıl yürüten modellerde kalibrasyonun göreve göre değiştiği bulgusu (Bölüm 4.3). | ✔ |
| 20 | Mei vd., *Reasoning about Uncertainty: Do Reasoning Models Know When They Don't Know?* ([arXiv 2506.18183](https://arxiv.org/abs/2506.18183)) | Geniş | Akıl yürüten modellerin aşırı güveni (Bölüm 4.3). | ✔ |
| 21 | Li vd., *Qwen3-VL-Embedding and Qwen3-VL-Reranker*, 2026 ([arXiv 2601.04720](https://arxiv.org/abs/2601.04720)) | Çekirdek (B17 yanına) | EVREN'deki reranker'ın gerçek model kimliği `qwen/qwen3-vl-reranker-8b`; atıf bu rapora yapılmalı (Bölüm 9). | ✔ |
| 22 | Ramírez vd., *Cache & Distil: Optimising API Calls to Large Language Models* | Geniş | Sinirsel önbellek + model çağrısı optimizasyonu (Bölüm 2.1). | Repodaki iki makalenin kaynakçasında geçiyor |

Satır 12 iki çalışma içerdiği için toplam 23 çalışma.

**Kullanılan modellerin teknik raporları** (listedeki Llama 3 ve Qwen2.5 raporlarının yerine):

| EVREN modeli | Atıf | Doğrulandı |
|---|---|---|
| `gemma-4-31b` | Gemma Team, *Gemma 4 Technical Report* ([arXiv 2607.02770](https://arxiv.org/abs/2607.02770)) | ✔ |
| `glm-5.3` | GLM-5 Team, *GLM-5: from Vibe Coding to Agentic Engineering* ([arXiv 2602.15763](https://arxiv.org/abs/2602.15763)); GLM-5.x sürümleri bu rapora atıf istiyor | ✔ |
| `deepseek-v4.1-flash` | DeepSeek-AI, *DeepSeek-V4* teknik raporu ([Hugging Face Papers 2606.19348](https://huggingface.co/papers/2606.19348)) | ✔ (künye ayrıntısı kontrol edilmeli) |
| `qwen3.8-flash-next` | Ayrı bir teknik rapor bulunamadı; model kartına atıf yapılmalı | — |
| `qwen3-embedding-8b` | Qwen3 Embedding raporu (repoda var, Bölüm 7'de çekirdeğe alınması önerildi) | ✔ |
| Bilge-embedding-1B | Model kartı ve bilge.gov.tr (teknik rapor yok) | ✔ |

---

## 7. Repoda var, çekirdeğe alınması gerekenler

| Makale | Neden çekirdeğe? |
|---|---|
| **Ramirez vd. 2024**, *Optimising Calls to LLMs with Uncertainty-Based Two-Tier Selection* | Küçük modelin ilk iki token olasılığı arasındaki farkı (margin) güven sinyali olarak kullanan, eğitim gerektirmeyen bir basamak öneriyor. Makale, bu basit yöntemin yardımcı model eğiten yöntemleri geçtiğini raporluyor. EVREN logprob verdiği için doğrudan uygulanabilir; eğitilmiş zorluk sınıflayıcısının bu basit sinyalden daha iyi olduğunu göstermek zorundasınız. Yüzey biçimi varyantları toplanarak uygulanmalı (Bölüm 4.2). |
| **CARROT** (Somerstep vd. 2025) | Her model için doğruluğu ve maliyeti ayrı ayrı tahmin eden yönlendirici. EVREN'de düşünme token'ı ayrı fiyatlandığı ve düşünme açıkken maliyeti çıktı uzunluğu belirlediği için bütçe duyarlı modun maliyet tahmini tarafına doğrudan temel. |
| **Soiffer vd. 2025**, *Semantic Agreement Enables Efficient Open-Ended LLM Cascades* | TR-Mevzuat ve ajan adımlarında cevaplar açık uçlu olacak. Orada ham logprob yüzey biçimi rekabetinden en çok etkilenir; küçük modelin birkaç cevabının anlamca uyuşması, logprob'la birlikte kullanılacak ana güven sinyali adayı. |
| **Tian vd. 2023**, *Just Ask for Calibration* | İlk sürümde "logprob yoksa" koşuluyla önerilmişti. Logprob var, ama makale RLHF modellerinin logprob'larının aşırı güvenli olabildiğini ve sözlü güvenin daha iyi kalibre olabildiğini gösteriyor. Logprob tabanlı güvenin kalibrasyon kıyası bu makale olmadan savunulamaz. |
| **Gao vd. 2024**, *Cost-Efficient LLM Serving for Multi-turn Conversations* | Çok turlu konuşmada KV önbelleğinin yeniden kullanımı. C2 ana katkı olarak ilan edilmiş, ama çekirdekte ön ek önbelleğini anlatan tek bir makale yok. Bölüm 3.3'teki %93 önbellek payı bu ihtiyacı daha da belirgin kılıyor. |
| **Chenchen vd. 2025**, *Auditing Prompt Caching in Language Model APIs* | Bir API'nin istem önbelleğini, yanıt süresi farkından dışarıdan tespit etme yöntemi. Pilotta ön ek önbelleği isabeti bir modelde 199/200, dört modelde 0/200 çıktı. Bu farkı sistematik ölçmek için birebir yöntem. Ayrıca önbelleğin gizlilik riskini de belgeliyor; KVKK tartışmasında işe yarar. |
| **Qwen3 Embedding** teknik raporu | Seçilen gömme modelinin (`qwen3-embedding-8b`) kendi makalesi. Önbelleğin merkezindeki modelin çekirdekte olmaması büyük bir eksik. Reranker için ise Qwen3-VL raporu gerekiyor (Bölüm 6, satır 21). |

---

## 8. Çıkarılabilecekler

Ekteki tabloda "Çıkar" kararı verilen 33 makale beş gruba ayrılıyor. Çıkarmak, tezde hiç anılmayacakları anlamına gelmiyor. Gerekirse ilgili alt alan bir cümleyle ve tek bir temsilci atıfla geçilebilir. Ama okuma ve özetleme emeği bunlara harcanmamalı.

1. **Model içi erken çıkış ve spekülatif kod çözme (9 makale):** DeeBERT, PABEE, TangoBERT, LayerSkip, BiLD, Leviathan, Cascade Speculative Drafting, Enomoto ve Dohan. Bunlar tek bir modelin içinde ya da token düzeyinde çalışıyor; tezin karar birimi ise sorgu ve ajan adımı. Narasimhan vd. (*Faster Cascades via Speculative Decoding*) bu iki dünyayı ayıran tek atıf olarak geniş listede bırakıldı. **Dohan vd.'nin *Language Model Cascades* makalesi adına rağmen maliyet basamağıyla ilgili değil**; LM bileşimini olasılıksal programlama olarak ele alan bir pozisyon makalesi.
2. **Kuramsal learning-to-defer (3 makale):** Madras, Verma, Mao. Bu alt alan için Mozannar vd. tek başına yeterli.
3. **Türkçe içermeyen ya da tezle bağı dolaylı kıyaslar (6 makale):** MLQA (Türkçe içermiyor; tam metinde "Turkish" hiç geçmiyor), MMLU-Pro (yalnız İngilizce), XTREME, HELM, AgentBench, Toolformer.
4. **Havuzda olmayan modellerin raporları ve genel taramalar (6 makale):** Llama 3, Qwen2.5, Zhao vd.'nin genel LLM taraması, Lu vd.'nin küçük model taraması, Lu vd.'nin model birleştirme taraması ve Ji vd.'nin halüsinasyon taraması. Llama 3 ve Qwen2.5 yerine Bölüm 6'daki model raporları konmalı.
5. **Diğerleri (9 makale):** Tryage, Dong (KBQA), ThriftLLM (sınıflandırma odaklı), Regmi (GPTCache'in kapsadığı basit bir uygulama), LaBSE, jina-embeddings-v3, Xin (seçici tahmin), Yin (Kadavath'ı tekrarlıyor) ve Yuan (roofline analizi; API ortamında ölçülemez).

---

## 9. Küçük düzeltmeler

- **B17d etiketi yanlış eşleşiyor.** `B17d_STSb_TR.pdf` aslında *Semantic Similarity Based Evaluation for Abstractive News Summarization* makalesi. Çekirdek özetindeki "ana bulgu" da bu makaleye ait (ROUGE'un eklemeli dilde yetersizliği). STSb-TR'nin adanmış veri seti makalesi (*Turkish Dataset for Semantic Textual Similarity*, SIU 2021) ise indirilmemiş. Ya etiket "Fikri vd. 2021, özetleme ve STS" olarak düzeltilmeli ya da SIU makalesi de eklenmeli.
- **EVREN'deki reranker'ın kimliği farklı.** Repodaki EVREN raporu `qwen3-reranker-8b` diyor ve gömme ile aynı rapora atıf ima ediyor. EVREN kartındaki gerçek model kimliği ise `qwen/qwen3-vl-reranker-8b`: çok kipli (multimodal) bir sıralayıcı, ama geçit şu an yalnızca metin belge kabul ediyor. Bağlam penceresi 4K token; önbellek doğrulamasında sorgu ve aday çiftlerinin bu sınıra sığması gerekiyor. Atıf Qwen3-VL-Embedding/Reranker raporuna yapılmalı.
- **Zemberek'in biçimbilimsel belirsizliği.** Zemberek'in kendi SSS sayfası projenin bakım modunda olduğunu ve tek bir Türkçe kelimenin bağlama göre 2 ile 10 arasında doğru çözümlemesi olabildiğini belirtiyor ("yarın" örneği: yar, yarı, yarın, yarmak kökleri). Kök çözümlemeyi önbellek normalleştirmesinde kullanmak, hangi çözümlemenin seçileceğine (belirsizlik giderme) karar vermeyi gerektiriyor. Repodaki Oflazer 1994 bu konuyu ele alıyor; `3_tum_makaleler.md`'de yalnızca bağlantı olarak duran Sak vd. 2007 (*Morphological Disambiguation of Turkish Text with Perceptron Algorithm*) da indirilmeli. Belirsizlik giderme hatası, D2'de false hit'in ayrı bir kaynağı olarak raporlanabilir.
- **Dosya adlarında yazar adı hataları:**
  - `2021_Enomoro_...` → yazar Enomoto.
  - `2022_Alecakr_...` → Alecakir.
  - `2024_Neha_...` → ilk yazar Neha **Gupta**; soyadı kullanılmalı.
  - `2022_Jonathan_...` → ilk yazar Jonathan **Mamou**.
  - `2026_Jiangeng_...` → ilk yazar Jiangeng **Chang**. Çekirdekte "Chang vd." deniyor, dosya adında ad kullanılmış.
- **Yıllar:** `2026_Zhao_A_Survey_of_Large_Language_Models` ilk olarak 2023'te yayımlandı; 2026 sürüm tarihi olabilir. Atıfta ilk yayın yılı kullanılmalı.
- **Veri planı ile model havuzu tutarsız.** `veri_seti_plani.md` küçük model adayı olarak Qwen2.5-7B ve Llama-3.1-8B'yi gösteriyor; pilot ise EVREN havuzuyla yapıldı. Plan Bölüm 3.1'deki modellere göre güncellenmeli.
- **Can vd. 2007'den deneye taşınabilecek bir bulgu var.** Makale, Türkçe bilgi erişiminde basit kelime kesmenin (kelimenin ilk n harfini alma) lemmatizer tabanlı kök bulmayla benzer başarı verdiğini gösteriyor. D2'deki normalleştirme kollarına "ilk 5 harf" kolu eklenmeli. Bu hem çok ucuz bir baseline hem de C3 hipotezi için ilginç bir test. Kök kısa olduğunda olumsuzluk eki ilk 5 harfin içinde kalıyor (*açılır* → "açılı", *açılmaz* → "açılm"), kök uzun olduğunda ise kesilip atılıyor (*çalıştırır* ve *çalıştırmaz* → ikisi de "çalış"). Böylece false hit oranını kök uzunluğuna göre de inceleme imkânı veriyor. Ayrıca belirsizlik giderme gerektirmediği için Zemberek'in yukarıdaki sorununu da taşımıyor. **16 Aralık notu:** İlk önbellek deneyinde bu kol gömme girdisi olarak denendi ve top-1 doğruluğunu ham metne göre düşürdü (Bölüm 5.3). Gömme girdisi yerine ayrı bir tam eşleşme katmanının anahtarı olarak yeniden denenmeli.

---

## 10. Seçim yönteminin zayıf noktası

`3_tum_makaleler.md`'ye göre geniş tarama OpenAlex'te İngilizce sorgularla yapılmış ve atıf sayısı bir seçim ölçütü olarak kullanılmış. Bu yaklaşım iki yan etki doğuruyor:

- **Eski ve çok atıf alan ama tezle bağı zayıf makaleler listeye giriyor.** Örneğin Viola-Jones yüz tanıma basamağı (16 bin atıf) ve spekülatif kod çözme makaleleri.
- **Yeni ama doğrudan ilgili çalışmalar kaçıyor.** vCache (ICLR 2026) ve düşünme modu yönlendirmesi çalışmaları atıf sayısı henüz düşük olduğu için elenmiş olabilir.

Öneri: Çekirdekteki 31 makalenin her biri için **ileri atıf** (onlara atıf yapan çalışmalar) ve **geri atıf** (kaynakçaları) taraması yapın. Semantic Scholar'ın "citations" görünümü bunun için yeterli. Bölüm 2.1'deki çalışma tam olarak bu yolla, yani repodaki bir makalenin kaynakçasından bulundu. Bu tarama yalnızca çekirdek üzerinden yapıldığı için birkaç saatlik bir iş.

Ayrıca bu güncellemede görüldüğü gibi, platforma özgü kararlar (logprob'un varlığı, reranker'ın kimliği, ön ek önbelleği oranı) literatür seçimini doğrudan etkiliyor. Literatür listesinin EVREN üzerindeki her yeni ölçümden sonra kısaca gözden geçirilmesi önerilir.

---

## Ek: 140 makalenin tek tek kararı

**Kararlar:**

- **⭐ Çekirdek:** Çekirdekte kalsın.
- **⬆ Çekirdeğe:** Repoda var, çekirdeğe alınsın.
- **✓ Geniş:** Geniş listede kalsın.
- **✗ Çıkar:** Listeden çıkarılsın; gerekirse tek cümlelik atıf.

### 01. Yönlendirme

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2023_Hari_Tryage_Real_time_intelligent_Routing_of_User_Prompts_to_Large_Language` | ✗ Çıkar | Alan uzmanı model seçimi üzerine; maliyet ve zorluk ekseni zayıf. Survey atfı yeterli. |
| `2023_Shnitzer_Large_Language_Model_Routing_with_Benchmark_Datasets` | ✓ Geniş | Benchmark sonuçlarından yönlendirici öğrenen ilk çalışmalardan; tarihsel temel olarak kalsın. |
| `2024_Ding_Hybrid_LLM_Cost_Efficient_and_Quality_Aware_Query_Routing` | ⭐ Çekirdek | Zorluk temelli küçük/büyük yönlendirmenin doğrudan referansı. |
| `2024_Dong_Cost_efficient_Knowledge_based_Question_Answering_with_Large_Language_` | ✗ Çıkar | Bilgi grafı modelleriyle LLM birleşimi; tezin kapsamı dışında. |
| `2024_Hu_RouterBench_A_Benchmark_for_Multi_LLM_Routing_System` | ⭐ Çekirdek | Değerlendirme çerçevesi ve AIQ ölçütü için gerekli. |
| `2024_Lee_OrchestraLLM_Efficient_Orchestration_of_Language_Models_for_Dialogue_S` | ✓ Geniş | Küçük/büyük model arasında örnek benzerliğine göre geçiş yapıyor; önbellekle yönlendirme arasında köprü kuran nadir fikirlerden. |
| `2024_Lu_Merge_Ensemble_and_Cooperate_A_Survey_on_Collaborative_Strategies_in_t` | ✗ Çıkar | Ağırlıklı olarak model birleştirme (merging) taraması; LLM ensemble survey'i bu işi görüyor. |
| `2024_Lu_Routing_to_the_Expert_Efficient_Reward_guided_Ensemble_of_Large_Langua` | ✓ Geniş | Ödül modeli tabanlı yönlendirme (Zooter); kısa atıf yeterli. |
| `2024_Nguyen_MetaLLM_A_High_performant_and_Cost_efficient_Dynamic_Framework_for_Wra` | ✓ Geniş | API maliyetli bandit yönlendirme; kısa atıf. |
| `2024_Ramirez_Optimising_Calls_to_Large_Language_Models_with_Uncertainty_Based_Two_T` | ⬆ Çekirdeğe | Küçük modelin ilk iki token olasılığı arasındaki farkı (margin) kullanan eğitimsiz basamak; makalede yardımcı model eğiten yöntemleri geçiyor. EVREN logprob verdiği için doğrudan uygulanabilir; tezin en güçlü basit baseline'ı. Yüzey biçimi varyantları toplanarak kullanılmalı (Bölüm 4.2). |
| `2024_Stripelis_TensorOpera_Router_A_Multi_Model_Router_for_Efficient_LLM_Inference` | ✓ Geniş | Çok modelli yönlendirici sistemi; kısa atıf. |
| `2025_Ding_BEST_Route_Adaptive_LLM_Routing_with_Test_Time_Optimal_Compute` | ⭐ Çekirdek | Test anı hesaplamasını (çoklu örnekleme) yönlendirmeye katıyor; pilotta düşünme modunun etkisi görüldüğü için daha da önemli. |
| `2025_Huang_RouterEval_A_Comprehensive_Benchmark_for_Routing_LLMs_to_Explore_Model` | ✓ Geniş | 8.500+ model üzerinde yönlendirme verisi; ölçekleme bulgusu için kısa atıf. |
| `2025_Huang_ThriftLLM_On_Cost_Effective_Selection_of_Large_Language_Models_for_Cla` | ✗ Çıkar | Sınıflandırma sorguları için model topluluğu seçimi; üretken soru-cevaba ve ajan adımına uymuyor. |
| `2025_Li_LLM_Bandit_Cost_Efficient_LLM_Generation_via_Preference_Conditioned_Dy` | ✓ Geniş | Boşluk analizinde maliyetin sabit olmadığı tespiti için atıf yapılıyor; kalsın. |
| `2025_Ong_RouteLLM_Learning_to_Route_LLMs_with_Preference_Data` | ⭐ Çekirdek | Temel yönlendirici ve eşik taraması referansı. |
| `2025_Shirkavand_Cost_Aware_Contrastive_Routing_for_LLMs` | ✓ Geniş | Kara kutu API modelleri için perplexity parmak izi; EVREN havuzu API üzerinden kullanıldığı için ilginç bir alternatif. |
| `2025_Somerstep_CARROT_A_Cost_Aware_Rate_Optimal_Router` | ⬆ Çekirdeğe | Her model için hem doğruluğu hem maliyeti ayrı ayrı tahmin ediyor. Düşünme modunda maliyeti çıktı uzunluğu belirlediği için bütçe duyarlı modun maliyet tahmini tarafına doğrudan temel. SPROUT veri seti de bonus. |
| `2025_Song_IRT_Router_Effective_and_Interpretable_Multi_LLM_Routing_via_Item_Resp` | ⭐ Çekirdek | IRT ile yorumlanabilir zorluk; D1 etiketlemesiyle uyumlu. |
| `2025_Tao_GraphRouter_A_Graph_based_Router_for_LLM_Selections` | ✓ Geniş | Graf tabanlı yönlendirici; kısa atıf. Kaynakçası önemli bir eksiği gösteriyor (bkz. Bölüm 3). |
| `2025_Wang_MixLLM_Dynamic_Routing_in_Mixed_Large_Language_Models` | ⭐ Çekirdek | Gecikme kısıtlı ve sürekli öğrenen yönlendirme. |
| `2026_Chen_Harnessing_Multiple_Large_Language_Models_A_Survey_on_LLM_Ensemble` | ✓ Geniş | LLM ensemble taraması; yönlendirme ve basamağı sınıflandırıyor. |
| `2026_Jiangeng_A_Systematic_Survey_of_Large_Language_Model_Routing` | ⭐ Çekirdek | Güncel yönlendirme survey'i (yazar Jiangeng Chang). |
| `2026_Jitkrittum_Universal_Model_Routing_for_Efficient_LLM_Inference` | ✓ Geniş | Yeni eklenen modellere genelleşen yönlendirme. EVREN havuzunda model sürümleri değiştiği için tartışma bölümünde gerekli; deney yapılmayacaksa geniş listede kalsın. |
| `2026_VarangotReille_Doing_More_with_Less_A_Survey_on_Routing_Strategies_for_Resource_Optim` | ⭐ Çekirdek | Güncel survey; ajan adımlarını yönlendirme noktası olarak görme önerisi tezle örtüşüyor. |

### 02. Basamaklı çağrı ve verimli çıkarım

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2018_Madras_Predict_Responsibly_Improving_Fairness_and_Accuracy_by_Learning_to_Def` | ✗ Çıkar | Adalet odaklı learning-to-defer; tezle bağı zayıf. |
| `2020_Mozannar_Consistent_Estimators_for_Learning_to_Defer_to_an_Expert` | ✓ Geniş | Learning-to-defer kuramının temeli; bu alt alan için tek atıf olarak yeterli. |
| `2020_Xin_DeeBERT_Dynamic_Early_Exiting_for_Accelerating_BERT_Inference` | ✗ Çıkar | Tek model içinde katman düzeyinde erken çıkış; sistem düzeyindeki model seçimiyle ilgisi yok. |
| `2020_Zhou_BERT_Loses_Patience_Fast_and_Robust_Inference_with_Early_Exit` | ✗ Çıkar | Aynı gerekçe: model içi erken çıkış. |
| `2021_Enomoro_Learning_to_Cascade_Confidence_Calibration_for_Improving_the_Accuracy_` | ✗ Çıkar | Görüntü sınıflandırma basamakları; ayrıca dosya adında yazım hatası var (Enomoto). |
| `2022_Dohan_Language_Model_Cascades` | ✗ Çıkar | Adı yanıltıcı: maliyet basamağı değil, LM bileşimini olasılıksal programlama olarak ele alan bir pozisyon makalesi. |
| `2022_Jonathan_TangoBERT_Reducing_Inference_Cost_by_using_Cascaded_Architecture` | ✗ Çıkar | BERT sınıflandırıcıları için basamak; LLM dönemi çalışmaları bunu kapsıyor. Yazar adı Mamou. |
| `2022_Verma_Calibrated_Learning_to_Defer_with_One_vs_All_Classifiers` | ✗ Çıkar | Learning-to-defer kalibrasyonu; Mozannar atfı yeterli. |
| `2023_Jiang_LLMLingua_Compressing_Prompts_for_Accelerated_Inference_of_Large_Langu` | ✓ Geniş | İstem sıkıştırma ön eki değiştirip sağlayıcı önbelleğini bozabilir; C2 tartışmasında karşı örnek olarak kısa atıf. |
| `2023_Jitkrittum_When_Does_Confidence_Based_Cascade_Deferral_Suffice` | ⭐ Çekirdek | Güven tabanlı ertelemenin ne zaman yettiğine dair kuramsal temel. |
| `2023_Kim_Speculative_Decoding_with_Big_Little_Decoder` | ✗ Çıkar | Token düzeyinde spekülatif kod çözme; tezin karar birimi sorgu ve adım. |
| `2023_Leviathan_Fast_Inference_from_Transformers_via_Speculative_Decoding` | ✗ Çıkar | Aynı gerekçe; gerekiyorsa Narasimhan üzerinden tek cümle. |
| `2023_Mao_Two_Stage_Learning_to_Defer_with_Multiple_Experts` | ✗ Çıkar | Çok uzmanlı learning-to-defer kuramı; tezle bağı zayıf. |
| `2024_Aggarwal_AutoMix_Automatically_Mixing_Language_Models` | ⭐ Çekirdek | Küçük modelin kendi kendini doğrulamasıyla tırmanma; logprob gerektirmediği için API ortamına uygun. |
| `2024_Chen_Cascade_Speculative_Drafting_for_Even_Faster_LLM_Inference` | ✗ Çıkar | Spekülatif kod çözme varyantı. |
| `2024_Chen_FrugalGPT_How_to_Use_Large_Language_Models_While_Reducing_Cost_and_Imp` | ⭐ Çekirdek | Basamak ve bütçe yaklaşımının temel referansı. |
| `2024_Elhoushi_LayerSkip_Enabling_Early_Exit_Inference_and_Self_Speculative_Decoding` | ✗ Çıkar | Model içi erken çıkış ve kendi kendine spekülatif kod çözme. |
| `2024_Neha_Language_Model_Cascades_Token_level_uncertainty_and_beyond` | ⭐ Çekirdek | Token düzeyi belirsizlikle basamak (ilk yazar Neha Gupta). EVREN logprob verdiği için API üzerinden uygulanabilir; düşünme açıkken yalnız cevap token'larıyla sınırlanmalı (Bölüm 4.3). |
| `2024_Nie_Online_Cascade_Learning_for_Efficient_Inference_over_Streams` | ✓ Geniş | Akış üzerinde çevrimiçi basamak öğrenimi; canlı sistem ayarı için kısa atıf. |
| `2024_Yue_Large_Language_Model_Cascades_with_Mixture_of_Thoughts_Representations` | ✓ Geniş | Küçük modelin birden çok cevabının tutarlılığıyla tırmanma; açık uçlu cevaplarda logprob'a ek güven sinyali. |
| `2025_Dekoninck_A_Unified_Approach_to_Routing_and_Cascading_for_LLMs` | ⭐ Çekirdek | Yönlendirme ve basamağı tek çerçevede birleştiriyor; tezin mimarisine en yakın kuramsal çalışma. |
| `2025_Narasimhan_Faster_Cascades_via_Speculative_Decoding` | ✓ Geniş | Basamak ile spekülatif kod çözmeyi ayırmak için tek atıf olarak kalsın. |
| `2025_Rabanser_Gatekeeper_Improving_Model_Cascades_Through_Confidence_Tuning` | ⭐ Çekirdek | Küçük modelin güvenini ince ayarla iyileştiriyor. Koşullu: ağırlıklara erişim gerektirdiği için yalnız küçük model H200'de kendi barındırılırsa uygulanabilir; EVREN API'siyle mümkün değil. |
| `2025_Soiffer_Semantic_Agreement_Enables_Efficient_Open_Ended_LLM_Cascades` | ⬆ Çekirdeğe | Açık uçlu cevaplarda (TR-Mevzuat, ajan adımları) anlamsal uzlaşıyla erteleme. Ham logprob burada yüzey biçimi rekabetinden en çok etkilendiği için logprob'la birlikte kullanılacak ana güven sinyali adayı. |
| `2025_Valkanas_C3PO_Optimized_Large_Language_Model_Cascades_with_Probabilistic_Cost_C` | ⭐ Çekirdek | Olasılıksal maliyet kısıtlı basamak; bütçe duyarlı mod için temel. |
| `2025_Zellinger_Cost_Saving_LLM_Cascades_with_Early_Abstention` | ⭐ Çekirdek | Erken çekimser kalma; hata ayrıştırmasında 'çözülemez' sınıfıyla ilgili. |

### 03. Belirsizlik, kalibrasyon ve zorluk

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2017_Guo_On_Calibration_of_Modern_Neural_Networks` | ⭐ Çekirdek | Kalibrasyon ve ECE ölçütü. |
| `2021_Xin_The_Art_of_Abstention_Selective_Prediction_and_Error_Regularization_fo` | ✗ Çıkar | Sınıflandırmada seçici tahmin; Wen survey'i kapsıyor. |
| `2022_Kadavath_Language_Models_Mostly_Know_What_They_Know` | ⭐ Çekirdek | LLM'lerin kendi doğruluklarını tahmin edebilmesi. |
| `2023_Ji_Survey_of_Hallucination_in_Natural_Language_Generation` | ✗ Çıkar | Genel halüsinasyon taraması; tezin sorusuyla bağı dolaylı. |
| `2023_Kuhn_Semantic_Uncertainty_Linguistic_Invariances_for_Uncertainty_Estimation` | ✓ Geniş | Anlamsal belirsizlik; Farquhar'ın öncülü. |
| `2023_Tian_Just_Ask_for_Calibration_Strategies_for_Eliciting_Calibrated_Confidenc` | ⬆ Çekirdeğe | EVREN logprob veriyor, ama bu makale RLHF modellerinin logprob'larının aşırı güvenli olabildiğini ve sözlü güvenin daha iyi kalibre olabildiğini gösteriyor. Logprob tabanlı güvenin kalibrasyon kıyası için gerekli. |
| `2023_Wang_Self_Consistency_Improves_Chain_of_Thought_Reasoning_in_Language_Model` | ✓ Geniş | Çoklu örnekleme tutarlılığı; açık uçlu cevaplarda logprob'a ek güven sinyali (k kat maliyet). |
| `2023_Yin_Do_Large_Language_Models_Know_What_They_Dont_Know` | ✗ Çıkar | Kadavath'ın bulgusunu tekrarlıyor. |
| `2024_Farquhar_Detecting_hallucinations_in_large_language_models_using_semantic_entro` | ✓ Geniş | Anlamsal entropi (Nature); açık uçlu güven tahmini için kanonik atıf. |
| `2024_Kossen_Semantic_Entropy_Probes_Robust_and_Cheap_Hallucination_Detection_in_LL` | ✓ Geniş | Gizli katman durumlarına ihtiyaç duyuyor; logprob'un aksine EVREN API'si bunları vermiyor, yalnız kendi barındırmada uygulanabilir. |
| `2024_Park_Large_Language_Models_are_Students_at_Various_Levels_Zero_shot_Questio` | ✓ Geniş | LLM'leri farklı seviyede 'öğrenci' yapıp soru zorluğu tahmini; D1'in model temelli etiketleme yöntemine doğrudan dayanak. |
| `2025_Wen_Know_Your_Limits_A_Survey_of_Abstention_in_Large_Language_Models` | ✓ Geniş | Çekimserlik taraması. |
| `2025_Xia_A_Survey_of_Uncertainty_Estimation_Methods_on_Large_Language_Models` | ✓ Geniş | Belirsizlik tahmini taraması. |

### 04. Anlamsal önbellek ve vektör arama

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2018_Malkov_Efficient_and_Robust_Approximate_Nearest_Neighbor_Search_Using_Hierarc` | ✓ Geniş | HNSW; vektör arama altyapısı için tek atıf. |
| `2019_Johnson_Billion_Scale_Similarity_Search_with_GPUs` | ✓ Geniş | FAISS; aynı gerekçe. |
| `2023_Bang_GPTCache_An_Open_Source_Semantic_Cache_for_LLM_Applications_Enabling_F` | ⭐ Çekirdek | Anlamsal önbelleğin kanonik sistemi. |
| `2023_Gim_Prompt_Cache_Modular_Attention_Reuse_for_Low_Latency_Inference` | ✓ Geniş | Modüler dikkat yeniden kullanımı; ön ek önbelleğinin temeli. |
| `2023_Kwon_Efficient_Memory_Management_for_Large_Language_Model_Serving_with_Page` | ✓ Geniş | vLLM/PagedAttention; servis altyapısı. |
| `2024_Gao_Cost_Efficient_Large_Language_Model_Serving_for_Multi_turn_Conversatio` | ⬆ Çekirdeğe | Çok turlu konuşmada KV önbelleğinin yeniden kullanımı. Ana katkılardan C2 (iki katmanlı önbellek) için çekirdekte hiç sağlayıcı/ön ek önbelleği makalesi yok; bu boşluğu dolduruyor. |
| `2024_Li_SCALM_Towards_Semantic_Caching_for_Automated_Chat_Services_with_Large_` | ⭐ Çekirdek | Gerçek log ile önbellek analizi. |
| `2024_Regmi_GPT_Semantic_Cache_Reducing_LLM_Costs_and_Latency_via_Semantic_Embeddi` | ✗ Çıkar | Basit bir GPT tabanlı anlamsal önbellek uygulaması; GPTCache ve MeanCache kapsıyor. |
| `2024_Zhu_Efficient_Prompt_Caching_via_Embedding_Similarity` | ⭐ Çekirdek | Gömme benzerliğiyle önbellekleme; tek sayı değişimi zor negatif örneği. |
| `2025_Chakraborty_Generative_Caching_for_Structurally_Similar_Prompts_and_Responses` | ⭐ Çekirdek | GenCache; ajan eylemlerini önbellekliyor, yanlış isabeti ayırıyor. |
| `2025_Chen_Category_Aware_Semantic_Caching_for_Heterogeneous_LLM_Workloads` | ⭐ Çekirdek | Kategoriye ve yüke göre eşik; P95'i politika parametresi olarak kullanıyor. |
| `2025_Chenchen_Auditing_Prompt_Caching_in_Language_Model_APIs` | ⬆ Çekirdeğe | API'nin istem önbelleğini zamanlama farkından dışarıdan tespit etme yöntemi. EVREN'in ön ek önbelleği davranışını ölçmek (pilotta 0/200 ile 199/200 farkı) için birebir yöntem; gizlilik riskini de belgeliyor. |
| `2025_Gill_Advancing_Semantic_Caching_for_LLMs_with_Domain_Specific_Embeddings_an` | ⭐ Çekirdek | Alana özel ince ayarlı gömme ile önbellek. Türkçeye özel Bilge-embedding-1B ile çok dilli qwen3-embedding-8b karşılaştırması bu çalışmanın sorusunun Türkçe karşılığı. |
| `2025_Gill_MeanCache_User_Centric_Semantic_Caching_for_LLM_Web_Services` | ⭐ Çekirdek | Kullanıcı tarafı önbellek, bağlam zinciri kontrolü. |
| `2025_Yan_ContextCache_Context_Aware_Semantic_Cache_for_Multi_Turn_Queries_in_La` | ✓ Geniş | Çok turlu bağlam farkındalıklı önbellek (4 sayfalık demo); ajan adımında önbellek için kısa atıf. |
| `2025_Yao_CacheBlend_Fast_Large_Language_Model_Serving_for_RAG_with_Cached_Knowl` | ✓ Geniş | RAG'de parça bazlı KV birleştirme; mevzuat RAG ajanında ön ek önbelleği tartışmasına girer. |
| `2026_Singh_Asynchronous_Verified_Semantic_Caching_for_Tiered_LLM_Architectures` | ⭐ Çekirdek | Krites: doğrulamalı, katmanlı önbellek. |
| `2026_Zhang_From_Similarity_to_Vulnerability_Key_Collision_Attack_on_LLM_Semantic_` | ⭐ Çekirdek | Anahtar çakışması saldırısı; yanlış isabetin kötü niyetli boyutu. Çekirdekte kalabilir ama öncelik düşük. |

### 05. Cümle gömmeleri

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2017_Cer_SemEval_2017_Task_1_Semantic_Textual_Similarity_Multilingual_and_Cross` | ✓ Geniş | STS temel görevi; en-tr diller arası izi var. |
| `2019_Reimers_Sentence_BERT_Sentence_Embeddings_using_Siamese_BERT_Networks` | ✓ Geniş | SBERT; cümle gömmelerinin temeli. |
| `2019_Yang_PAWS_X_A_Cross_lingual_Adversarial_Dataset_for_Paraphrase_Identificati` | ✓ Geniş | Türkçe içermiyor; yalnızca zor negatif üretme yöntemi (kelime karıştırma) için atıf. |
| `2020_Karpukhin_Dense_Passage_Retrieval_for_Open_Domain_Question_Answering` | ✓ Geniş | DPR; RAG ajanının getirme bileşeni için. |
| `2020_Reimers_Making_Monolingual_Sentence_Embeddings_Multilingual_using_Knowledge_Di` | ✓ Geniş | Çok dilli bilgi damıtma; Türkçe gömme taban modelleri için. |
| `2021_Gao_SimCSE_Simple_Contrastive_Learning_of_Sentence_Embeddings` | ✓ Geniş | Karşıtlıklı (contrastive) gömme eğitimi; Türkçe gömme ince ayarı yapılırsa gerekli. |
| `2022_Feng_Language_agnostic_BERT_Sentence_Embedding` | ✗ Çıkar | LaBSE çeviri çifti bulmaya odaklı; önbellek benzerliği için uygun değil. |
| `2022_Wang_Text_Embeddings_by_Weakly_Supervised_Contrastive_Pre_training` | ✓ Geniş | E5. |
| `2023_Muennighoff_MTEB_Massive_Text_Embedding_Benchmark` | ✓ Geniş | MTEB; Türkçe karşılıkları (TR-MTEB, TR-TEB) eklenmeli. |
| `2024_Chen_M3_Embedding_Multi_Linguality_Multi_Functionality_Multi_Granularity_Te` | ✓ Geniş | BGE-M3; çok dilli baseline gömme. Bilge-embedding-1B ile birlikte D2 karşılaştırmasına girebilir. |
| `2024_Sturua_jina_embeddings_v3_Multilingual_Embeddings_With_Task_LoRA` | ✗ Çıkar | Aday gömme havuzunda değil; baseline sayısını gereksiz büyütüyor. |
| `2024_Wang_Multilingual_E5_Text_Embeddings_A_Technical_Report` | ✓ Geniş | mE5; çok dilli baseline gömme. |
| `2025_Yanzhao_Qwen3_Embedding_Advancing_Text_Embedding_and_Reranking_Through_Foundat` | ⬆ Çekirdeğe | Seçilen gömme modelinin (qwen3-embedding-8b) kendi raporu; Matryoshka boyut ayarı da buradan geliyor. Çekirdekte olmaması büyük eksik. EVREN'deki reranker ise qwen3-vl-reranker-8b; onun için Qwen3-VL raporu ayrıca eklenmeli. |

### 06. Türkçe doğal dil işleme

| Dosya | Karar | Gerekçe |
|---|---|---|
| `1994_Oflazer_Tagging_and_morphological_disambiguation_of_Turkish_text` | ✓ Geniş | Türkçe biçimbilimsel belirsizlik giderme. |
| `1995_Oflazer_Two_level_Description_of_Turkish_Morphology` | ✓ Geniş | Türkçe biçimbilimin iki seviyeli tanımı; temel atıf. |
| `2007_Can_Information_retrieval_on_Turkish_texts` | ⭐ Çekirdek | Türkçe bilgi erişiminde basit kelime kesmenin (ilk n harf) lemmatizer tabanlı kök bulma kadar etkili olduğunu gösteriyor. D2 normalleştirme deneyine 'ilk 5 harf' kolu eklenmeli. |
| `2010_Coltekin_A_Freely_Available_Morphological_Analyzer_for_Turkish` | ✓ Geniş | TRmorph; Zemberek'e alternatif biçimbilim çözümleyicisi. |
| `2020_Budur_Data_and_Representation_for_Turkish_Natural_Language_Inference` | ✓ Geniş | NLI-TR. |
| `2021_Fikri_Semantic_Similarity_Based_Evaluation_for_Abstractive_News_Summarizatio` | ⭐ Çekirdek | Çekirdekte 'B17d STSb-TR' adıyla duruyor, ama PDF özetleme değerlendirmesi makalesi. Etiket düzeltilmeli; adanmış veri seti makalesi (SIU 2021) ayrıca indirilmeli. |
| `2022_Alecakr_TurkishDelightNLP_A_Neural_Turkish_NLP_Toolkit` | ✓ Geniş | TurkishDelightNLP; kök bulma için araç alternatifi. Dosya adında yazım hatası (Alecakir). |
| `2022_Coltekin_Resources_for_Turkish_natural_language_processing_A_critical_survey` | ✓ Geniş | Türkçe kaynak taraması. |
| `2022_Safaya_Mukayese_Turkish_NLP_Strikes_Back` | ✓ Geniş | Mukayese; Türkçe NLP kıyasları. |
| `2023_Kesgin_Developing_and_Evaluating_Tiny_to_Medium_Sized_Turkish_BERT_Models` | ✓ Geniş | Küçük Türkçe BERT modelleri; zorluk sınıflayıcısı için hafif kodlayıcı adayı. |
| `2023_Toraman_Impact_of_Tokenization_on_Language_Models_An_Analysis_for_Turkish` | ⭐ Çekirdek | Türkçe tokenizasyonun etkisi. |
| `2024_Acikgoz_Bridging_the_Bosphorus_Advancing_Turkish_Large_Language_Models_through` | ✓ Geniş | Türkçe LLM geliştirme. |
| `2024_Turker_VNLP_Turkish_NLP_Package` | ✓ Geniş | VNLP; aksan düzeltme ve normalleştirme aracı. |
| `2024_Yuksel_TurkishMMLU_Measuring_Massive_Multitask_Language_Understanding_in_Turk` | ⭐ Çekirdek | TurkishMMLU; pilot verisi. |
| `2025_Bayram_Setting_Standards_in_Turkish_NLP_TR_MMLU_for_Large_Language_Model_Eval` | ✓ Geniş | TR-MMLU. |
| `2025_Dehghan_A_Turkish_Dataset_and_BERTurk_Contrastive_Model_for_Semantic_Textual_S` | ✓ Geniş | Türkçe STS veri seti; D2 pozitif çiftleri için. |
| `2025_Ezerceli_TurkEmbed_Turkish_Embedding_Model_on_Natural_Language_Inference_Senten` | ✓ Geniş | TurkEmbed; Türkçe gömme baseline'ı. |
| `2026_Er_Cetvel_A_Unified_Benchmark_for_Evaluating_Language_Understanding_Gener` | ✓ Geniş | Cetvel; Türkçe LLM kıyası. |

### 07. Ajanlar, değerlendirme ve modeller

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2020_Artetxe_On_the_Cross_lingual_Transferability_of_Monolingual_Representations` | ✓ Geniş | XQuAD (Türkçe içeriyor). |
| `2020_Hendrycks_Measuring_Massive_Multitask_Language_Understanding` | ✓ Geniş | MMLU; TurkishMMLU'nun öncülü. |
| `2020_Hu_XTREME_A_Massively_Multilingual_Multi_task_Benchmark_for_Evaluating_Cr` | ✗ Çıkar | Genel çok dilli kıyas; Türkçe için Belebele/XQuAD/MKQA yeterli. |
| `2020_Lewis_MLQA_Evaluating_Cross_lingual_Extractive_Question_Answering` | ✗ Çıkar | MLQA Türkçe içermiyor; veri adayı olamaz. |
| `2020_Lewis_Retrieval_Augmented_Generation_for_Knowledge_Intensive_NLP_Tasks` | ✓ Geniş | RAG; mevzuat ajanı için. |
| `2021_Chen_FinQA_A_Dataset_of_Numerical_Reasoning_over_Financial_Data` | ✓ Geniş | Sayısal akıl yürütme; zor adım kaynağı. |
| `2021_Longpre_MKQA_A_Linguistically_Diverse_Benchmark_for_Multilingual_Open_Domain_Q` | ✓ Geniş | MKQA (Türkçe içeriyor). |
| `2021_Zhu_TAT_QA_A_Question_Answering_Benchmark_on_a_Hybrid_of_Tabular_and_Textu` | ✓ Geniş | TAT-QA; tablo karşılaştırma ve yıllık artış adımları. |
| `2022_Wei_Chain_Of_Thought_Prompting_Elicits_Reasoning_in_Large_Language_Models` | ✓ Geniş | Düşünce zinciri; düşünme modu tartışması için. |
| `2023_Bommasani_Holistic_Evaluation_of_Language_Models` | ✗ Çıkar | HELM; genel değerlendirme çerçevesi, tezle bağı dolaylı. |
| `2023_Chen_Program_of_Thoughts_Prompting_Disentangling_Computation_from_Reasoning` | ✓ Geniş | Program of Thoughts; hesaplama adımı için. |
| `2023_Schick_Toolformer_Language_Models_Can_Teach_Themselves_to_Use_Tools` | ✗ Çıkar | Toolformer; araç kullanımı için ReAct atfı yeterli. |
| `2023_Yao_ReAct_Synergizing_Reasoning_and_Acting_in_Language_Models` | ✓ Geniş | Ajan hattının temel şablonu. |
| `2023_Zheng_Judging_LLM_as_a_Judge_with_MT_Bench_and_Chatbot_Arena` | ✓ Geniş | LLM-as-a-judge; açık uçlu cevap değerlendirmesi. |
| `2024_Bandarkar_The_Belebele_Benchmark_a_Parallel_Reading_Comprehension_Dataset_in_122` | ✓ Geniş | Belebele (tur_Latn). |
| `2024_Grattafiori_The_Llama_3_Herd_of_Models` | ✗ Çıkar | Llama 3 havuzda yok; yerine EVREN'de kullanılan modellerin teknik raporları konmalı (Gemma 4, GLM-5, DeepSeek-V4; Bölüm 6). |
| `2024_Li_LLM_Inference_Serving_Survey_of_Recent_Advances_and_Opportunities` | ✓ Geniş | Servis sistemleri taraması; kısa atıf. |
| `2024_Liu_AgentBench_Evaluating_LLMs_as_Agents` | ✗ Çıkar | Genel ajan kıyası; adım düzeyi yönlendirme için TwinRouterBench daha uygun (bkz. Bölüm 3). |
| `2024_Lu_Small_Language_Models_Survey_Measurements_and_Insights` | ✗ Çıkar | İkinci küçük model taraması; Wang survey'i yeterli. |
| `2024_Qwen_Qwen2_5_Technical_Report` | ✗ Çıkar | Qwen2.5 havuzda yok; Llama 3 ile aynı gerekçe. |
| `2024_Wang_MMLU_Pro_A_More_Robust_and_Challenging_Multi_Task_Language_Understandi` | ✗ Çıkar | Yalnız İngilizce. |
| `2024_Yuan_LLM_Inference_Unveiled_Survey_and_Roofline_Model_Insights` | ✗ Çıkar | Roofline tabanlı çıkarım analizi; API ortamında ölçülemez. |
| `2025_Singh_Global_MMLU_Understanding_and_Addressing_Cultural_and_Linguistic_Biase` | ✓ Geniş | Global-MMLU (Türkçe içeriyor); çeviri ve kültürel önyargı notu için. |
| `2025_Wang_A_Comprehensive_Survey_of_Small_Language_Models_in_the_Era_of_Large_La` | ✓ Geniş | Küçük modeller ve LLM işbirliği taraması. |
| `2026_Zhao_A_Survey_of_Large_Language_Models` | ✗ Çıkar | Genel LLM taraması (ilk sürümü 2023); tezin sorusuna katkısı yok. |

### 08. Çok amaçlı optimizasyon

| Dosya | Karar | Gerekçe |
|---|---|---|
| `2002_Deb_A_fast_and_elitist_multiobjective_genetic_algorithm_NSGA_II` | ✓ Geniş | NSGA-II; yalnızca eşik uzayı 3+ boyuta çıkarsa (eşik, düşünme ayarı, gömme boyutu) gerekli. İki eşikli taramada ızgara arama yeter. |
| `2019_Akiba_Optuna_A_Next_generation_Hyperparameter_Optimization_Framework` | ✓ Geniş | Optuna; çok amaçlı arama için pratik araç. |
