# Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu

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

**Aşama 1: Literatür taraması tamamlandı** (153 makale tarandı, 37'si tam metin okundu, 2025–2026 ön baskıları kontrol edildi).

## Okunacaklar

| Sıra | Doküman | İçerik |
|---|---|---|
| 1 | [Çekirdek makaleler](docs/literatur/1_cekirdek_makaleler.md) | Nokta atışı seçilmiş 35 çalışmanın ayrıntılı özetleri: temel taşlar, yöntemimize en yakın olanlar, 2026 rakipleri |
| 2 | [Literatür boşluğu](docs/literatur/2_literatur_boslugu.md) | Literatürde ne eksik, tezin özgün katkıları neler, hangi iddia ne kadar açık |
