# Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu

<p align="center">
  <img src="gorseller/yonlendirici.svg" alt="Sorular yönlendirici robota gelir: kolaylar civcive (küçük model), zorlar ayıcığa (büyük model) gider, tekrar eden soru önbellek kavanozundan döner" width="760">
</p>

SAYZEK tez projesi.

## Amaç

Çok adımlı LLM ajan hatlarında her adımın zorluğunu tahmin edip kolay adımları küçük açık kaynak modele, zor adımları büyük modele yönlendirmek; tekrar eden Türkçe sorguları anlamsal önbellekle karşılamak. Hedef, doğruluğu koruyarak gecikmeyi (ortalama ve P95) ve token maliyetini düşürmek.

## Kapsam

- Türkçe veriyle zorluk sınıflayıcısı ve zorluk temelli yönlendirici
- Güven eşikli basamaklı çağrı (küçük model emin değilse büyük modele tırmanma)
- Gömme tabanlı, Türkçe biçimbilime duyarlı anlamsal önbellek
- Yönlendirme ve önbellek benzerlik eşiklerinin taranması: doğruluk, ortalama/P95 gecikme, token maliyeti, isabet oranı
- Doğruluk kaybının önbellek yanlış isabeti ve yönlendirme hatası olarak ayrıştırılması
- Bütçe duyarlı mod; maliyet–doğruluk Pareto analizi ve yapılandırma önerisi

## Durum

- **Literatür taraması tamamlandı:** 153 makale tarandı, 37'si tam metin okundu, 2025–2026 ön baskıları kontrol edildi.
- **Pilot deney yapıldı:** EVREN üzerinde 5 model × 200 Türkçe soru.

## Nereden başlamalı?

1. [Çekirdek makaleler](literatur/1_cekirdek_makaleler.md): seçilmiş 35 önemli çalışmanın ayrıntılı özetleri
2. [Literatür boşluğu](literatur/2_literatur_boslugu.md): literatürde ne eksik, tezin özgün katkıları
3. [Tüm makalelerin karşılaştırma tablosu](literatur/4_karsilastirma_tablosu.md)
4. [Pilot deney gözlemleri](raporlar/pilot_01_notlar.md)

## Klasörler

| Klasör | İçerik |
|---|---|
| [`literatur/`](literatur/) | Literatür dokümanları ve makaleler |
| ├ [`1_cekirdek_makaleler.md`](literatur/1_cekirdek_makaleler.md) | Seçilmiş 35 çalışmanın özetleri |
| ├ [`2_literatur_boslugu.md`](literatur/2_literatur_boslugu.md) | Literatür boşluğu analizi |
| ├ [`3_tum_makaleler.md`](literatur/3_tum_makaleler.md) | 153 makalenin tamamı, 8 kategoride tablo |
| ├ [`4_karsilastirma_tablosu.md`](literatur/4_karsilastirma_tablosu.md) | **153 makalenin karşılaştırma tablosu**: ne yapıyor, yöntem, veri/dil ve 8 ölçütte ✅ işaretleri |
| ├ [`terimler_sozlugu.md`](literatur/terimler_sozlugu.md) | Türkçe → İngilizce literatür terimleri |
| ├ [`makaleler_cekirdek/`](literatur/makaleler_cekirdek/) | **Önemli makalelerin PDF'leri (31)**; dosya adları özet dokümanındaki numaralarla aynı (A1, B10 …) |
| └ [`makaleler_tumu/`](literatur/makaleler_tumu/) | 153 makaleden indirilebilen 140 PDF, kategori klasörlerinde |
| [`veri/`](veri/) | Veri setleri |
| ├ [`veri_seti_plani.md`](veri/veri_seti_plani.md) | Toplanacak veri setlerinin planı ve takvimi |
| ├ [`evren_veri_setleri.md`](veri/evren_veri_setleri.md) | EVREN platformunda kullanılabilecek Türkçe veri setleri |
| └ [`acik_veri_setleri.md`](veri/acik_veri_setleri.md) | **GitHub ve Hugging Face'teki açık veri setleri** (51 veri seti + morfoloji araçları; boyut, lisans, etiket kaynağı) |
| [`raporlar/`](raporlar/) | Raporlar |
| ├ [`pilot_01_sonuclar.md`](raporlar/pilot_01_sonuclar.md) | Pilot deneyin sayısal sonuçları |
| ├ [`pilot_01_notlar.md`](raporlar/pilot_01_notlar.md) | Pilot deneyin yorumu ve sonraki adımlar |
| └ [`evren_platformu_ve_ozgunluk.md`](raporlar/evren_platformu_ve_ozgunluk.md) | EVREN platformu incelemesi ve özgünlük tartışması |
