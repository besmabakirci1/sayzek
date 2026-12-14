# Terimler Sözlüğü (Türkçe → literatürdeki İngilizce adı)

**Tez:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu



## 1. Yönlendirme ve basamaklı çağrı

| Türkçe | İngilizce (literatür) | Açıklama |
|---|---|---|
| Yönlendirme | **Routing** / **LLM routing** / **model routing** | Sorguyu çalıştırmadan önce hangi modele gideceğine karar verme |
| Yönlendirici | **Router** | Yönlendirme kararını veren modül (sınıflayıcı, bandit vb.) |
| Zorluk temelli yönlendirme | **Difficulty-aware routing** / **query-difficulty-based routing** | |
| Sorgu zorluğu tahmini | **Query difficulty estimation**, **question difficulty estimation (QDE)** | |
| Basamaklı çağrı | **Cascading** / **model cascade** / **LLM cascade** | Ucuz modelden başlayıp gerekirse pahalı modele geçme |
| Tırmanma | **Escalation** | Küçük modelden büyük modele geçiş |
| Erteleme | **Deferral** (*learning to defer*, *deferral rule*) | Kararı daha güçlü modele bırakma |
| Güven eşiği | **Confidence threshold** | |
| Kendi cevabını doğrulama | **Self-verification** | |
| Çekimser kalma | **Abstention** | |
| Seçici tahmin | **Selective prediction** | |
| Model topluluğu | **Ensemble** / **multi-LLM system** | |
| Uzmanlar karışımı | **Mixture of Experts (MoE)** | Model içi yönlendirme; tezdeki model seçiminden farklı bir şey |
| Erken çıkış | **Early exit** | |
| Spekülatif kod çözme | **Speculative decoding** | |
| Tercih verisi | **Preference data** | |
| Kazanma oranı | **Win rate** | |
| Madde Tepki Kuramı | **Item Response Theory (IRT)** | |
| Çok kollu haydut | **Multi-armed bandit** / **contextual bandit** | |

## 2. Anlamsal önbellekleme

| Türkçe | İngilizce (literatür) | Açıklama |
|---|---|---|
| Anlamsal önbellekleme | **Semantic caching** | Anlamca benzer sorguları model çağırmadan yanıtlama |
| Tam eşleşmeli önbellek | **Exact-match cache** | |
| Önbellek isabeti / ıskası | **Cache hit / cache miss** | |
| İsabet oranı | **Hit rate** | |
| Yanlış eşleşme | **False hit** / **false-positive hit** | Benzer görünen ama cevabı farklı olan sorguya önbellekten yanıt verme |
| Kaçırılan isabet | **False miss** / **false negative** | |
| Benzerlik eşiği | **Similarity threshold** | |
| Gömme (vektör) | **Embedding** | |
| Kosinüs benzerliği | **Cosine similarity** | |
| Vektör veritabanı | **Vector database / vector store** | |
| Yaklaşık en yakın komşu araması | **Approximate Nearest Neighbor (ANN) search** | FAISS, HNSW |
| Önbellekten çıkarma politikası | **Eviction policy** (LRU, LFU, TTL) | |
| Önbellek geçersizleştirme | **Cache invalidation** | |
| İstem önbelleği / KV önbelleği | **Prompt caching** / **KV cache** | Model içinde, ön ek düzeyinde yapılır; anlamsal önbellekten farklı bir şey |
| Anlamsal metin benzerliği | **Semantic Textual Similarity (STS)** | |
| Eş anlamlı ifade | **Paraphrase** | |
| Zor negatif örnek | **Hard negative** | |

## 3. Türkçe dil işleme

| Türkçe | İngilizce (literatür) | Açıklama |
|---|---|---|
| Eklemeli dil | **Agglutinative language** | |
| Çekim / çekimlenme | **Inflection** / **inflectional morphology** | |
| Biçimbilimsel çözümleme | **Morphological analysis** | |
| Biçimbilimsel belirsizlik giderme | **Morphological disambiguation** | |
| Kök bulma | **Stemming** | Kural tabanlı ek kesme |
| Sözlük biçimine indirgeme | **Lemmatization** | |
| Normalleştirme | **Normalization** / **canonicalization** | |
| Alt sözcük tokenizasyonu | **Subword tokenization** (BPE, WordPiece) | |
| Aksan geri kazanımı | **Deasciification** / **diacritic restoration** | |

## 4. Değerlendirme ve optimizasyon

| Türkçe | İngilizce (literatür) | Açıklama |
|---|---|---|
| Gecikme | **Latency** | |
| Kuyruk gecikmesi / P95 | **Tail latency**, **P95 / 95th percentile latency** | |
| İlk token süresi | **Time to First Token (TTFT)** | |
| Verim | **Throughput** | |
| Token maliyeti | **Token cost** / **inference cost** | |
| Çıkarım | **Inference** | |
| Maliyet–kalite dengesi | **Cost–quality trade-off** / **cost–accuracy trade-off** | |
| Pareto cephesi | **Pareto frontier / Pareto front** | |
| Bütçe duyarlı / bütçe kısıtlı | **Budget-aware** / **budget-constrained** | |
| Eşik taraması | **Threshold sweep** / **grid search** | |
| Kalibrasyon / beklenen kalibrasyon hatası | **Calibration** / **Expected Calibration Error (ECE)** | |
| Belirsizlik ölçümü | **Uncertainty quantification (UQ)** | |
| Anlamsal entropi | **Semantic entropy** | |
| Öz-tutarlılık | **Self-consistency** | |
| Hakem olarak LLM | **LLM-as-a-judge** | |
| Ablasyon çalışması | **Ablation study** | |
| Hata ayrıştırması | **Error decomposition / error attribution** | |
| Altın etiket / referans cevap | **Gold label / ground truth** | |
| Etiketleyiciler arası uyum | **Inter-annotator agreement** (Cohen's κ) | |
| Veri sızıntısı / kirlenme | **Data contamination** / **test–train overlap** | |
| Dağılım kayması | **Distribution shift** / **out-of-distribution (OOD)** | |

## 5. Ajan hatları ve modeller

| Türkçe | İngilizce (literatür) | Açıklama |
|---|---|---|
| Ajan hattı / ajan iş akışı | **Agentic pipeline / agentic workflow** | |
| Çok adımlı akıl yürütme | **Multi-step reasoning** | |
| Araç kullanımı | **Tool use / function calling** | |
| Erişim destekli üretim | **Retrieval-Augmented Generation (RAG)** | |
| Düşünce zinciri | **Chain-of-Thought (CoT)** | |
| Küçük dil modeli | **Small Language Model (SLM)** | |
| Açık ağırlıklı / açık kaynak model | **Open-weight / open-source model** | |
| Tablo–metin soru-cevap | **Table–text QA / hybrid tabular QA** | |
| Sayısal akıl yürütme | **Numerical reasoning** | |
