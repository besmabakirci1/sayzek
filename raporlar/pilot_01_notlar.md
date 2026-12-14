# Pilot 01: Gözlemler ve Sonraki Adımlar

**Tarih:** 15 Aralık 2026, 00:12–00:25 TSİ (yoğun saat dışı)
**Toplam harcama:** ≈0,37 CR
**Sayısal sonuçlar:** [`pilot_01_sonuclar.md`](pilot_01_sonuclar.md)

## Ana gözlemler

1. **Düşünme kapalıyken amiral model avantaj sağlamıyor.**
   - `thinking: false` ayarında `glm-5.3` %78 doğruluk verdi.
   - En ucuz model `gemma-4-31b` %82 verdi, `glm-5.3`'ten 15 kat ucuz.
   - Bu soru tipinde (tek adımlı çoktan seçmeli) "hep büyük model" stratejisi hem pahalı hem daha kötü.
   - Literatürdeki "büyük model her zaman daha iyidir" varsayımı bu ayarda geçerli değil. Yönlendirme kararı **model × düşünme modu** uzayında verilmeli.

2. **Kahin yönlendirmenin tavanı çok yüksek.**
   - Her soru, onu doğru cevaplayan en ucuz modele gönderilseydi doğruluk %94'e çıkardı.
   - Maliyet `glm-5.3`'ün %11'inde kalırdı.
   - Modeller birbirini tamamlıyor (ensemble çeşitliliği). Bu, iyi bir yönlendiricinin kazanabileceği bir alan olduğunu gösteriyor.

3. **İnsan zorluğu ile model zorluğu farklı şeyler ölçüyor.**
   - İnsanlar için "zor" olan 68 sorunun 49'unu en ucuz model doğru cevapladı.
   - İnsan zorluk etiketi tek başına iyi bir yönlendirme sinyali değil. Model temelli etiketleme (planlanan D1 yöntemi) gerekli.

4. **Gecikme ile fiyat ayrışıyor.**
   - En ucuz `gemma-4-31b`'nin P95 gecikmesi 27,7 sn, en pahalı `glm-5.3`'ün 5,5 sn.
   - Gecikme modelin anlık yüküne bağlı.
   - Bu, bütçe duyarlı modda canlı yük sinyalinin gerekli olduğunu destekliyor (Katkı 4).

5. **EVREN `auto` sorgu zorluğuna bakmıyor.**
   - 200 isteğin 200'ünü görsel model `qwen3-vl-30b`'ye yönlendirdi. Gerekçe başlığı: `workload:balanced`.
   - En hızlı seçenek oldu (P95 0,7 sn) ama doğruluğu en düşük (%71).
   - Zorluk temelli yönlendirme için doğrudan bir karşılaştırma noktası (baseline).

6. **Ön ek önbelleği modele göre farklı çalışıyor.**
   - `auto` → `qwen3-vl-30b` isteklerinin 199/200'ünde önbellekli token vardı (girdinin ≈%26'sı).
   - Doğrudan çağrılan dört sohbet modelinde ise hiç önbellek isabeti olmadı. Ortak sistem istemi ≈50 token; olası açıklama, bunun önbellek blok eşiğinin altında kalması.
   - **Katkı 1 için önemli:** Önbellek ekonomisi model ve ön ek uzunluğuna göre değişiyor. Bu, ajan senaryosundaki uzun bağlamlarla ölçülmeli.

## Sınırlılıklar

- **Soru tipi:** Yalnızca çoktan seçmeli sorular. Belge soru-cevap, hesaplama ve ajan adımları yok.
- **Düşünme modu:** Kapalıydı. Açık mod denenmedi.
- **Örneklem:** n=200, güven aralıkları geniş. Doğruluk farkları ±5 puan civarında istatistiksel olarak ayırt edilemeyebilir.
- **Ölçüm zamanı:** Gecikme tek bir zaman diliminde ölçüldü (gece, yoğun saat dışı).

## Sonraki deneyler

1. **Düşünme açık.** `glm-5.3` ve `deepseek-v4.1-flash` ile `thinking: true` / `reasoning_effort` denenecek. Zorluk etiketleri ve kahin sonucu değişiyor mu?
2. **Daha zor veri.** TR-Mevzuat-SC (belgeye dayalı) ve çevrilmiş TAT-QA (sayısal) ile tekrar.
3. **Ön ek önbelleği eşiği.** 0,5K–30K token arası farklı ön ek uzunluklarıyla önbellek davranışı ölçülecek. Model değiştirmenin maliyeti de bu deneyde ölçülecek (Katkı 1 ön kanıtı).
4. **Gecikme profili.** Gün içinde farklı saatlerde tekrar ölçüm (yoğun ve yoğun değil).
