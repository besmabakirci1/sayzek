# Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu 

SAYZEK kapsamında yürütülen tez çalışması.

## Amaç

Çok adımlı ajan ve soru-cevap hatlarında her sorguyu en büyük modele göndermek yerine;

- **Yönlendirme (routing):** sorgu/adım zorluğunu tahmin edip uygun boyutta modele göndermek,
- **Basamaklı çağrı (cascading):** küçük modelin güveni eşik altındaysa otomatik olarak büyük modele tırmanmak,
- **Anlamsal önbellekleme (semantic caching):** benzer sorguları model çağrısı yapmadan önbellekten yanıtlamak

yoluyla doğruluk kaybını en aza indirirken gecikme ve token maliyetini düşürmek.

## Kapsam

1. Türkçe verilerle eğitilmiş **zorluk sınıflayıcısı** (kolay: "belgedeki tarih nedir" → küçük açık kaynak model; zor: "iki tabloyu karşılaştırarak yıllık artışı hesapla" → büyük model).
2. Güven eşiğine dayalı **basamaklı mimari**.
3. Soru-yanıt çiftlerini gömme vektörleriyle saklayan **anlamsal önbellek**.
4. Yönlendirme eşiği ve önbellek benzerlik eşiğinin **sistematik taranması**.
5. Metrikler: doğruluk, ortalama ve P95 gecikme, token maliyeti, isabet oranı (hit rate).
6. Türkçe çekim varyantlarının ("dosyayı açar mısın" / "dosyayı açabilir miyim") **kök çözümlemesiyle normalleştirilmesi** ve isabet oranına etkisi.
7. Toplam doğruluk kaybında **önbellek yanlış eşleşmesi (false hit)** ile **yönlendirme hatasının** paylarının ayrı ayrı nicelendirilmesi.
8. Verilen maliyet/gecikme bütçesi altında en yüksek doğruluğu veren yapılandırmayı seçen **bütçe duyarlı mod**.

## Çıktılar

- [ ] Zorluk tahminli yönlendirici modül
- [ ] Anlamsal önbellek bileşeni
- [ ] Maliyet–doğruluk Pareto analizi
- [ ] Yapılandırma öneri raporu

## Dokümanlar

- [Literatür taraması, terimler sözlüğü ve veri seti planı](docs/literatur/literatur_taramasi.md)
- [Literatür boşluğu (research gap) analizi](docs/literatur/literatur_boslugu.md)
- [Pilot deney 01 sonuçları](reports/pilot_01.md) ve [gözlemler](reports/pilot_01_notlar.md)
- [EVREN platformu incelemesi ve özgünlük stratejisi](docs/evren_platformu_ve_ozgunluk.md)
- [EVREN Keşif Merkezi'ndeki uygun veri setleri](docs/evren_veri_setleri.md)

Makale PDF'lerini indirmek için: `python scripts/download_papers.py` (PDF'ler `docs/literatur/makaleler/` altına iner, git'e eklenmez).

## Dizin yapısı

```
src/routing/
  router/          # zorluk sınıflayıcısı ve yönlendirici
  cascade/         # güven eşikli basamaklı çağrı
  cache/           # anlamsal önbellek (embedding + benzerlik araması)
  normalization/   # Türkçe kök çözümleme / normalleştirme
  budget/          # bütçe duyarlı yapılandırma seçimi
configs/           # deney yapılandırmaları (eşikler, modeller)
data/raw/          # ham veri (git'e eklenmez)
data/processed/    # işlenmiş veri (git'e eklenmez)
experiments/       # eşik taramaları ve deney betikleri
notebooks/         # keşif ve analiz defterleri
reports/           # Pareto analizleri, tablolar, rapor
docs/              # literatür taraması, platform notları
scripts/           # yardımcı betikler
tests/
```
