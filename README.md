<h1 align="center">Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu</h1>

<p align="center"><b>SAYZEK tez projesi</b> · 2026–2027</p>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="gorseller/piksel_ordek_koyu.svg">
  <img src="gorseller/piksel_ordek_acik.svg" alt="Pikseller tek tek yığılarak suda yüzen SAYZEK ördeğini oluşturur, ördek vak der; ardından sistem bileşenleri sırayla hazır olur" width="100%">
</picture>
</p>

## Amaç

Çok adımlı LLM ajan hatlarında her adımın zorluğunu tahmin edip kolay adımları küçük açık kaynak modele, zor adımları büyük modele yönlendirmek; tekrar eden Türkçe sorguları anlamsal önbellekle karşılamak. Hedef, doğruluğu koruyarak gecikmeyi (ortalama ve P95) ve token maliyetini düşürmek.

## Sistem

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="gorseller/sistem_akisi_koyu.svg">
  <img src="gorseller/sistem_akisi_acik.svg" alt="Sistem akışı: sorgu önce anlamsal önbelleğe bakar; ıskada zorluk sınıflayıcısı kolay adımı küçük modele, zor adımı büyük modele yollar; küçük model emin değilse büyük modele tırmanılır" width="100%">
</picture>
</p>

## Kapsam

- Türkçe veriyle zorluk sınıflayıcısı ve zorluk temelli yönlendirici
- Güven eşikli basamaklı çağrı (küçük model emin değilse büyük modele tırmanma)
- Gömme tabanlı, Türkçe biçimbilime duyarlı anlamsal önbellek
- Yönlendirme ve önbellek benzerlik eşiklerinin taranması: doğruluk, ortalama/P95 gecikme, token maliyeti, isabet oranı
- Doğruluk kaybının önbellek yanlış isabeti ve yönlendirme hatası olarak ayrıştırılması
- Bütçe duyarlı mod; maliyet–doğruluk Pareto analizi ve yapılandırma önerisi

## Durum

| Aşama | Durum |
|---|---|
| Literatür taraması | ✅ 153 makale tarandı, 37'si tam metin okundu, 2025–2026 ön baskıları kontrol edildi |
| Literatür boşluğu | ✅ Özgün katkılar belirlendi |
| Veri seti taraması | ✅ EVREN ve GitHub/Hugging Face'te 51+ veri seti incelendi |
| Pilot deney | ✅ EVREN üzerinde 5 model × 200 Türkçe soru |
| Önbellek pilotu | ✅ 4 gömme modeli (Bilge-embedding-1B dahil) × 5 normalizasyon, 1351 Türkçe sorgu ([sonuçlar](experiments/cache_01/sonuclar.md)) |
| Veri seti toplama | ⏳ Sırada |

## Nereden başlamalı?

1. [Çekirdek makaleler](literatur/1_cekirdek_makaleler.md): seçilmiş 35 önemli çalışmanın ayrıntılı özetleri
2. [Literatür boşluğu](literatur/2_literatur_boslugu.md): literatürde ne eksik, tezin özgün katkıları
3. [Tüm makalelerin karşılaştırma tablosu](literatur/4_karsilastirma_tablosu.md)
4. [Pilot deney gözlemleri](raporlar/pilot_01_notlar.md)
5. [Makale seçimlerinin değerlendirmesi](literatur/5_secim_degerlendirmesi.md)
6. [Fikri genişletme: literatür haritası ve önerilen katkılar](literatur/6_fikri_genisletme.md)

## Klasörler

**[`literatur/`](literatur/)**: literatür dokümanları ve makaleler

| Dosya | İçerik |
|---|---|
| [`1_cekirdek_makaleler.md`](literatur/1_cekirdek_makaleler.md) | Seçilmiş 35 çalışmanın ayrıntılı özetleri |
| [`2_literatur_boslugu.md`](literatur/2_literatur_boslugu.md) | Literatür boşluğu analizi |
| [`3_tum_makaleler.md`](literatur/3_tum_makaleler.md) | 153 makalenin tamamı, 8 kategoride |
| [`4_karsilastirma_tablosu.md`](literatur/4_karsilastirma_tablosu.md) | 153 makalenin 8 ölçütte karşılaştırması |
| [`5_secim_degerlendirmesi.md`](literatur/5_secim_degerlendirmesi.md) | Makale seçimlerinin değerlendirmesi |
| [`6_fikri_genisletme.md`](literatur/6_fikri_genisletme.md) | 2025–2026 literatür haritası, önerilen katkılar (K1–K6) ve takvim |
| [`terimler_sozlugu.md`](literatur/terimler_sozlugu.md) | Türkçe → İngilizce literatür terimleri |
| [`makaleler_cekirdek/`](literatur/makaleler_cekirdek/) | Önemli makalelerin PDF'leri (31); adlar özetlerdeki numaralarla aynı (A1, B10 …) |
| [`makaleler_tumu/`](literatur/makaleler_tumu/) | İndirilebilen 140 PDF, kategori klasörlerinde |

**[`veri/`](veri/)**: veri setleri

| Dosya | İçerik |
|---|---|
| [`veri_seti_plani.md`](veri/veri_seti_plani.md) | Toplanacak veri setlerinin planı ve takvimi |
| [`evren_veri_setleri.md`](veri/evren_veri_setleri.md) | EVREN platformunda kullanılabilecek Türkçe veri setleri |
| [`acik_veri_setleri.md`](veri/acik_veri_setleri.md) | GitHub ve Hugging Face'teki açık veri setleri (boyut, lisans, etiket kaynağı) |

**[`raporlar/`](raporlar/)**: raporlar

| Dosya | İçerik |
|---|---|
| [`pilot_01_sonuclar.md`](raporlar/pilot_01_sonuclar.md) | Pilot deneyin sayısal sonuçları |
| [`pilot_01_notlar.md`](raporlar/pilot_01_notlar.md) | Pilot deneyin yorumu ve sonraki adımlar |
| [`evren_platformu_ve_ozgunluk.md`](raporlar/evren_platformu_ve_ozgunluk.md) | EVREN platformu incelemesi ve özgünlük tartışması |

**Deneyleri çalıştırmak için:** Python 3.14 ve `pip install torch sentence-transformers snowballstemmer numpy huggingface_hub`. EVREN anahtarları ve `HF_TOKEN` repoda olmayan `.env` dosyasında tutulur; Bilge-embedding-1B için Hugging Face'te lisans onayı gerekir.

---

Önbellek deneylerinde [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) kullanıldı. Built with Bilge — [lisans](https://bilge.gov.tr/license).
