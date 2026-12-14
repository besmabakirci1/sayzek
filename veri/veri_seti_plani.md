# Veri Seti Toplama Planı

**Tez:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu

> EVREN Keşif Merkezi'nde bulunan uygun veri setleri için bkz. [`evren_veri_setleri.md`](evren_veri_setleri.md) (TR-Mevzuat-SC, TR-CBS-Komut vb.). Plan bu bulgularla birlikte okunmalı. GitHub ve Hugging Face'teki açık veri setleri için: [`acik_veri_setleri.md`](acik_veri_setleri.md).


Tez için birbirine bağlı üç veri seti gerekiyor:

| Kod | Veri seti | Ne için kullanılacak |
|---|---|---|
| **D1** | Zorluk / yönlendirme veri seti | Zorluk sınıflayıcısını eğitmek, yönlendirme ve basamaklı çağrıyı değerlendirmek |
| **D2** | Önbellek eşleşme veri seti | Benzerlik eşiğini ayarlamak, false hit'i ölçmek, kök çözümlemenin etkisini görmek |
| **D3** | İş yükü izi (trace) ve ölçüm kaydı | Gerçekçi bir sorgu akışında isabet oranı, gecikme ve maliyeti ölçmek, Pareto analizi yapmak |

## 1. D1: Zorluk / yönlendirme veri seti

**Birim:** Her örnek bir *sorgu* ya da bir *ajan adımı*dır. Her örnekte şunlar bulunur:

- girdi metni ve varsa bağlam (belge, tablo)
- altın cevap
- adım tipi
- kaynak

**Kaynaklar:**

| Katman | Kaynak | Not |
|---|---|---|
| Hazır Türkçe veriler | TurkishMMLU, TR-MMLU, Belebele (`tur_Latn`), XQuAD-tr, MKQA (tr), THQuAD, NLI-TR, Cetvel görevleri | Hemen kullanılabilir. Lisansları tek tek kontrol edilecek. |
| Çevrilmiş zor görevler | TAT-QA, FinQA, MultiHiertt alt kümeleri | Tablo karşılaştırma ve yıllık artış hesabı gibi "zor adım" örnekleri. LLM ile çevrilip örneklem üzerinden insan kontrolünden geçecek. |
| Kendi ajan hattımızın izleri | Türkçe belgeler üzerinde çalışan ReAct tipi ajan. Belgeler: KAP faaliyet raporları, TÜİK tabloları, Türkçe Vikipedi. | Her adım loglanacak. Adım tipleri: bilgi çekme (*"belgedeki tarih nedir"*), arama, hesaplama, karşılaştırma (*"iki tabloyu karşılaştırarak yıllık artışı hesapla"*), özetleme. Tezin asıl özgün kısmı bu. |
| Sentetik çoğaltma | LLM ile şablona dayalı soru üretimi | Az temsil edilen adım tiplerini dengelemek için. Test setine konmayacak. |

**Etiketleme (literatürdeki "performansa dayalı etiket" yaklaşımı; RouteLLM, Hybrid LLM, RouterBench):**

1. Her örneği küçük açık kaynak modelde (aday: Qwen2.5-7B / Llama-3.1-8B) ve büyük modelde çalıştır.
2. Her cevabın doğruluğunu belirle:
   - Kısa cevaplarda tam eşleşme ya da F1.
   - Sayısal cevaplarda tolerans.
   - Açık uçlu cevaplarda LLM-as-a-judge ve örneklem üzerinden insan kontrolü.
3. Etiketi belirle:
   - **Kolay:** Küçük model k örneklemenin en az k−1'inde doğru.
   - **Zor:** Küçük model yanlış, büyük model doğru.
   - **Çözülemez:** İkisi de yanlış. Bu örnekler raporda ayrı tutulacak.
4. Yumuşak etiket olarak şunlar da saklanacak: küçük modelin doğru cevap verme olasılığı, iki modelin skor farkı, token sayısı ve gecikme. Bunlar regresyon tabanlı yönlendirici ve IRT analizi için kullanılacak.
5. Rastgele 300–500 örnek iki kişi tarafından elle zorluk etiketiyle işaretlenecek. Model temelli etiketle uyumu Cohen's κ ile raporlanacak.

**Hedef büyüklük ve bölme:**

- **Büyüklük:** ≈15–20 bin etiketli sorgu ve ≈2–3 bin ajan adımı.
- **Bölme:** Eğitim / doğrulama / test.
  - Test setinin bir kısmı *kaynak bazında* ayrılacak. Örneğin bir kaynak eğitimde hiç görülmeyecek. Böylece dağılım kaymasına karşı genelleme ölçülebilir.
  - Veri sızıntısını önlemek için aynı belgeden gelen sorular aynı bölmede tutulacak.

## 2. D2: Önbellek eşleşme veri seti

**Birim:** (sorgu, önbellekteki sorgu, etiket) üçlüsü. Etiket "aynı cevap kabul edilebilir mi" sorusunun cevabı: *evet* ya da *hayır*.

**Pozitif çiftler (önbellekten yanıtlanması doğru olanlar):**

- **Çekim varyantları:** Kural tabanlı üretilecek. Zemberek ya da TRmorph ile kök ve ekler ayrıştırılıp kip, kişi ve nezaket ekleri değiştirilecek. Örnekler: *"dosyayı açar mısın"*, *"dosyayı açabilir misin"*, *"dosyayı açın lütfen"*.
- **Eş anlamlı yeniden ifade:** LLM ile üretilip elle kontrol edilecek.
- **Yazım varyantları:** Aksansız yazım (*"dosyayi acar misin"*), yazım hataları, büyük/küçük harf farkı.
- **Hazır kaynaklar:** STSb-TR'nin yüksek skorlu çiftleri, Türkçe soru benzerliği veri setleri.

**Negatif ve zor negatif çiftler (önbellekten yanıtlanması *yanlış* olanlar, false hit'i ölçmek için kritik):**

- **Varlık, sayı veya tarih değişimi:** *"2023 cirosu nedir"* ile *"2024 cirosu nedir"*.
- **Olumsuzluk ve kip değişimi:** *"açılır mı"* ile *"açılmaz mı"*. Kök çözümleme olumsuzluk ekini silerse false hit doğar. Tezde bu durum özellikle incelenecek.
- **Aynı kök, farklı niyet:** *"dosyayı aç"* ile *"dosyayı açan kim"*.

**Hedef büyüklük:**

- ≈10 bin çift.
- Pozitif/negatif oranı yaklaşık 1:1.
- Zor negatifler, negatiflerin en az %40'ı olacak.

**Normalleştirme deneyi:** Her çift dört farklı biçimde gömülecek:

- **Ham:** Metin olduğu gibi.
- **Küçük harf + aksan düzeltme:** Metin küçük harfe çevrilip aksanlar düzeltilecek.
- **Kök çözümlemeli:** Yalnız kökler, ya da kökler ve anlam taşıyan ekler (olumsuzluk, zaman) korunacak.
- **Hibrit:** Ham ve normalleştirilmiş gömmelerin birleşimi.

Bu dört biçim; isabet oranı, false hit oranı ve eşik eğrileri açısından karşılaştırılacak.

## 3. D3: İş yükü izi ve ölçüm kaydı

- **Sorgu akışı:** D1 ve D2'den üretilecek. Tekrar oranı Zipf dağılımıyla kontrol edilecek (örneğin %10, %30 ve %50 tekrar). Literatürdeki önbellek çalışmaları isabet oranını bu şekilde raporluyor.
- **Ölçülecekler:** Her çağrı için model, girdi ve çıktı token sayısı, TTFT, toplam gecikme, önbellek kararı (isabet/ıska ve benzerlik skoru), yönlendirici kararı ve güven skoru kaydedilecek.
- **Kullanım:** Bu loglardan ortalama ve P95 gecikme, maliyet ve doğruluk hesaplanacak. Eşik taramasıyla Pareto cephesi çıkarılacak. Bütçe duyarlı mod da bu loglar üzerinde çevrimdışı ayarlanacak.

## 4. Kalite, etik ve lisans

- **Veri kartı:** Her veri kaynağı için lisans, kaynak ve kullanım amacı bir veri kartında (*datasheet*) belgelenecek.
- **Kişisel veri:** Kişisel veri içeren metin kullanılmayacak (KVKK). Kamuya açık raporlar kullanılacak.
- **Sentetik ve çeviri veri:** Rastgele %10'u elle kontrol edilecek, hata oranı raporlanacak.
- **Veri sızıntısı:** Test setleri benchmark'ların kamuya açık test bölümleriyle çakışıyorsa bu not edilecek.

## 5. Takvim önerisi

| Hafta | İş |
|---|---|
| 1–2 | Hazır Türkçe veri setlerini indirme, lisans kontrolü, ortak formata (JSONL) dönüştürme |
| 3–4 | Küçük ve büyük model seçimi, çıkarım altyapısı (vLLM), değerlendirme betikleri |
| 5–7 | Ajan hattını kurma, Türkçe belge derlemi, adım loglarının toplanması |
| 8–9 | D1 etiketleme (iki modeli çalıştırma), insan etiketli alt küme |
| 10–11 | D2 çift üretimi (morfolojik varyantlar ve zor negatifler), elle kontrol |
| 12 | D3 iş yükü izleri, veri kartı, veri setinin sürümlenmesi |
