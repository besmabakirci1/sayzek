# EVREN Platformu İncelemesi ve Tezin Özgünlük Stratejisi

**Tarih:** 14 Aralık 2026
**Proje:** Ostimtech Sayzek - B* Labs (EVREN, org: `B* Labs.Sayzek_26-27`)

## 1. EVREN'in tez açısından önemli özellikleri

### 1.1 Model havuzu ve gerçek fiyatlar

Fiyatlar CR / 1M token cinsindendir. Yoğun saatlerde (hafta içi 09:00–18:00 TSİ) tüm fiyatlar ×2 olur.

| Model | Aktif param. | Bağlam | Girdi | Önbellekten girdi | Çıktı | Tezdeki rolü |
|---|---|---|---|---|---|---|
| `gemma-4-31b` | 31B (dense) | 256K | 0.378 | 0.045 | 1.285 | Ucuz katman (en ucuz sohbet modeli) |
| `qwen3.8-flash-next` | ~6B (MoE) | 256K | 0.567 | 0.060 | 1.776 | Ucuz katman, en yüksek eşzamanlılık |
| `deepseek-v4.1-flash` | ~16B (MoE) | 1M | 0.567 | 0.011 | 2.268 | Ucuz ama güçlü orta katman (ajan görevleri) |
| `glm-5.3` | ~40B (MoE) | 512K | 5.293 | 0.982 | 16.635 | Büyük model (amiral) |
| `qwen3-embedding-8b` | 7.6B | 40K | 0.037 | – | – | Önbellek gömmesi (TR-TEB'de 1., Matryoshka 32–4096 boyut) |
| `qwen3-reranker-8b` | 8.8B | 4K | 0.189 | – | – | Önbellek isabeti doğrulayıcı (aday) |
| `laya` | 0.32B (mmBERT, Türkçe ince ayar) | 8K | 0.68 | – | – | Zorluk sınıflayıcı tabanı / karşılaştırma noktası (baseline) |
| `clef` | 27B | 16K | 0.68 | – | – | Güçlü karar modeli (baseline) |

**Maliyet farkı:**

- `glm-5.3`, `gemma-4-31b`'den girdide ≈14 kat, çıktıda ≈13 kat pahalı.
- `glm-5.3`, `qwen3.8-flash-next`'ten ≈9 kat pahalı.

Bu fark, literatürdeki yönlendirme çalışmalarında kullanılan GPT-4 / Mixtral farkıyla aynı mertebede. Yani yönlendirmeden gerçek tasarruf beklenebilir.

### 1.2 Tezi doğrudan ilgilendiren mekanizmalar

1. **`auto` yönlendirme kipi zaten var.** Geçit isteği "yük ve yeteneğe göre" yönlendiriyor ve seçtiği modeli `X-Evren-Routed-Model` başlığında bildiriyor. Bu yönlendirme *sorgu zorluğuna* değil, *yüke* dayalı. Tez için hazır ve gerçek bir karşılaştırma noktası.
2. **Sunucu tarafında ön ek (prefix) önbelleği var.**
   - Önbellekten gelen girdi token'ları çok daha ucuz: `glm-5.3`'te 5.4 kat, `deepseek-v4.1-flash`'ta ≈50 kat.
   - Kotaya da yalnızca %3 ağırlıkla yazılıyor.
   - Yani sistemde *iki ayrı önbellek katmanı* var: sağlayıcının ön ek önbelleği ve bizim anlamsal önbelleğimiz.
3. **Yoğun saatte fiyat ×2.** Maliyet saate göre değişiyor.
4. **Canlı yük bilgisi var.**
   - Modellerin yük durumu (Boşta / Hafif / Orta / Yoğun) ve hızı (≈20–27 tok/s) görülebiliyor.
   - `GET /v1/quota?model=` eşzamanlılık bilgisini veriyor.
   - Yoğunlukta 429 `fair_share_limit_exceeded` ve 503 `model_capacity_exhausted` dönüyor.
   - Yani gecikme sabit değil, yüke bağlı.
5. **Düşünme ayarları.** `thinking: true/false`, `reasoning_effort` ve `max_tokens` (düşünme bütçesi) ayarlanabiliyor. Bu yüzden yönlendirme sadece "hangi model?" sorusu değil; doğru soru "hangi model, hangi düşünme ayarıyla?".
6. **Kota.** Günlük 25M token, dakikada 500k token.
7. **GPU.** 72 × H200 GPU, kredi ile rezerve edilebiliyor. 1 × H200 saatte 10 CR. Zorluk sınıflayıcısının ince ayarı ve küçük modelin kendi sunucumuzda çalıştırılması için kullanılabilir.

### 1.3 Açık konular

- **Kullanım şartları** 15 Aralık 2026'da onaylandı.
  - Şartlara göre istemler KVKK kapsamında işleniyor.
  - Kurum düzeyinde "corpus" rızası mekanizması var.
  - Bu yüzden API'ye kişisel ya da gizli veri gönderilmemeli.
- **Veri setleri:** Keşif Merkezi kataloğu incelendi; bkz. [`veri/evren_veri_setleri.md`](../veri/evren_veri_setleri.md).

---

## 2. Özgünlük: literatürde ne var, biz ne katıyoruz?

> **Güncelleme (15 Aralık 2026):** Ayrıntılı literatür boşluğu analizi ([`literatur/2_literatur_boslugu.md`](../literatur/2_literatur_boslugu.md)) bu bölümdeki önceliklendirmeyi değiştirdi.
> - **Katkı 1 (önbellek durumunu hesaba katan yönlendirme)** Eylül–Kasım 2026 ön baskılarında büyük ölçüde ele alınmış: ShadowPrefill, "Whose turn is it?", MultiTurnRoute, TurnCost. Artık ana katkı değil; atıf yapılarak destekleyici bileşen olarak kullanılacak.
> - **Ana katkılar artık şunlar:** Katkı 3 (Türkçe biçimbilim farkındalıklı önbellek), Katkı 6 (doğruluk kaybının ayrıştırılması) ve Katkı 2 (iki katmanlı önbellek ekonomisi).

Literatürde zorluk tahminli yönlendirme (Hybrid LLM, RouteLLM), basamaklı çağrı (FrugalGPT, AutoMix) ve anlamsal önbellek (GPTCache, MeanCache) ayrı ayrı iyi çalışılmış. Bunları sadece Türkçeye taşımak tek başına zayıf bir katkı olur. Özgünlük aşağıdaki eksenlerden gelmeli. Hepsi EVREN'in gerçek özelliklerinden doğuyor; sentetik simülasyonla gösterilemezler.

### Katkı 1: Önbellek durumunu hesaba katan adım düzeyinde yönlendirme (artık destekleyici; bkz. güncelleme notu)

**Gözlem:** Çok adımlı ajanda her adımda model değiştirmenin gizli bir maliyeti var. Önceki model, konuşmanın ön ekini kendi önbelleğinde tutuyor. Yeni modele geçince bu bağlamın tamamı *tam fiyatla* yeniden işleniyor (prefill).

**Örnek:** `deepseek-v4.1-flash`'ta önbellekli girdi normal girdiden ≈50 kat ucuz. 20 adımlık ve 30K token bağlamlı bir ajanda "kolay adımı ucuz modele gönder" kararı, önbellek kaybı yüzünden toplamda *daha pahalı* olabilir.

**Tezde yapılacak:**

- Yönlendirme kararının maliyet modeline önbellek yakınlığı (*cache affinity*) eklenecek. Karar ölçütü şu olacak: `beklenen kalite − λ · (çıktı maliyeti + önbelleğe göre ayarlanmış girdi maliyeti + yükten kaynaklanan gecikme)`.
- Bu karar ölçütü, önbelleği hesaba katmayan klasik yönlendirmeyle gerçek EVREN faturası üzerinden karşılaştırılacak.

**Literatür durumu:** Sorgu düzeyindeki yönlendirme çalışmaları bu maliyeti görmez. 2026'da ajan yönlendirme üzerine birkaç ön baskı çıktı (AgentRouter, inflation-aware routing). Ön ek önbelleğinin ekonomisini yönlendirme kararına dahil eden çalışma ise çok az. Tez yazılırken bu iddia güncel literatürle yeniden kontrol edilmeli.

### Katkı 2: İki katmanlı önbellek (anlamsal + sağlayıcı ön ek önbelleği)

Bu iki önbellek birbirini etkiliyor:

- Anlamsal önbellek isabet ettiğinde model hiç çağrılmıyor. Ama bir sonraki benzer istek için ön ek önbelleği de ısınmamış oluyor.
- İstem şablonunu sabit tutmak ön ek önbelleğini artırıyor.

**Tezde yapılacak:** Bu etkileşim ölçülecek. Hangi iş yükünde hangi katmanın ne kadar tasarruf getirdiği nicelendirilecek.

### Katkı 3: Türkçe biçimbilim farkındalıklı ve doğrulamalı anlamsal önbellek

Normalleştirme yöntemleri:

- **Ham metin:** Normalleştirme yok.
- **Kök çözümleme (Zemberek):** Ekler atılıp kökler kullanılır.
- **Anlam taşıyan ekleri koruyan normalleştirme:** Olumsuzluk, zaman ve kişi ekleri korunur; nezaket ve kip varyantları birleştirilir.
- **İki aşamalı doğrulama:** Önce `qwen3-embedding-8b` ile adaylar getirilir, sonra `qwen3-reranker-8b` ya da `laya` ile isabet doğrulanır.

**Hipotez:** Saf kök çözümleme isabet oranını artırır ama *false hit* oranını da artırır. Örneğin *"açılır mı"* ile *"açılmaz mı"* aynı köke iner. Anlam taşıyan ekleri koruyan normalleştirme bu dengeyi iyileştirir. Bu, eklemeli dillere özgü bir bulgu olur ve literatürde yok.

**Ek boyut:** Matryoshka gömme boyutu (32 → 4096) önbelleğin maliyet, gecikme ve doğruluk dengesine yeni bir ayar düğmesi olarak eklenecek.

### Katkı 4: Dinamik fiyat ve canlı yük altında bütçe duyarlı mod

Literatürdeki bütçe duyarlı yönlendiriciler sabit fiyat ve sabit gecikme varsayıyor. EVREN'de ise:

- Fiyat saate göre ×2 değişiyor.
- Gecikme yüke bağlı.
- Günlük kota var.

Bütçe duyarlı mod, yapılandırmayı (yönlendirme eşiği, önbellek eşiği, düşünme ayarı) bu bağlam sinyallerine göre seçecek. Örnek bir karar: "Yoğun saatte ve `glm-5.3` meşgulken eşiği yükselt."

**Çıktı:** Pareto cephesi tek bir eğri olmayacak, bağlama göre değişen bir cephe ailesi olacak.

### Katkı 5: Gerçek ulusal altyapıda karşılaştırma ve EVREN'e entegrasyon

- **Baseline:** EVREN'in kendi `auto` yönlendirmesi (yük temelli), her zaman `glm-5.3`, her zaman ucuz model, RouteLLM tarzı yönlendirici ve `laya`'nın sıfır-atışla zorluk tahmini.
- **Çıktı önerisi:** Geliştirilen yönlendirici, EVREN geçidine "zorluk farkındalıklı auto" olarak önerilecek. SAYZEK açısından somut etki budur.
- **Veri önerisi:** KVKK rızası ve anonimleştirme koşuluyla EVREN'in gerçek Türkçe istek dağılımından örneklem istenmeli. Gerçek tekrar oranları, önbellek isabet oranını gerçekçi raporlamak için literatürde de eksik olan bir veri.

### Katkı 6 (yan katkı): Doğruluk kaybının ayrıştırılması

Toplam doğruluk kaybı şu bileşenlere ayrılacak:

- Önbellek false hit'i
- Yönlendirme hatası (zor sorgunun küçük modele gitmesi)
- Basamaklı çağrıda kaçırılan tırmanma
- Düşünme bütçesinin yetersiz kalması

Ölçüm yöntemi: Her bileşen tek tek kapatılarak (ablasyon) etkisi ayrı ölçülecek.

---

## 3. Önerilen tez cümlesi (taslak)

> Bu çalışma, Türkçe çok adımlı ajan hatlarında sorgu zorluğu, sağlayıcı ön ek önbelleği durumu, dinamik fiyat ve canlı yük sinyallerini birlikte kullanan bir yönlendirme-basamaklama mimarisi ile Türkçe biçimbilim farkındalıklı, doğrulamalı bir anlamsal önbellek önermektedir. Sistem, ulusal EVREN GPU altyapısında gerçek fiyat ve gecikmelerle değerlendirilmekte, doğruluk kaybı önbellek ve yönlendirme bileşenlerine ayrıştırılmaktadır.

## 4. Hemen yapılabilecek ilk deneyler (1–2 hafta)

1. **Şartları onayla, modelleri doğrula.** Kullanım şartları onaylanacak. Sonra `/v1/models` ile güncel fiyat ve yetenek kartları alınacak.
2. **Pilot ölçüm.** 200 Türkçe soru (TurkishMMLU + çevrilmiş TAT-QA) 4 modelde çalıştırılacak. Doğruluk, token sayısı, gecikme ve CR maliyeti ölçülecek. Bu, kolay/zor etiket dağılımının ilk tahminini verir.
3. **Önbellek indirimini ölç.** Aynı ajan senaryosu iki şekilde çalıştırılacak: modeli sabit tutarak ve her adımda model değiştirerek. Yanıttaki önbellekli token alanlarından ön ek önbelleği kaybının maliyeti ölçülecek. Bu, Katkı 1'in ön kanıtı olur.
4. **Biçimbilimsel varyant pilotu.** 50 sorgu × 5 çekim varyantı × 3 zor negatif hazırlanacak. `qwen3-embedding-8b` ile benzerlik dağılımına bakılacak.
