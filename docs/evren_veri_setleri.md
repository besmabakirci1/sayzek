# EVREN Keşif Merkezi: Tez İçin Uygun Veri Setleri

**Tarih:** 15 Aralık 2026

**Kaynak:** EVREN Keşif Merkezi (`/universe`) kataloğu. Platform API'sindeki `GET /universe/search?type=dataset` ucundan alındı.

**Katalogdaki toplam:** 4.636 veri seti.

| Modalite | Sayı |
|---|---|
| Görüntü | 4.375 |
| Tıbbi | 185 |
| Metin (NLP) | 70 |
| Çok modlu | 3 |
| Ses | 3 |

Aşağıdakiler 70 metin veri seti içinden tezle ilgili olanlardır.

> **Not:** Platformda veri seti dışa aktarımı kredi harcıyor. Lisans ve içerik örnekleri indirmeden önce kontrol edilmeli.

## 1. Doğrudan kullanılabilecekler (öncelik sırasıyla)

| Veri seti (slug) | Boyut | İçerik | Tezdeki kullanımı |
|---|---|---|---|
| **TR-Mevzuat-SC** (`tr-mevzuat-sc-turkce-kamu-ihale-mevzuati-soru-cevap-degerlen`) | 21.470 doğrulanmış soru | Türk mevzuatı (kamu ihale ve sözleşme) üzerine soru-cevap | **D1 için ana aday.** Gerçek "belgeye dayalı soru-cevap". Kolay sorular (madde numarası, süre, tarih) ve zor sorular (birden çok maddeyi birleştirme) doğal olarak karışık. |
| **Türkçe Kamu İhale ve Sözleşme Mevzuatı, madde düzeyinde** (`turkce-kamu-ihale-ve-sozlesme-mevzuati-madde-duzeyinde`) | 2.541 madde | 4734, 4735, yönetmelikler, tip şartnameler | Yukarıdaki soru-cevap setinin **belge derlemi**. Bu ikisiyle Türkçe bir RAG ve ajan hattı kurulabilir: ara → maddeyi oku → karşılaştır → cevapla. Tezin "çok adımlı ajan" kısmı gerçek bir göreve oturur. |
| **TR-CBS-Komut** (`tr-cbs-komut-turkce-cbs-komut-anlama-degerlendirme-seti`) | 11.713 istek | Belediye CBS uygulamaları için Türkçe doğal dil istekleri ve altın JSON komutları | **D2 (anlamsal önbellek) için ideal.** Aynı komutun çok sayıda çekim ve yeniden ifade varyantı bulunması bekleniyor ("katmanı açar mısın" / "katmanı aç"). Ayrıca araç çağırma (tool-call) tipi ajan adımı. Altın JSON sayesinde false hit otomatik ölçülebilir. |
| **Türkçe Talimat Külliyatı** (`türkçe-talimat-külliyatı`) | 373.387 talimat-cevap | Genel Türkçe talimatlar | **D3 iş yükü izi.** Gerçekçi ve çeşitli bir sorgu dağılımı sağlar. Ayrıca zorluk sınıflayıcısını farklı türde sorgulara genelleştirmek için kullanılır. |
| **TurkMorfBench** (`turkmorfbench-türkçe-morfoloji-kıyası`) | 466.517 madde, 14 kova | Dil modelleri için Türkçe morfoloji kıyas veri seti | Normalleştirme ve kök çözümleme bileşeninin doğruluğunu ölçmek için. |

## 2. Yardımcı / ikincil

| Veri seti | Boyut | Not |
|---|---|---|
| Havacılık ve Savunma Soru-Cevap (birçok sürüm) | 100 – 10.000 | Yerel `gpt-oss-120b` ile **sentetik üretilmiş**. Sürümler arasında büyük olasılıkla tekrar ya da benzer sorular var. Bu yüzden *doğal önbellek isabeti* testi için ilginç. Kalite riski var, yalnız yardımcı olarak kullanılmalı. |
| Türkçe Açık Külliyat (Vikipedi, Vikikitap, Vikikaynak; CC BY-SA 4.0) | 502 bin belge / 3,7 milyon paragraf | Genel RAG derlemi. Sentetik soru üretimi için kaynak metin. |
| Common Voice Türkçe Cümleleri (CC0) | 28.671 cümle | Kısa ve doğal Türkçe cümleler. Gömme ve normalleştirme denemeleri için. |
| Türkçe Havacılık ve Savunma Terimleri / Kısaltmaları | 1.000 / 363 | Alan terimi normalleştirme (kısaltma ↔ açılım eşleşmesi). |

## 3. Tez tasarımına etkisi

Bu kataloğa göre veri seti planı (`docs/literatur/literatur_taramasi.md`, bölüm 3) şöyle güncellenebilir:

- **D1 (zorluk):** TurkishMMLU (insan zorluk etiketli, pilot) + **TR-Mevzuat-SC** (belgeye dayalı soru-cevap) + çevrilmiş TAT-QA (tablo ve sayısal sorular).
- **Ajan hattı:** Mevzuat derlemi üzerinde RAG ajanı. Adım tipleri: arama, madde okuma, karşılaştırma, hesaplama.
- **D2 (önbellek):** **TR-CBS-Komut** varyantları + kural tabanlı çekim varyantları + zor negatifler.
- **D3 (iş yükü):** Türkçe Talimat Külliyatı'ndan Zipf dağılımlı akış.

Bir avantaj daha var: bu veri setleri EVREN ekosisteminden geliyor, bu da SAYZEK açısından "platformun kendi verisiyle değerlendirme" anlamına geliyor. Veri seti sahipleriyle (ör. TR-Mevzuat-SC ve TR-CBS-Komut'un sahibi) iletişim kurmak da faydalı olabilir.

## 4. Yapılacaklar

- [ ] Her adayın lisansını ve örnek kayıtlarını kontrol etmek (detay sayfası veya API).
- [ ] Dışa aktarım kredi maliyetini öğrenmek.
- [ ] TR-CBS-Komut'ta aynı altın komuta karşılık gelen istek kümelerini çıkarmak. Bu, önbellek için doğal pozitif çiftleri verir.
