# Literatür Taraması ve Veri Seti Toplama Planı

**Tez:** Çok Modelli Ajan Hatlarında Zorluk Temelli Yönlendirme (Routing) ve Anlamsal Önbellekleme ile Gecikme-Maliyet Optimizasyonu
**Tarih:** 14 Aralık 2026

Bu dosya üç bölümden oluşur:

1. **Terimler sözlüğü:** Tezde geçen kavramların Türkçe karşılıkları ve literatürde kullanılan İngilizce adları.
2. **Literatür taraması:** 153 makale, 8 konu başlığı altında. Her başlıkta makaleler atıf sayısına göre sıralı.
3. **Veri seti toplama planı.**

PDF'ler bu dosyanın yanındaki [`makaleler/`](makaleler/) klasöründe konu başlıklarına göre duruyor. Makalelerin bilgileri [`papers.json`](papers.json) dosyasında. PDF'leri yeniden indirmek için `python scripts/download_papers.py` komutunu çalıştır.

---

## 1. Terimler sözlüğü (Türkçe → literatürdeki İngilizce adı)

### 1.1 Yönlendirme ve basamaklı çağrı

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

### 1.2 Anlamsal önbellekleme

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

### 1.3 Türkçe dil işleme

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

### 1.4 Değerlendirme ve optimizasyon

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

### 1.5 Ajan hatları ve modeller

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

---

## 2. Literatür taraması

**Yöntem:**

- **Kaynak:** [OpenAlex](https://openalex.org), açık akademik veri tabanı.
- **Arama:** 8 konu başlığında ~70 İngilizce sorgu çalıştırıldı, ≈1000 aday makale incelendi.
- **Seçim ölçütleri:**
  - Tezle doğrudan ilgili olması.
  - Atıf sayısı.
  - Temel (seminal) makale olması.
  - 2025–2026 yayınları için güncellik.
- **Türkçe çalışmalar:** Atıf sayıları doğal olarak düşük kalıyor. Bu yüzden sadece ilgisine bakılarak seçildi.
- **Atıf sayıları:** OpenAlex'ten 14 Aralık 2026'da alındı. Google Scholar sayılarından farklı olabilir; genelde daha düşüktür.

**PDF sütunu:**

- **dosya adı:** PDF indirildi.
- **link:** Makale ücretli ya da otomatik indirilemedi; elle indirilmeli.

### 2.0 İlk okunacak 15 makale (önerilen sıra)

1. FrugalGPT (Chen vd., 2023/24): LLM basamaklı çağrısının temeli.
2. Hybrid LLM (Ding vd., ICLR 2024): Zorluk temelli küçük/büyük model yönlendirmesi.
3. RouteLLM (Ong vd., ICLR 2025): Yönlendirici eğitimi, eşik taraması, açık kaynak kod.
4. A Unified Approach to Routing and Cascading (Dekoninck vd., 2025): Yönlendirme ve basamaklı çağrıyı birlikte ele alır.
5. AutoMix (Aggarwal vd., NeurIPS 2024): Küçük modelin kendini doğrulaması ve tırmanma.
6. RouterBench (Hu vd., 2024): Değerlendirme çerçevesi ve maliyet–kalite eğrileri.
7. GPTCache (NLP-OSS 2023): Anlamsal önbellek mimarisi.
8. MeanCache (Gill vd., 2025): Önbellekte yanlış eşleşme (false hit) ve gömme ince ayarı.
9. Domain-specific embeddings for semantic caching (Gill vd., 2025): Sentetik veriyle önbellek eğitimi.
10. When Does Confidence-Based Cascade Deferral Suffice? (Jitkrittum vd., NeurIPS 2023)
11. On Calibration of Modern Neural Networks (Guo vd., 2017): Güven eşiği ve kalibrasyon.
12. Language Models (Mostly) Know What They Know (Kadavath vd., 2022)
13. Doing More with Less: A Survey on Routing Strategies (2025/26): İlgili çalışmalar bölümünün iskeleti.
14. TurkishMMLU (Yüksel vd., 2024) ve Information Retrieval on Turkish Texts (Can vd., 2008)
15. Multilingual E5 ve BGE-M3: Türkçe destekli gömme modelleri.

### 2.1 Literatürdeki boşluklar ve tezin katkısı

| Boşluk | Literatürde durum | Tezin katkısı |
|---|---|---|
| Türkçe | Yönlendirme ve önbellek çalışmalarının neredeyse tamamı İngilizce. Türkçe yönlendirme ya da anlamsal önbellek çalışması bulunamadı. | Türkçe verilerle eğitilmiş zorluk sınıflayıcısı ve önbellek |
| Biçimbilim (morfoloji) | Önbellek çalışmaları gömme benzerliğine dayanıyor. Eklemeli dillerde çekim varyantlarının isabet oranına etkisi incelenmemiş. | Kök çözümlemeli normalleştirmenin isabet oranına ve false hit oranına etkisi |
| Hata ayrıştırması | Çalışmalar toplam doğruluğu raporluyor. Önbellek false hit'i ile yönlendirme hatasının katkısı ayrı ayrı ölçülmüyor. | Doğruluk kaybının bu iki kaynağa ayrıştırılması |
| Ajan adımı düzeyi | Yönlendirme çoğunlukla tek sorgu düzeyinde yapılıyor. Çok adımlı ajan hattında adım bazında yönlendirme yeni bir alan (2026'da birkaç ön baskı var). | Adım tipine göre zorluk tahmini |
| Yönlendirme + önbellek birlikte | Yönlendirme, basamaklı çağrı ve önbellek ayrı ayrı çalışılmış. Üçünün aynı hatta birlikte ayarlanması ve bütçe altında otomatik seçimi nadir. | Bütçe duyarlı birleşik yapılandırma seçimi ve Pareto analizi |


> **Özet:** Toplam 153 makale; 140 tanesinin PDF'i `makaleler/` klasörüne indirildi, kalan 13 tanesi için link verildi.

### 2.2 Yönlendirme (LLM Routing)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 1 | [RouteLLM: Learning to Route LLMs with Preference Data](https://doi.org/10.48550/arxiv.2406.18665) | Ong vd. | 2025 | International Conference on Learning Rep | 986 | İnsan tercih verisinden (Chatbot Arena) güçlü/zayıf model yönlendiricisi eğitir; maliyet eşiği taraması ve açık kaynak kodu var. | [📄](makaleler/01_yonlendirme_routing/2025_Ong_RouteLLM_Learning_to_Route_LLMs_with_Preference_Data.pdf) |
| 2 | [Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing](https://doi.org/10.48550/arxiv.2404.14618) | Ding vd. | 2024 | International Conference on Learning Rep | 724 | Küçük/büyük model arasında sorgu zorluğuna göre yönlendirme; kalite eşiğiyle maliyet-kalite dengesi ayarlanır. Tezin doğrudan referansı. | [📄](makaleler/01_yonlendirme_routing/2024_Ding_Hybrid_LLM_Cost_Efficient_and_Quality_Aware_Query_Routing.pdf) |
| 3 | [RouterBench: A Benchmark for Multi-LLM Routing System](https://doi.org/10.48550/arxiv.2403.12031) | Hu vd. | 2024 | arXiv | 451 | Çok-modelli yönlendirme için 405k+ çıkarım sonucunu içeren benchmark; maliyet–kalite eğrisi değerlendirme çerçevesi. | [📄](makaleler/01_yonlendirme_routing/2024_Hu_RouterBench_A_Benchmark_for_Multi_LLM_Routing_System.pdf) |
| 4 | [Routing to the Expert: Efficient Reward-guided Ensemble of Large Language Models](https://doi.org/10.18653/v1/2024.naacl-long.109) | Lu vd. | 2024 | Conference of the North American Chapter | 309 | Ödül modeliyle eğitilmiş yönlendirici (Zooter) ile uzman model topluluğuna yönlendirme. | [📄](makaleler/01_yonlendirme_routing/2024_Lu_Routing_to_the_Expert_Efficient_Reward_guided_Ensemble_of_Large_Langua.pdf) |
| 5 | [Large Language Model Routing with Benchmark Datasets](https://doi.org/10.48550/arxiv.2309.15789) | Shnitzer vd. | 2023 | arXiv | 254 | Benchmark sonuçlarından model başına doğruluk tahmin eden ilk yönlendirme çalışmalarından; yönlendiriciyi ikili sınıflayıcılarla kurar. | [📄](makaleler/01_yonlendirme_routing/2023_Shnitzer_Large_Language_Model_Routing_with_Benchmark_Datasets.pdf) |
| 6 | [GraphRouter: A Graph-based Router for LLM Selections](https://doi.org/10.48550/arxiv.2410.03834) | Tao vd. | 2025 | International Conference on Learning Rep | 218 | Sorgu–görev–model ilişkisini graf olarak modelleyen yönlendirici. | [📄](makaleler/01_yonlendirme_routing/2025_Tao_GraphRouter_A_Graph_based_Router_for_LLM_Selections.pdf) |
| 7 | [Harnessing Multiple Large Language Models: A Survey on LLM Ensemble](https://doi.org/10.24963/ijcai.2026/867) | Chen vd. | 2026 | International Joint Conference on Artifi | 169 | LLM topluluğu (ensemble) yöntemlerinin taraması; yönlendirme ve basamaklı çağrıyı sınıflandırır. | [📄](makaleler/01_yonlendirme_routing/2026_Chen_Harnessing_Multiple_Large_Language_Models_A_Survey_on_LLM_Ensemble.pdf) |
| 8 | [Universal Model Routing for Efficient LLM Inference](https://doi.org/10.48550/arxiv.2502.08773) | Jitkrittum vd. | 2026 | International Conference on Learning Rep | 150 | Görülmemiş (yeni eklenen) modellere de genelleşen yönlendirme; model temsilini öğrenir. | [📄](makaleler/01_yonlendirme_routing/2026_Jitkrittum_Universal_Model_Routing_for_Efficient_LLM_Inference.pdf) |
| 9 | [MixLLM: Dynamic Routing in Mixed Large Language Models](https://doi.org/10.18653/v1/2025.naacl-long.545) | Wang vd. | 2025 | Conference of the North American Chapter | 137 | Kontekstüel bandit ile dinamik yönlendirme; gecikme kısıtları ve yeni modellere uyum. | [📄](makaleler/01_yonlendirme_routing/2025_Wang_MixLLM_Dynamic_Routing_in_Mixed_Large_Language_Models.pdf) |
| 10 | [Merge, Ensemble, and Cooperate! A Survey on Collaborative Strategies in the Era of Large Language Models](https://doi.org/10.48550/arxiv.2407.06089) | Lu vd. | 2024 | arXiv | 137 | LLM'lerin birleştirme, topluluk ve işbirliği stratejileri taraması. | [📄](makaleler/01_yonlendirme_routing/2024_Lu_Merge_Ensemble_and_Cooperate_A_Survey_on_Collaborative_Strategies_in_t.pdf) |
| 11 | [BEST-Route: Adaptive LLM Routing with Test-Time Optimal Compute](https://doi.org/10.48550/arxiv.2506.22716) | Ding vd. | 2025 | International Conference on Machine Lear | 111 | Yönlendirmeyi test-zamanı hesaplama (kaç örnek üretileceği) ile birleştirir. | [📄](makaleler/01_yonlendirme_routing/2025_Ding_BEST_Route_Adaptive_LLM_Routing_with_Test_Time_Optimal_Compute.pdf) |
| 12 | [TensorOpera Router: A Multi-Model Router for Efficient LLM Inference](https://doi.org/10.18653/v1/2024.emnlp-industry.34) | Stripelis vd. | 2024 | Conference on Empirical Methods in Natur | 107 | Gerçek dünya çok-modelli yönlendirici; maliyet/gecikme ölçümleriyle pratik sistem örneği. | [📄](makaleler/01_yonlendirme_routing/2024_Stripelis_TensorOpera_Router_A_Multi_Model_Router_for_Efficient_LLM_Inference.pdf) |
| 13 | [IRT-Router: Effective and Interpretable Multi-LLM Routing via Item Response Theory](https://doi.org/10.18653/v1/2025.acl-long.761) | Song vd. | 2025 | Proceedings of the conference - Associat | 97 | Madde Tepki Kuramı (IRT) ile sorgu zorluğu ve model yeteneği ayrıştırılır; zorluk tahmini için yorumlanabilir yaklaşım. | [📄](makaleler/01_yonlendirme_routing/2025_Song_IRT_Router_Effective_and_Interpretable_Multi_LLM_Routing_via_Item_Resp.pdf) |
| 14 | [CARROT: A Cost Aware Rate Optimal Router](https://doi.org/10.48550/arxiv.2502.03261) | Somerstep vd. | 2025 | arXiv | 70 | Maliyet farkındalıklı, kuramsal olarak oran-optimal yönlendirici. | [📄](makaleler/01_yonlendirme_routing/2025_Somerstep_CARROT_A_Cost_Aware_Rate_Optimal_Router.pdf) |
| 15 | [MetaLLM: A High-performant and Cost-efficient Dynamic Framework for Wrapping LLMs](https://doi.org/10.48550/arxiv.2407.10834) | Nguyen vd. | 2024 | arXiv | 63 | Sorgu başına en ucuz doğru modeli seçen çok-kollu haydut (bandit) çerçevesi. | [📄](makaleler/01_yonlendirme_routing/2024_Nguyen_MetaLLM_A_High_performant_and_Cost_efficient_Dynamic_Framework_for_Wra.pdf) |
| 16 | [RouterEval: A Comprehensive Benchmark for Routing LLMs to Explore Model-level Scaling Up in LLMs](https://doi.org/10.48550/arxiv.2503.10657) | Huang vd. | 2025 | arXiv | 61 | Yönlendiriciler için kapsamlı değerlendirme; model düzeyinde ölçeklenme gözlemleri. | [📄](makaleler/01_yonlendirme_routing/2025_Huang_RouterEval_A_Comprehensive_Benchmark_for_Routing_LLMs_to_Explore_Model.pdf) |
| 17 | [Doing More with Less: A Survey on Routing Strategies for Resource Optimisation in Large Language Model-Based Systems](https://doi.org/10.1613/jair.1.19801) | Varangot‐Reille vd. | 2026 | Journal of Artificial Intelligence Resea | 61 | Kaynak optimizasyonu için yönlendirme stratejileri taraması (survey). Literatür bölümü için temel. | [📄](makaleler/01_yonlendirme_routing/2026_VarangotReille_Doing_More_with_Less_A_Survey_on_Routing_Strategies_for_Resource_Optim.pdf) |
| 18 | [Tryage: Real-time, intelligent Routing of User Prompts to Large Language Models](https://doi.org/10.48550/arxiv.2308.11601) | Hari vd. | 2023 | arXiv | 59 | Kullanıcı istemlerini kısıtlara göre uzman modellere yönlendiren erken bir sistem. | [📄](makaleler/01_yonlendirme_routing/2023_Hari_Tryage_Real_time_intelligent_Routing_of_User_Prompts_to_Large_Language.pdf) |
| 19 | [LLM Bandit: Cost-Efficient LLM Generation via Preference-Conditioned Dynamic Routing](https://doi.org/10.48550/arxiv.2502.02743) | Li | 2025 | arXiv | 48 | Tercih koşullu (maliyet/kalite ağırlığı) dinamik yönlendirme; bütçe parametresiyle çalışma noktası seçimi. | [📄](makaleler/01_yonlendirme_routing/2025_Li_LLM_Bandit_Cost_Efficient_LLM_Generation_via_Preference_Conditioned_Dy.pdf) |
| 20 | [OrchestraLLM: Efficient Orchestration of Language Models for Dialogue State Tracking](https://doi.org/10.18653/v1/2024.naacl-long.79) | Lee vd. | 2024 | Conference of the North American Chapter | 46 | Diyalog durum takibinde küçük/büyük model orkestrasyonu; benzer örnek havuzuna dayalı yönlendirme. | [📄](makaleler/01_yonlendirme_routing/2024_Lee_OrchestraLLM_Efficient_Orchestration_of_Language_Models_for_Dialogue_S.pdf) |
| 21 | [ThriftLLM: On Cost-Effective Selection of Large Language Models for Classification Queries](https://doi.org/10.14778/3749646.3749702) | Huang vd. | 2025 | Proceedings of the VLDB Endowment | 45 | Sınıflandırma sorguları için bütçe altında model kümesi seçimi. | [📄](makaleler/01_yonlendirme_routing/2025_Huang_ThriftLLM_On_Cost_Effective_Selection_of_Large_Language_Models_for_Cla.pdf) |
| 22 | [Optimising Calls to Large Language Models with Uncertainty-Based Two-Tier Selection](https://doi.org/10.48550/arxiv.2405.02134) | Ramírez vd. | 2024 | Edinburgh Research Explorer (University  | 41 | Belirsizliğe dayalı iki katmanlı model seçimi; basit güven sinyalinin etkinliği. | [📄](makaleler/01_yonlendirme_routing/2024_Ramirez_Optimising_Calls_to_Large_Language_Models_with_Uncertainty_Based_Two_T.pdf) |
| 23 | [Cost-Aware Contrastive Routing for LLMs](https://doi.org/10.52202/085713-5202) | Shirkavand vd. | 2025 | neural information processing systems | 34 | Karşıtlık (contrastive) öğrenmeyle sorgu–model gömmeleri; maliyet farkındalıklı yönlendirme. | [📄](makaleler/01_yonlendirme_routing/2025_Shirkavand_Cost_Aware_Contrastive_Routing_for_LLMs.pdf) |
| 24 | [Cost-efficient Knowledge-based Question Answering with Large Language Models](https://doi.org/10.52202/079017-3660) | Dong vd. | 2024 | neural information processing systems | 26 | Bilgi tabanlı soru-cevapta maliyet-etkin model seçimi. | [📄](makaleler/01_yonlendirme_routing/2024_Dong_Cost_efficient_Knowledge_based_Question_Answering_with_Large_Language_.pdf) |
| 25 | [A Systematic Survey of Large Language Model Routing](https://doi.org/10.18653/2026.findings-emnlp.2072) | Jiangeng vd. | 2026 | Findings of the Association for Computat | 4 | LLM yönlendirme üzerine güncel sistematik tarama (EMNLP 2026 Findings). | [📄](makaleler/01_yonlendirme_routing/2026_Jiangeng_A_Systematic_Survey_of_Large_Language_Model_Routing.pdf) |

### 2.3 Basamaklı Çağrı, Erteleme ve Verimli Çıkarım (Cascading, Learning to Defer, Efficient Inference)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 26 | [Rapid object detection using a boosted cascade of simple features](https://doi.org/10.1109/cvpr.2001.990517) | Viola vd. | 2005 | IEEE Computer Society Conference on Comp | 16.426 | Viola-Jones: 'basamaklı sınıflayıcı' fikrinin klasik kaynağı (kolay örnekleri erken ele). | [link](https://doi.org/10.1109/cvpr.2001.990517) |
| 27 | [Fast Inference from Transformers via Speculative Decoding](https://doi.org/10.48550/arxiv.2211.17192) | Leviathan vd. | 2023 | International Conference on Machine Lear | 2.470 | Spekülatif kod çözme: küçük taslak model + büyük doğrulayıcı ile gecikme azaltma. | [📄](makaleler/02_basamakli_cagri_cascading/2023_Leviathan_Fast_Inference_from_Transformers_via_Speculative_Decoding.pdf) |
| 28 | [FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance](https://doi.org/10.48550/arxiv.2305.05176) | Chen vd. | 2024 | Transactions on machine learning researc | 1.730 | LLM basamaklı çağrısının (cascade) temel makalesi: ucuz modelden başla, puanlayıcı yetersiz derse pahalıya tırman. Tezin çekirdek referansı. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Chen_FrugalGPT_How_to_Use_Large_Language_Models_While_Reducing_Cost_and_Imp.pdf) |
| 29 | [LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models](https://doi.org/10.18653/v1/2023.emnlp-main.825) | Jiang vd. | 2023 | Conference on Empirical Methods in Natur | 1.158 | İstem sıkıştırma ile token maliyeti ve gecikmeyi azaltma (tamamlayıcı teknik). | [📄](makaleler/02_basamakli_cagri_cascading/2023_Jiang_LLMLingua_Compressing_Prompts_for_Accelerated_Inference_of_Large_Langu.pdf) |
| 30 | [DeeBERT: Dynamic Early Exiting for Accelerating BERT Inference](https://doi.org/10.18653/v1/2020.acl-main.204) | Xin vd. | 2020 | Proceedings of the conference - Associat | 745 | Transformer'da dinamik erken çıkış; kolay girdilerde hesaplama azaltma. | [📄](makaleler/02_basamakli_cagri_cascading/2020_Xin_DeeBERT_Dynamic_Early_Exiting_for_Accelerating_BERT_Inference.pdf) |
| 31 | [Consistent Estimators for Learning to Defer to an Expert](https://doi.org/10.48550/arxiv.2006.01862) | Mozannar vd. | 2020 | International Conference on Machine Lear | 580 | Uzmana erteleme öğrenimi (learning to defer) için tutarlı kayıp fonksiyonları. | [📄](makaleler/02_basamakli_cagri_cascading/2020_Mozannar_Consistent_Estimators_for_Learning_to_Defer_to_an_Expert.pdf) |
| 32 | [LayerSkip: Enabling Early Exit Inference and Self-Speculative Decoding](https://doi.org/10.18653/v1/2024.acl-long.681) | Elhoushi vd. | 2024 | Proceedings of the conference - Associat | 529 | Erken çıkış ve kendi-kendine spekülatif kod çözme. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Elhoushi_LayerSkip_Enabling_Early_Exit_Inference_and_Self_Speculative_Decoding.pdf) |
| 33 | [BERT Loses Patience: Fast and Robust Inference with Early Exit](https://doi.org/10.48550/arxiv.2006.04152) | Zhou vd. | 2020 | neural information processing systems | 484 | Sabır tabanlı erken çıkış (PABEE). | [📄](makaleler/02_basamakli_cagri_cascading/2020_Zhou_BERT_Loses_Patience_Fast_and_Robust_Inference_with_Early_Exit.pdf) |
| 34 | [Predict Responsibly: Improving Fairness and Accuracy by Learning to Defer](https://doi.org/10.48550/arxiv.1711.06664) | Madras vd. | 2018 | neural information processing systems | 446 | Learning to defer kavramını tanıtan temel makale. | [📄](makaleler/02_basamakli_cagri_cascading/2018_Madras_Predict_Responsibly_Improving_Fairness_and_Accuracy_by_Learning_to_Def.pdf) |
| 35 | [AutoMix: Automatically Mixing Language Models](https://doi.org/10.52202/079017-4164) | Aggarwal vd. | 2024 | neural information processing systems | 330 | Küçük modelin kendi cevabını doğrulaması (self-verification) ve POMDP tabanlı tırmanma. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Aggarwal_AutoMix_Automatically_Mixing_Language_Models.pdf) |
| 36 | [Speculative Decoding with Big Little Decoder](https://doi.org/10.52202/075280-1705) | Kim vd. | 2023 | neural information processing systems | 254 | Büyük-küçük model iş bölümüyle hızlı kod çözme. | [📄](makaleler/02_basamakli_cagri_cascading/2023_Kim_Speculative_Decoding_with_Big_Little_Decoder.pdf) |
| 37 | [Language Model Cascades: Token-level uncertainty and beyond](https://doi.org/10.48550/arxiv.2404.10136) | Neha vd. | 2024 | International Conference on Learning Rep | 183 | Token düzeyinde belirsizlikle erteleme (deferral) kuralı öğrenimi. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Neha_Language_Model_Cascades_Token_level_uncertainty_and_beyond.pdf) |
| 38 | [Language Model Cascades](https://doi.org/10.48550/arxiv.2207.10342) | Dohan vd. | 2022 | arXiv | 181 | LM basamaklarını olasılıksal program olarak formüle eder (kavramsal çerçeve). | [📄](makaleler/02_basamakli_cagri_cascading/2022_Dohan_Language_Model_Cascades.pdf) |
| 39 | [Large Language Model Cascades with Mixture of Thoughts Representations for Cost-efficient Reasoning](https://doi.org/10.48550/arxiv.2310.03094) | Yue vd. | 2024 | International Conference on Learning Rep | 158 | Cevap tutarlılığı (CoT ve PoT karışımı) ile tırmanma kararı; ek eğitim gerektirmez. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Yue_Large_Language_Model_Cascades_with_Mixture_of_Thoughts_Representations.pdf) |
| 40 | [A Unified Approach to Routing and Cascading for LLMs](https://doi.org/10.48550/arxiv.2410.10347) | Dekoninck vd. | 2025 | International Conference on Machine Lear | 148 | Yönlendirme ve basamaklı çağrıyı tek çerçevede birleştiren 'cascade routing'; kuramsal optimal strateji. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Dekoninck_A_Unified_Approach_to_Routing_and_Cascading_for_LLMs.pdf) |
| 41 | [Cascade Speculative Drafting for Even Faster LLM Inference](https://doi.org/10.52202/079017-2738) | Chen vd. | 2024 | neural information processing systems | 122 | Basamaklı taslak modellerle spekülatif kod çözme. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Chen_Cascade_Speculative_Drafting_for_Even_Faster_LLM_Inference.pdf) |
| 42 | [When Does Confidence-Based Cascade Deferral Suffice?](https://doi.org/10.52202/075280-0431) | Jitkrittum vd. | 2023 | neural information processing systems | 120 | Güven-tabanlı ertelemenin ne zaman yeterli/yetersiz olduğunu kuramsal ve deneysel olarak inceler. | [📄](makaleler/02_basamakli_cagri_cascading/2023_Jitkrittum_When_Does_Confidence_Based_Cascade_Deferral_Suffice.pdf) |
| 43 | [Two-Stage Learning to Defer with Multiple Experts](https://doi.org/10.52202/075280-0159) | Mao vd. | 2023 | neural information processing systems | 113 | Çoklu uzmana iki aşamalı erteleme; yönlendirme problemine kuramsal bağlantı. | [📄](makaleler/02_basamakli_cagri_cascading/2023_Mao_Two_Stage_Learning_to_Defer_with_Multiple_Experts.pdf) |
| 44 | [Calibrated Learning to Defer with One-vs-All Classifiers](https://doi.org/10.48550/arxiv.2202.03673) | Verma vd. | 2022 | International Conference on Machine Lear | 112 | Bire-karşı-hepsi sınıflayıcılarla kalibre edilmiş erteleme. | [📄](makaleler/02_basamakli_cagri_cascading/2022_Verma_Calibrated_Learning_to_Defer_with_One_vs_All_Classifiers.pdf) |
| 45 | [Faster Cascades via Speculative Decoding](https://doi.org/10.48550/arxiv.2405.19261) | Narasimhan vd. | 2025 | International Conference on Learning Rep | 66 | Basamaklı çağrıyı spekülatif kod çözme ile birleştirerek gecikme azaltma. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Narasimhan_Faster_Cascades_via_Speculative_Decoding.pdf) |
| 46 | [Online Cascade Learning for Efficient Inference over Streams](https://doi.org/10.48550/arxiv.2402.04513) | Nie vd. | 2024 | International Conference on Machine Lear | 38 | Veri akışı üzerinde çevrimiçi basamak öğrenimi. | [📄](makaleler/02_basamakli_cagri_cascading/2024_Nie_Online_Cascade_Learning_for_Efficient_Inference_over_Streams.pdf) |
| 47 | [Learning to Cascade: Confidence Calibration for Improving the Accuracy and Computational Cost of Cascade Inference Systems](https://doi.org/10.1609/aaai.v35i8.16900) | Enomoro vd. | 2021 | Proceedings of the AAAI Conference on Ar | 33 | Güven kalibrasyonuyla basamak doğruluğu/maliyeti iyileştirme (LLM öncesi). | [📄](makaleler/02_basamakli_cagri_cascading/2021_Enomoro_Learning_to_Cascade_Confidence_Calibration_for_Improving_the_Accuracy_.pdf) |
| 48 | [Gatekeeper: Improving Model Cascades Through Confidence Tuning](https://doi.org/10.52202/085713-0656) | Rabanser vd. | 2025 | neural information processing systems | 27 | Küçük modeli güven ayarlamasıyla ince ayarlayarak basamak verimini artırma. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Rabanser_Gatekeeper_Improving_Model_Cascades_Through_Confidence_Tuning.pdf) |
| 49 | [Cost-Saving LLM Cascades with Early Abstention](https://doi.org/10.48550/arxiv.2502.09054) | Zellinger vd. | 2025 | arXiv | 21 | Basamakta erken çekimser kalma (abstention) ile maliyet tasarrufu. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Zellinger_Cost_Saving_LLM_Cascades_with_Early_Abstention.pdf) |
| 50 | [C3PO: Optimized Large Language Model Cascades with Probabilistic Cost Constraints for Reasoning](https://doi.org/10.52202/085713-2832) | Valkanas vd. | 2025 | neural information processing systems | 17 | Olasılıksal maliyet kısıtı altında optimize edilmiş basamaklar; bütçe duyarlı mod için ilgili. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Valkanas_C3PO_Optimized_Large_Language_Model_Cascades_with_Probabilistic_Cost_C.pdf) |
| 51 | [TangoBERT: Reducing Inference Cost by using Cascaded Architecture](https://doi.org/10.48550/arxiv.2204.06271) | Jonathan vd. | 2022 | arXiv | 16 | Küçük-büyük BERT basamağı; güven eşiğine göre tırmanma (erken örnek). | [📄](makaleler/02_basamakli_cagri_cascading/2022_Jonathan_TangoBERT_Reducing_Inference_Cost_by_using_Cascaded_Architecture.pdf) |
| 52 | [Semantic Agreement Enables Efficient Open-Ended LLM Cascades](https://doi.org/10.18653/v1/2025.emnlp-industry.171) | Soiffer vd. | 2025 | Conference on Empirical Methods in Natur | 12 | Açık uçlu üretimde modeller arası anlamsal uyuşma ile tırmanma kararı. | [📄](makaleler/02_basamakli_cagri_cascading/2025_Soiffer_Semantic_Agreement_Enables_Efficient_Open_Ended_LLM_Cascades.pdf) |

### 2.4 Belirsizlik, Kalibrasyon ve Zorluk Tahmini (Uncertainty, Calibration, Difficulty Estimation)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 53 | [On Calibration of Modern Neural Networks](https://doi.org/10.48550/arxiv.1706.04599) | Guo vd. | 2017 | International Conference on Machine Lear | 15.634 | Sinir ağı kalibrasyonu, ECE ve sıcaklık ölçekleme (temperature scaling). Güven eşiği için temel. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2017_Guo_On_Calibration_of_Modern_Neural_Networks.pdf) |
| 54 | [Survey of Hallucination in Natural Language Generation](https://doi.org/10.1145/3571730) | Ji vd. | 2023 | ACM Computing Surveys | 12.464 | Doğal dil üretiminde halüsinasyon taraması. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2023_Ji_Survey_of_Hallucination_in_Natural_Language_Generation.pdf) |
| 55 | [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://doi.org/10.48550/arxiv.2203.11171) | Wang vd. | 2023 | International Conference on Learning Rep | 10.500 | Öz-tutarlılık: çoklu örnekleme + çoğunluk oyu; aynı zamanda güven sinyali. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2023_Wang_Self_Consistency_Improves_Chain_of_Thought_Reasoning_in_Language_Model.pdf) |
| 56 | [Language Models (Mostly) Know What They Know](https://doi.org/10.48550/arxiv.2207.05221) | Kadavath vd. | 2022 | arXiv | 3.575 | LLM'lerin kendi doğruluk olasılığını (P(True)) tahmin edebildiğini gösterir. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2022_Kadavath_Language_Models_Mostly_Know_What_They_Know.pdf) |
| 57 | [Detecting hallucinations in large language models using semantic entropy](https://doi.org/10.1038/s41586-024-07421-0) | Farquhar vd. | 2024 | Nature | 2.849 | Anlamsal entropi ile halüsinasyon tespiti (Nature). | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2024_Farquhar_Detecting_hallucinations_in_large_language_models_using_semantic_entro.pdf) |
| 58 | [Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation](https://doi.org/10.48550/arxiv.2302.09664) | Kuhn vd. | 2023 | International Conference on Learning Rep | 1.941 | Anlamsal entropi: anlamca eşdeğer cevapları kümeleyerek belirsizlik ölçümü. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2023_Kuhn_Semantic_Uncertainty_Linguistic_Invariances_for_Uncertainty_Estimation.pdf) |
| 59 | [Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback](https://doi.org/10.18653/v1/2023.emnlp-main.330) | Tian vd. | 2023 | Conference on Empirical Methods in Natur | 1.394 | Sözel (verbalized) güven skorlarının kalibrasyonu; RLHF modellerinde logit'ten iyi olabilir. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2023_Tian_Just_Ask_for_Calibration_Strategies_for_Eliciting_Calibrated_Confidenc.pdf) |
| 60 | [Do Large Language Models Know What They Don’t Know?](https://doi.org/10.18653/v1/2023.findings-acl.551) | Yin vd. | 2023 | Findings of the Association for Computat | 554 | LLM'lerin bilmediğini bilme yeteneğinin ölçümü. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2023_Yin_Do_Large_Language_Models_Know_What_They_Dont_Know.pdf) |
| 61 | [Semantic Entropy Probes: Robust and Cheap Hallucination Detection in LLMs](https://doi.org/10.48550/arxiv.2406.15927) | Kossen vd. | 2024 | arXiv | 394 | Gizli durumlardan ucuz anlamsal entropi tahmini (probe); düşük maliyetli güven sinyali. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2024_Kossen_Semantic_Entropy_Probes_Robust_and_Cheap_Hallucination_Detection_in_LL.pdf) |
| 62 | [Know Your Limits: A Survey of Abstention in Large Language Models](https://doi.org/10.1162/tacl_a_00754) | Wen vd. | 2025 | Transactions of the Association for Comp | 391 | LLM'lerde çekimser kalma (abstention) taraması. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2025_Wen_Know_Your_Limits_A_Survey_of_Abstention_in_Large_Language_Models.pdf) |
| 63 | [The Art of Abstention: Selective Prediction and Error Regularization for Natural Language Processing](https://doi.org/10.18653/v1/2021.acl-long.84) | Xin vd. | 2021 | - | 138 | Seçici tahmin ve hata düzenlileştirme (NLP). | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2021_Xin_The_Art_of_Abstention_Selective_Prediction_and_Error_Regularization_fo.pdf) |
| 64 | [A Survey of Uncertainty Estimation Methods on Large Language Models](https://doi.org/10.18653/v1/2025.findings-acl.1101) | Xia vd. | 2025 | Findings of the Association for Computat | 132 | LLM belirsizlik tahmini yöntemleri taraması. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2025_Xia_A_Survey_of_Uncertainty_Estimation_Methods_on_Large_Language_Models.pdf) |
| 65 | [A Survey on Recent Approaches to Question Difficulty Estimation from Text](https://doi.org/10.1145/3556538) | Benedetto vd. | 2023 | ACM Computing Surveys | 90 | Metinden soru zorluğu tahmini (QDE) taraması. Zorluk sınıflayıcısı için temel. | [link](https://doi.org/10.1145/3556538) |
| 66 | [Large Language Models are Students at Various Levels: Zero-shot Question Difficulty Estimation](https://doi.org/10.18653/v1/2024.findings-emnlp.477) | Park vd. | 2024 | Findings of the Association for Computat | 41 | LLM'leri farklı seviyede 'öğrenci' olarak kullanıp sıfır-atışla soru zorluğu tahmini. | [📄](makaleler/03_belirsizlik_kalibrasyon_zorluk/2024_Park_Large_Language_Models_are_Students_at_Various_Levels_Zero_shot_Questio.pdf) |

### 2.5 Anlamsal Önbellekleme ve Vektör Arama (Semantic Caching, ANN Search)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 67 | [Efficient Memory Management for Large Language Model Serving with PagedAttention](https://doi.org/10.1145/3600006.3613165) | Kwon vd. | 2023 | ACM SIGOPS Symposium on Operating System | 12.182 | vLLM / PagedAttention: KV önbellek bellek yönetimi; açık kaynak model sunumu için standart altyapı. | [📄](makaleler/04_anlamsal_onbellek_caching/2023_Kwon_Efficient_Memory_Management_for_Large_Language_Model_Serving_with_Page.pdf) |
| 68 | [Billion-Scale Similarity Search with GPUs](https://doi.org/10.1109/tbdata.2019.2921572) | Johnson vd. | 2019 | IEEE Transactions on Big Data | 8.126 | FAISS: GPU üzerinde milyar ölçekli benzerlik araması. Önbellek indeksi için. | [📄](makaleler/04_anlamsal_onbellek_caching/2019_Johnson_Billion_Scale_Similarity_Search_with_GPUs.pdf) |
| 69 | [Product Quantization for Nearest Neighbor Search](https://doi.org/10.1109/tpami.2010.57) | Jegou vd. | 2010 | IEEE Transactions on Pattern Analysis an | 4.318 | Ürün nicemleme (product quantization) ile ANN araması. | [link](https://doi.org/10.1109/tpami.2010.57) |
| 70 | [Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs](https://doi.org/10.1109/tpami.2018.2889473) | Malkov vd. | 2018 | IEEE Transactions on Pattern Analysis an | 4.082 | HNSW: graf tabanlı yaklaşık en yakın komşu araması. | [📄](makaleler/04_anlamsal_onbellek_caching/2018_Malkov_Efficient_and_Robust_Approximate_Nearest_Neighbor_Search_Using_Hierarc.pdf) |
| 71 | [CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion](https://doi.org/10.1145/3689031.3696098) | Yao vd. | 2025 | European Conference on Computer Systems | 508 | RAG için önbelleklenmiş bilginin birleştirilmesi (KV yeniden kullanımı). | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Yao_CacheBlend_Fast_Large_Language_Model_Serving_for_RAG_with_Cached_Knowl.pdf) |
| 72 | [Prompt Cache: Modular Attention Reuse for Low-Latency Inference](https://doi.org/10.48550/arxiv.2311.04934) | Gim vd. | 2023 | arXiv | 474 | Dikkat durumlarının modüler yeniden kullanımı (prompt cache); ilk token gecikmesini düşürür. | [📄](makaleler/04_anlamsal_onbellek_caching/2023_Gim_Prompt_Cache_Modular_Attention_Reuse_for_Low_Latency_Inference.pdf) |
| 73 | [Cost-Efficient Large Language Model Serving for Multi-turn Conversations with CachedAttention](https://doi.org/10.48550/arxiv.2403.19708) | Gao vd. | 2024 | arXiv | 370 | Çok turlu konuşmada KV önbelleğini saklayarak maliyet düşürme. | [📄](makaleler/04_anlamsal_onbellek_caching/2024_Gao_Cost_Efficient_Large_Language_Model_Serving_for_Multi_turn_Conversatio.pdf) |
| 74 | [GPTCache: An Open-Source Semantic Cache for LLM Applications Enabling Faster Answers and Cost Savings](https://doi.org/10.18653/v1/2023.nlposs-1.24) | Bang | 2023 | Workshop for NLP Open Source Software (N | 267 | GPTCache: açık kaynak anlamsal önbellek; gömme + vektör deposu + benzerlik değerlendirici mimarisi. Tezin çekirdek referansı. | [📄](makaleler/04_anlamsal_onbellek_caching/2023_Bang_GPTCache_An_Open_Source_Semantic_Cache_for_LLM_Applications_Enabling_F.pdf) |
| 75 | [MeanCache: User-Centric Semantic Caching for LLM Web Services](https://doi.org/10.1109/ipdps64566.2025.00117) | Gill vd. | 2025 | IEEE International Parallel and Distribu | 74 | Kullanıcı tarafında, federe öğrenmeyle ince ayarlı gömmelerle anlamsal önbellek; false hit analizi. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Gill_MeanCache_User_Centric_Semantic_Caching_for_LLM_Web_Services.pdf) |
| 76 | [SCALM: Towards Semantic Caching for Automated Chat Services with Large Language Models](https://doi.org/10.1109/iwqos61813.2024.10682957) | Li vd. | 2024 | International Workshop on Quality of Ser | 59 | Sohbet servisleri için anlamsal önbellek; sorgu örüntü analizi. | [📄](makaleler/04_anlamsal_onbellek_caching/2024_Li_SCALM_Towards_Semantic_Caching_for_Automated_Chat_Services_with_Large_.pdf) |
| 77 | [GPT Semantic Cache: Reducing LLM Costs and Latency via Semantic Embedding Caching](https://doi.org/10.48550/arxiv.2411.05276) | Regmi vd. | 2024 | arXiv | 53 | Gömme önbelleğiyle maliyet/gecikme azaltma; isabet oranı ve doğruluk ölçümü. | [📄](makaleler/04_anlamsal_onbellek_caching/2024_Regmi_GPT_Semantic_Cache_Reducing_LLM_Costs_and_Latency_via_Semantic_Embeddi.pdf) |
| 78 | [Auditing Prompt Caching in Language Model APIs](https://doi.org/10.48550/arxiv.2502.07776) | Chenchen vd. | 2025 | International Conference on Machine Lear | 44 | Ticari API'lerde istem önbelleğinin denetlenmesi. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Chenchen_Auditing_Prompt_Caching_in_Language_Model_APIs.pdf) |
| 79 | [ContextCache: Context-Aware Semantic Cache for Multi-Turn Queries in Large Language Models](https://doi.org/10.14778/3750601.3750679) | Yan vd. | 2025 | Proceedings of the VLDB Endowment | 31 | Çok turlu diyalogda bağlam farkındalıklı anlamsal önbellek. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Yan_ContextCache_Context_Aware_Semantic_Cache_for_Multi_Turn_Queries_in_La.pdf) |
| 80 | [Efficient Prompt Caching via Embedding Similarity](https://doi.org/10.48550/arxiv.2402.01173) | Zhu vd. | 2024 | arXiv | 23 | Gömme benzerliğiyle istem önbelleği; önbellek kararının öğrenilmesi. | [📄](makaleler/04_anlamsal_onbellek_caching/2024_Zhu_Efficient_Prompt_Caching_via_Embedding_Similarity.pdf) |
| 81 | [Context-based Semantic Caching for LLM Applications](https://doi.org/10.1109/cai59869.2024.00075) | Mohandoss | 2024 | IEEE Conference on Artificial Intelligen | 23 | Bağlam tabanlı anlamsal önbellek (LLM uygulamaları). | [link](https://doi.org/10.1109/cai59869.2024.00075) |
| 82 | [MinCache: A hybrid cache system for efficient chatbots with hierarchical embedding matching and LLM](https://doi.org/10.1016/j.future.2025.107822) | Haqiq vd. | 2025 | Future Generation Computer Systems | 16 | Hiyerarşik gömme eşleştirmeli hibrit önbellek. | [link](https://doi.org/10.1016/j.future.2025.107822) |
| 83 | [Advancing Semantic Caching for LLMs with Domain-Specific Embeddings and Synthetic Data](https://doi.org/10.48550/arxiv.2504.02268) | Gill vd. | 2025 | arXiv | 12 | Alana özgü gömmeler ve sentetik veriyle önbellek doğruluğunu artırma; veri üretim fikri için önemli. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Gill_Advancing_Semantic_Caching_for_LLMs_with_Domain_Specific_Embeddings_an.pdf) |
| 84 | [From Similarity to Vulnerability: Key Collision Attack on LLM Semantic Caching](https://doi.org/10.48550/arxiv.2601.23088) | Zhang vd. | 2026 | International Conference on Machine Lear | 12 | Anlamsal önbelleğe anahtar çakışması saldırısı; false hit riskinin güvenlik boyutu. | [📄](makaleler/04_anlamsal_onbellek_caching/2026_Zhang_From_Similarity_to_Vulnerability_Key_Collision_Attack_on_LLM_Semantic_.pdf) |
| 85 | [Generative Caching for Structurally Similar Prompts and Responses](https://doi.org/10.52202/085713-0162) | Chakraborty vd. | 2025 | neural information processing systems | 12 | Yapısal olarak benzer istemler için üretken önbellek. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Chakraborty_Generative_Caching_for_Structurally_Similar_Prompts_and_Responses.pdf) |
| 86 | [Asynchronous Verified Semantic Caching for Tiered LLM Architectures](https://doi.org/10.1145/3805621.3807627) | Singh vd. | 2026 | Workshop on Machine Learning and Systems | 11 | Kademeli mimaride doğrulamalı anlamsal önbellek; false hit azaltma. | [📄](makaleler/04_anlamsal_onbellek_caching/2026_Singh_Asynchronous_Verified_Semantic_Caching_for_Tiered_LLM_Architectures.pdf) |
| 87 | [Category-Aware Semantic Caching for Heterogeneous LLM Workloads](https://doi.org/10.48550/arxiv.2510.26835) | Chen vd. | 2025 | arXiv | 10 | Sorgu kategorisine göre farklı eşik/TTL kullanan anlamsal önbellek. | [📄](makaleler/04_anlamsal_onbellek_caching/2025_Chen_Category_Aware_Semantic_Caching_for_Heterogeneous_LLM_Workloads.pdf) |

### 2.6 Cümle Gömmeleri ve Anlamsal Benzerlik (Sentence Embeddings, STS)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 88 | [Dense Passage Retrieval for Open-Domain Question Answering](https://doi.org/10.18653/v1/2020.emnlp-main.550) | Karpukhin vd. | 2020 | Conference on Empirical Methods in Natur | 9.772 | Yoğun (dense) pasaj erişimi; gömme tabanlı erişim temeli. | [📄](makaleler/05_gomme_embedding/2020_Karpukhin_Dense_Passage_Retrieval_for_Open_Domain_Question_Answering.pdf) |
| 89 | [Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks](https://doi.org/10.48550/arxiv.1908.10084) | Reimers vd. | 2019 | TUbilio (Technical University of Darmsta | 6.515 | Sentence-BERT: cümle gömmeleri ve kosinüs benzerliği; anlamsal önbelleğin temeli. | [📄](makaleler/05_gomme_embedding/2019_Reimers_Sentence_BERT_Sentence_Embeddings_using_Siamese_BERT_Networks.pdf) |
| 90 | [SimCSE: Simple Contrastive Learning of Sentence Embeddings](https://doi.org/10.18653/v1/2021.emnlp-main.552) | Gao vd. | 2021 | Conference on Empirical Methods in Natur | 5.786 | SimCSE: karşıtlık öğrenmesiyle cümle gömmeleri. | [📄](makaleler/05_gomme_embedding/2021_Gao_SimCSE_Simple_Contrastive_Learning_of_Sentence_Embeddings.pdf) |
| 91 | [M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation](https://doi.org/10.18653/v1/2024.findings-acl.137) | Chen vd. | 2024 | Findings of the Association for Computat | 3.574 | BGE-M3: çok dilli, çok işlevli gömme (Türkçe destekli). | [📄](makaleler/05_gomme_embedding/2024_Chen_M3_Embedding_Multi_Linguality_Multi_Functionality_Multi_Granularity_Te.pdf) |
| 92 | [SemEval-2017 Task 1: Semantic Textual Similarity Multilingual and Crosslingual Focused Evaluation](https://doi.org/10.18653/v1/s17-2001) | Cer vd. | 2017 | International Workshop on Semantic Evalu | 2.813 | SemEval-2017 STS: anlamsal metin benzerliği (STS-B'nin kaynağı). | [📄](makaleler/05_gomme_embedding/2017_Cer_SemEval_2017_Task_1_Semantic_Textual_Similarity_Multilingual_and_Cross.pdf) |
| 93 | [Qwen3 Embedding: Advancing Text Embedding and Reranking Through Foundation Models](https://doi.org/10.48550/arxiv.2506.05176) | Yanzhao vd. | 2025 | arXiv | 2.708 | Qwen3 gömme ve yeniden sıralama modelleri. | [📄](makaleler/05_gomme_embedding/2025_Yanzhao_Qwen3_Embedding_Advancing_Text_Embedding_and_Reranking_Through_Foundat.pdf) |
| 94 | [MTEB: Massive Text Embedding Benchmark](https://doi.org/10.18653/v1/2023.eacl-main.148) | Muennighoff vd. | 2023 | Conference of the European Chapter of th | 2.580 | MTEB: gömme modellerinin karşılaştırmalı benchmark'ı; model seçimi için. | [📄](makaleler/05_gomme_embedding/2023_Muennighoff_MTEB_Massive_Text_Embedding_Benchmark.pdf) |
| 95 | [Text Embeddings by Weakly-Supervised Contrastive Pre-training](https://doi.org/10.48550/arxiv.2212.03533) | Wang vd. | 2022 | arXiv | 2.485 | E5 gömme modeli ailesi. | [📄](makaleler/05_gomme_embedding/2022_Wang_Text_Embeddings_by_Weakly_Supervised_Contrastive_Pre_training.pdf) |
| 96 | [Language-agnostic BERT Sentence Embedding](https://doi.org/10.18653/v1/2022.acl-long.62) | Feng vd. | 2022 | Proceedings of the conference - Associat | 2.031 | LaBSE: dilden bağımsız cümle gömmesi. | [📄](makaleler/05_gomme_embedding/2022_Feng_Language_agnostic_BERT_Sentence_Embedding.pdf) |
| 97 | [Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation](https://doi.org/10.18653/v1/2020.emnlp-main.365) | Reimers vd. | 2020 | Conference on Empirical Methods in Natur | 1.964 | Bilgi damıtmayla tek dilli gömmeleri çok dilliye taşıma (Türkçe dahil). | [📄](makaleler/05_gomme_embedding/2020_Reimers_Making_Monolingual_Sentence_Embeddings_Multilingual_using_Knowledge_Di.pdf) |
| 98 | [Multilingual E5 Text Embeddings: A Technical Report](https://doi.org/10.48550/arxiv.2402.05672) | Wang vd. | 2024 | arXiv | 1.411 | Çok dilli E5 (Türkçe destekli); önbellek için güçlü aday. | [📄](makaleler/05_gomme_embedding/2024_Wang_Multilingual_E5_Text_Embeddings_A_Technical_Report.pdf) |
| 99 | [PAWS-X: A Cross-lingual Adversarial Dataset for Paraphrase Identification](https://doi.org/10.18653/v1/d19-1382) | Yang vd. | 2019 | Conference on Empirical Methods in Natur | 511 | Diller arası eş-anlamlılık (paraphrase) tanıma veri seti; zor negatif örnek fikri. | [📄](makaleler/05_gomme_embedding/2019_Yang_PAWS_X_A_Cross_lingual_Adversarial_Dataset_for_Paraphrase_Identificati.pdf) |
| 100 | [jina-embeddings-v3: Multilingual Embeddings With Task LoRA](https://doi.org/10.48550/arxiv.2409.10173) | Sturua vd. | 2024 | arXiv | 379 | Görev-LoRA'lı çok dilli gömmeler. | [📄](makaleler/05_gomme_embedding/2024_Sturua_jina_embeddings_v3_Multilingual_Embeddings_With_Task_LoRA.pdf) |

### 2.7 Türkçe Doğal Dil İşleme (Morfoloji, Kök Bulma, Türkçe Veri Setleri)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 101 | [Two-level Description of Turkish Morphology](https://doi.org/10.1093/llc/9.2.137) | Oflazer | 1995 | Literary and Linguistic Computing | 467 | Türkçe biçimbiliminin iki-düzeyli tanımı (Oflazer); Türkçe morfolojik analizin klasik kaynağı. | [📄](makaleler/06_turkce_dogal_dil_isleme/1995_Oflazer_Two_level_Description_of_Turkish_Morphology.pdf) |
| 102 | [Impact of Tokenization on Language Models: An Analysis for Turkish](https://doi.org/10.1145/3578707) | Toraman vd. | 2023 | ACM Transactions on Asian and Low-Resour | 214 | Tokenizasyonun Türkçe dil modellerine etkisi (morfolojik vs BPE). | [📄](makaleler/06_turkce_dogal_dil_isleme/2023_Toraman_Impact_of_Tokenization_on_Language_Models_An_Analysis_for_Turkish.pdf) |
| 103 | [A Freely Available Morphological Analyzer for Turkish](https://doi.org/10.63317/3sqjjmc7u7w5) | Çöltekin | 2010 | Language Resources and Evaluation Confer | 147 | TRmorph: serbest Türkçe biçimbilimsel çözümleyici (kök/ek ayrıştırma). | [📄](makaleler/06_turkce_dogal_dil_isleme/2010_Coltekin_A_Freely_Available_Morphological_Analyzer_for_Turkish.pdf) |
| 104 | [Information retrieval on Turkish texts](https://doi.org/10.1002/asi.20750) | Can vd. | 2007 | Journal of the American Society for Info | 133 | Türkçe metinlerde bilgi erişimi; kök bulmanın (stemming) etkisi. Normalleştirme için temel. | [📄](makaleler/06_turkce_dogal_dil_isleme/2007_Can_Information_retrieval_on_Turkish_texts.pdf) |
| 105 | [Morphological Disambiguation of Turkish Text with Perceptron Algorithm](https://doi.org/10.1007/978-3-540-70939-8_10) | Sak vd. | 2007 | Lecture notes in computer science | 132 | Perceptron ile Türkçe biçimbilimsel belirsizlik giderme. | [link](https://doi.org/10.1007/978-3-540-70939-8_10) |
| 106 | [Tagging and morphological disambiguation of Turkish text](https://doi.org/10.3115/974358.974391) | Oflazer vd. | 1994 | Conference on Applied Natural Language P | 126 | Türkçe metin etiketleme ve biçimbilimsel belirsizlik giderme (klasik). | [📄](makaleler/06_turkce_dogal_dil_isleme/1994_Oflazer_Tagging_and_morphological_disambiguation_of_Turkish_text.pdf) |
| 107 | [TurkishMMLU: Measuring Massive Multitask Language Understanding in Turkish](https://doi.org/10.18653/v1/2024.findings-emnlp.413) | Yüksel vd. | 2024 | Findings of the Association for Computat | 74 | TurkishMMLU: Türk müfredatından çok görevli Türkçe benchmark; zorluk veri seti kaynağı. | [📄](makaleler/06_turkce_dogal_dil_isleme/2024_Yuksel_TurkishMMLU_Measuring_Massive_Multitask_Language_Understanding_in_Turk.pdf) |
| 108 | [Data and Representation for Turkish Natural Language Inference](https://doi.org/10.18653/v1/2020.emnlp-main.662) | Budur vd. | 2020 | Conference on Empirical Methods in Natur | 63 | NLI-TR: Türkçe doğal dil çıkarımı veri seti ve morfolojinin etkisi. | [📄](makaleler/06_turkce_dogal_dil_isleme/2020_Budur_Data_and_Representation_for_Turkish_Natural_Language_Inference.pdf) |
| 109 | [Mukayese: Turkish NLP Strikes Back](https://doi.org/10.18653/v1/2022.findings-acl.69) | Safaya vd. | 2022 | Findings of the Association for Computat | 59 | Mukayese: Türkçe NLP benchmark'ları ve temel modeller. | [📄](makaleler/06_turkce_dogal_dil_isleme/2022_Safaya_Mukayese_Turkish_NLP_Strikes_Back.pdf) |
| 110 | [Resources for Turkish natural language processing: A critical survey](https://doi.org/10.1007/s10579-022-09605-4) | Çöltekin vd. | 2022 | Language Resources and Evaluation | 57 | Türkçe NLP kaynaklarının eleştirel taraması; araç/veri seti listesi. | [📄](makaleler/06_turkce_dogal_dil_isleme/2022_Coltekin_Resources_for_Turkish_natural_language_processing_A_critical_survey.pdf) |
| 111 | [THQuAD: Turkish Historic Question Answering Dataset for Reading Comprehension](https://doi.org/10.1109/ubmk52708.2021.9559013) | Soygazi vd. | 2021 | International Conference on Computer Sci | 43 | THQuAD: Türk tarihi okuduğunu anlama soru-cevap veri seti. | [link](https://doi.org/10.1109/ubmk52708.2021.9559013) |
| 112 | [Effect of tokenization granularity for Turkish large language models](https://doi.org/10.1016/j.iswa.2024.200335) | Kaya vd. | 2024 | Intelligent Systems with Applications | 39 | Türkçe LLM'lerde tokenizasyon granülaritesinin etkisi. | [link](https://doi.org/10.1016/j.iswa.2024.200335) |
| 113 | [Semantic Similarity Based Evaluation for Abstractive News Summarization](https://doi.org/10.18653/v1/2021.gem-1.3) | Fikri vd. | 2021 | Workshop on Generation, Evaluation and M | 33 | STSb-TR'yi tanıtır: Türkçe anlamsal benzerlik veri seti (önbellek eşiği kalibrasyonu için). | [📄](makaleler/06_turkce_dogal_dil_isleme/2021_Fikri_Semantic_Similarity_Based_Evaluation_for_Abstractive_News_Summarizatio.pdf) |
| 114 | [Bridging the Bosphorus: Advancing Turkish Large Language Models through Strategies for Low-Resource Language Adaptation and Benchmarking](https://doi.org/10.18653/v1/2024.mrl-1.21) | Acikgoz vd. | 2024 | Workshop on Multilingual Representation  | 33 | Düşük kaynak senaryosunda Türkçe LLM geliştirme stratejileri. | [📄](makaleler/06_turkce_dogal_dil_isleme/2024_Acikgoz_Bridging_the_Bosphorus_Advancing_Turkish_Large_Language_Models_through.pdf) |
| 115 | [Setting Standards in Turkish NLP: TR-MMLU for Large Language Model Evaluation](https://doi.org/10.48550/arxiv.2501.00593) | Bayram vd. | 2025 | arXiv | 32 | TR-MMLU: Türkçe LLM değerlendirme benchmark'ı. | [📄](makaleler/06_turkce_dogal_dil_isleme/2025_Bayram_Setting_Standards_in_Turkish_NLP_TR_MMLU_for_Large_Language_Model_Eval.pdf) |
| 116 | [Developing and Evaluating Tiny to Medium-Sized Turkish BERT Models](https://doi.org/10.48550/arxiv.2307.14134) | Kesgin vd. | 2023 | arXiv | 29 | Küçükten orta boya Türkçe BERT modelleri; küçük sınıflayıcı için aday. | [📄](makaleler/06_turkce_dogal_dil_isleme/2023_Kesgin_Developing_and_Evaluating_Tiny_to_Medium_Sized_Turkish_BERT_Models.pdf) |
| 117 | [Graph-based Turkish text normalization and its impact on noisy text processing](https://doi.org/10.1016/j.jestch.2022.101192) | Demir vd. | 2022 | Engineering Science and Technology an In | 26 | Graf tabanlı Türkçe metin normalleştirme (gürültülü metin). | [link](https://doi.org/10.1016/j.jestch.2022.101192) |
| 118 | [DeASCIIfication approach to handle diacritics in Turkish information retrieval](https://doi.org/10.1016/j.ipm.2015.08.004) | Arslan | 2015 | Information Processing & Management | 20 | Türkçe bilgi erişiminde aksan/şapka (deasciification) normalleştirmesi. | [link](https://doi.org/10.1016/j.ipm.2015.08.004) |
| 119 | [Cetvel: A Unified Benchmark for Evaluating Language Understanding, Generation and Cultural Capacity of LLMs for Turkish](https://doi.org/10.18653/v1/2026.eacl-long.46) | Er vd. | 2026 | Conference of the European Chapter of th | 18 | Cetvel: Türkçe anlama, üretme ve kültürel yetenek benchmark'ı. | [📄](makaleler/06_turkce_dogal_dil_isleme/2026_Er_Cetvel_A_Unified_Benchmark_for_Evaluating_Language_Understanding_Gener.pdf) |
| 120 | [Stemming in Agglutinative Languages: A Probabilistic Stemmer for Turkish](https://doi.org/10.1007/978-3-540-39737-3_31) | Dinçer vd. | 2003 | Lecture notes in computer science | 17 | Eklemeli diller için olasılıksal Türkçe kök bulucu. | [link](https://doi.org/10.1007/978-3-540-39737-3_31) |
| 121 | [TurkishDelightNLP: A Neural Turkish NLP Toolkit](https://doi.org/10.18653/v1/2022.naacl-demo.3) | Aleçakır vd. | 2022 | - | 14 | Türkçe sinirsel NLP araç seti (morfoloji dahil). | [📄](makaleler/06_turkce_dogal_dil_isleme/2022_Alecakr_TurkishDelightNLP_A_Neural_Turkish_NLP_Toolkit.pdf) |
| 122 | [Turkish Dataset for Semantic Textual Similarity](https://doi.org/10.1109/siu53274.2021.9477982) | Fikri vd. | 2021 | Signal Processing and Communications App | 8 | Türkçe anlamsal metin benzerliği veri seti. | [link](https://doi.org/10.1109/siu53274.2021.9477982) |
| 123 | [A Turkish Dataset and BERTurk-Contrastive Model for Semantic Textual Similarity](https://doi.org/10.61186/jist.48127.13.49.24) | Dehghan vd. | 2025 | Journal of Information Systems and Telec | 8 | Türkçe STS veri seti ve BERTurk-contrastive modeli. | [📄](makaleler/06_turkce_dogal_dil_isleme/2025_Dehghan_A_Turkish_Dataset_and_BERTurk_Contrastive_Model_for_Semantic_Textual_S.pdf) |
| 124 | [VNLP: Turkish NLP Package](https://doi.org/10.48550/arxiv.2403.01309) | Turker vd. | 2024 | arXiv | 8 | VNLP: Türkçe NLP paketi. | [📄](makaleler/06_turkce_dogal_dil_isleme/2024_Turker_VNLP_Turkish_NLP_Package.pdf) |
| 125 | [TurkEmbed: Turkish Embedding Model on Natural Language Inference & Sentence Text Similarity Tasks](https://doi.org/10.1109/asyu67174.2025.11208511) | Ezerceli vd. | 2025 | Innovations in Intelligent Systems and A | 5 | TurkEmbed: Türkçe gömme modeli (NLI/STS). | [📄](makaleler/06_turkce_dogal_dil_isleme/2025_Ezerceli_TurkEmbed_Turkish_Embedding_Model_on_Natural_Language_Inference_Senten.pdf) |
| 126 | [Question Similarity Detection in Turkish Using Semantic Textual Similarity Methods](https://doi.org/10.1109/siu.2019.8806308) | Yıldız vd. | 2019 | Signal Processing and Communications App | 3 | Türkçe soru benzerliği tespiti; önbellekteki 'aynı soru mu' problemine doğrudan benzer. | [link](https://doi.org/10.1109/siu.2019.8806308) |

### 2.8 Ajanlar, Değerlendirme, Benchmark'lar ve Modeller (Agents, Evaluation, Benchmarks)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 127 | [Chain-Of-Thought Prompting Elicits Reasoning in Large Language Models](https://doi.org/10.52202/068431-1800) | Wei vd. | 2022 | neural information processing systems | 41.207 | Düşünce zinciri (chain-of-thought) istemleme. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2022_Wei_Chain_Of_Thought_Prompting_Elicits_Reasoning_in_Large_Language_Models.pdf) |
| 128 | [The Llama 3 Herd of Models](https://doi.org/10.48550/arxiv.2407.21783) | Grattafiori vd. | 2024 | HAL | 32.566 | Llama 3 teknik raporu; küçük açık kaynak model adayı. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Grattafiori_The_Llama_3_Herd_of_Models.pdf) |
| 129 | [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://doi.org/10.48550/arxiv.2005.11401) | Lewis vd. | 2020 | neural information processing systems | 31.182 | RAG: erişim destekli üretim; belge-soru-cevap hattının temeli. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2020_Lewis_Retrieval_Augmented_Generation_for_Knowledge_Intensive_NLP_Tasks.pdf) |
| 130 | [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://doi.org/10.52202/075280-2020) | Zheng vd. | 2023 | neural information processing systems | 16.369 | LLM-as-a-judge ve Chatbot Arena; otomatik doğruluk değerlendirmesi ve tercih verisi kaynağı. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2023_Zheng_Judging_LLM_as_a_Judge_with_MT_Bench_and_Chatbot_Arena.pdf) |
| 131 | [ReAct: Synergizing Reasoning and Acting in Language Models](https://doi.org/10.48550/arxiv.2210.03629) | Yao vd. | 2023 | International Conference on Learning Rep | 15.645 | ReAct: akıl yürütme + eylem adımları; çok adımlı ajan hattının temel yapısı. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2023_Yao_ReAct_Synergizing_Reasoning_and_Acting_in_Language_Models.pdf) |
| 132 | [Qwen2.5 Technical Report](https://doi.org/10.48550/arxiv.2412.15115) | Qwen vd. | 2024 | arXiv | 12.929 | Qwen2.5 teknik raporu; çok dilli küçük açık kaynak model adayı. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Qwen_Qwen2_5_Technical_Report.pdf) |
| 133 | [A Survey of Large Language Models](https://doi.org/10.1007/s11704-026-60308-3) | Zhao vd. | 2026 | Frontiers of Computer Science | 9.239 | LLM'ler üzerine kapsamlı tarama (arka plan). | [📄](makaleler/07_ajanlar_degerlendirme_veri/2026_Zhao_A_Survey_of_Large_Language_Models.pdf) |
| 134 | [Toolformer: Language Models Can Teach Themselves to Use Tools](https://doi.org/10.52202/075280-2997) | Schick vd. | 2023 | neural information processing systems | 8.767 | Toolformer: dil modelinin araç kullanmayı öğrenmesi. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2023_Schick_Toolformer_Language_Models_Can_Teach_Themselves_to_Use_Tools.pdf) |
| 135 | [Measuring Massive Multitask Language Understanding](https://doi.org/10.48550/arxiv.2009.03300) | Hendrycks vd. | 2020 | arXiv | 6.693 | MMLU: 57 alanda çok görevli bilgi benchmark'ı. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2020_Hendrycks_Measuring_Massive_Multitask_Language_Understanding.pdf) |
| 136 | [Holistic Evaluation of Language Models](https://doi.org/10.1111/nyas.15007) | Bommasani vd. | 2023 | Annals of the New York Academy of Scienc | 3.864 | HELM: çok metrikli bütüncül değerlendirme (doğruluk, verim vb.). | [📄](makaleler/07_ajanlar_degerlendirme_veri/2023_Bommasani_Holistic_Evaluation_of_Language_Models.pdf) |
| 137 | [AgentBench: Evaluating LLMs as Agents](https://doi.org/10.48550/arxiv.2308.03688) | Liu vd. | 2024 | International Conference on Learning Rep | 3.241 | AgentBench: LLM'lerin ajan olarak değerlendirilmesi. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Liu_AgentBench_Evaluating_LLMs_as_Agents.pdf) |
| 138 | [MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark](https://doi.org/10.52202/079017-3018) | Wang vd. | 2024 | neural information processing systems | 3.241 | MMLU-Pro: daha zor çok görevli benchmark. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Wang_MMLU_Pro_A_More_Robust_and_Challenging_Multi_Task_Language_Understandi.pdf) |
| 139 | [Program of Thoughts Prompting: Disentangling Computation from Reasoning for Numerical Reasoning Tasks](https://doi.org/10.48550/arxiv.2211.12588) | Chen vd. | 2023 | Transactions on machine learning researc | 1.747 | Program of Thoughts: hesaplamayı koda devretme. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2023_Chen_Program_of_Thoughts_Prompting_Disentangling_Computation_from_Reasoning.pdf) |
| 140 | [On the Cross-lingual Transferability of Monolingual Representations](https://doi.org/10.18653/v1/2020.acl-main.421) | Artetxe vd. | 2020 | Proceedings of the conference - Associat | 1.239 | XQuAD'ı tanıtır (Türkçe dahil çok dilli SQuAD alt kümesi). | [📄](makaleler/07_ajanlar_degerlendirme_veri/2020_Artetxe_On_the_Cross_lingual_Transferability_of_Monolingual_Representations.pdf) |
| 141 | [FinQA: A Dataset of Numerical Reasoning over Financial Data](https://doi.org/10.18653/v1/2021.emnlp-main.300) | Chen vd. | 2021 | Conference on Empirical Methods in Natur | 1.220 | FinQA: finansal raporlarda sayısal akıl yürütme; yıllık artış hesaplama tipi sorular. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2021_Chen_FinQA_A_Dataset_of_Numerical_Reasoning_over_Financial_Data.pdf) |
| 142 | [XTREME: A Massively Multilingual Multi-task Benchmark for Evaluating Cross-lingual Generalisation](http://arxiv.org/abs/2003.11080) | Hu vd. | 2020 | International Conference on Machine Lear | 941 | XTREME: çok dilli çok görevli benchmark (Türkçe dahil). | [📄](makaleler/07_ajanlar_degerlendirme_veri/2020_Hu_XTREME_A_Massively_Multilingual_Multi_task_Benchmark_for_Evaluating_Cr.pdf) |
| 143 | [TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance](https://doi.org/10.18653/v1/2021.acl-long.254) | Zhu vd. | 2021 | - | 791 | TAT-QA: tablo+metin üzerinde sayısal akıl yürütme; 'zor adım' örnekleri için kaynak. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2021_Zhu_TAT_QA_A_Question_Answering_Benchmark_on_a_Hybrid_of_Tabular_and_Textu.pdf) |
| 144 | [MLQA: Evaluating Cross-lingual Extractive Question Answering](https://doi.org/10.18653/v1/2020.acl-main.653) | Lewis vd. | 2020 | Proceedings of the conference - Associat | 766 | MLQA: diller arası çıkarımsal soru-cevap. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2020_Lewis_MLQA_Evaluating_Cross_lingual_Extractive_Question_Answering.pdf) |
| 145 | [The Belebele Benchmark: a Parallel Reading Comprehension Dataset in 122 Language Variants](https://doi.org/10.18653/v1/2024.acl-long.44) | Bandarkar vd. | 2024 | Proceedings of the conference - Associat | 538 | Belebele: 122 dilde (Türkçe dahil) paralel okuduğunu anlama. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Bandarkar_The_Belebele_Benchmark_a_Parallel_Reading_Comprehension_Dataset_in_122.pdf) |
| 146 | [Global MMLU: Understanding and Addressing Cultural and Linguistic Biases in Multilingual Evaluation](https://doi.org/10.18653/v1/2025.acl-long.919) | Singh vd. | 2025 | Proceedings of the conference - Associat | 460 | Global-MMLU: çok dilli (Türkçe dahil) ve kültürel yanlılık analizi. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2025_Singh_Global_MMLU_Understanding_and_Addressing_Cultural_and_Linguistic_Biase.pdf) |
| 147 | [A Comprehensive Survey of Small Language Models in the Era of Large Language Models: Techniques, Enhancements, Applications, Collaboration with LLMs, and Trustworthiness](https://doi.org/10.1145/3768165) | Wang vd. | 2025 | ACM Transactions on Intelligent Systems  | 446 | Küçük dil modelleri (SLM) kapsamlı taraması. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2025_Wang_A_Comprehensive_Survey_of_Small_Language_Models_in_the_Era_of_Large_La.pdf) |
| 148 | [LLM Inference Unveiled: Survey and Roofline Model Insights](https://doi.org/10.48550/arxiv.2402.16363) | Yuan vd. | 2024 | arXiv | 337 | LLM çıkarımı taraması ve roofline analizi (gecikme/maliyet). | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Yuan_LLM_Inference_Unveiled_Survey_and_Roofline_Model_Insights.pdf) |
| 149 | [Small Language Models: Survey, Measurements, and Insights](https://doi.org/10.48550/arxiv.2409.15790) | Lu vd. | 2024 | arXiv | 333 | SLM'lerin ölçüm ve analizleri. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Lu_Small_Language_Models_Survey_Measurements_and_Insights.pdf) |
| 150 | [MKQA: A Linguistically Diverse Benchmark for Multilingual Open Domain Question Answering](https://doi.org/10.1162/tacl_a_00433) | Longpre vd. | 2021 | Transactions of the Association for Comp | 286 | MKQA: 26 dilde (Türkçe dahil) açık alan soru-cevap. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2021_Longpre_MKQA_A_Linguistically_Diverse_Benchmark_for_Multilingual_Open_Domain_Q.pdf) |
| 151 | [LLM Inference Serving: Survey of Recent Advances and Opportunities](https://doi.org/10.1109/hpec62836.2024.10938426) | Li vd. | 2024 | IEEE High Performance Extreme Computing  | 173 | LLM çıkarım sunumu taraması. | [📄](makaleler/07_ajanlar_degerlendirme_veri/2024_Li_LLM_Inference_Serving_Survey_of_Recent_Advances_and_Opportunities.pdf) |

### 2.9 Çok Amaçlı Optimizasyon ve Eşik Taraması (Multi-objective Optimization)

| # | Makale | Yazar | Yıl | Yayın yeri | Atıf | Tezle ilgisi | PDF |
|---|---|---|---|---|---|---|---|
| 152 | [A fast and elitist multiobjective genetic algorithm: NSGA-II](https://doi.org/10.1109/4235.996017) | Deb vd. | 2002 | IEEE Transactions on Evolutionary Comput | 56.917 | NSGA-II: çok amaçlı optimizasyon ve Pareto cephesi. | [📄](makaleler/08_optimizasyon_pareto/2002_Deb_A_fast_and_elitist_multiobjective_genetic_algorithm_NSGA_II.pdf) |
| 153 | [Optuna: A Next-generation Hyperparameter Optimization Framework](https://doi.org/10.1145/3292500.3330701) | Akiba vd. | 2019 | ACM SIGKDD Conference on Knowledge Disco | 14.557 | Optuna: eşik/hiperparametre taraması için çerçeve. | [📄](makaleler/08_optimizasyon_pareto/2019_Akiba_Optuna_A_Next_generation_Hyperparameter_Optimization_Framework.pdf) |

---

## 3. Veri seti toplama planı

Tez için birbirine bağlı üç veri seti gerekiyor:

| Kod | Veri seti | Ne için kullanılacak |
|---|---|---|
| **D1** | Zorluk / yönlendirme veri seti | Zorluk sınıflayıcısını eğitmek, yönlendirme ve basamaklı çağrıyı değerlendirmek |
| **D2** | Önbellek eşleşme veri seti | Benzerlik eşiğini ayarlamak, false hit'i ölçmek, kök çözümlemenin etkisini görmek |
| **D3** | İş yükü izi (trace) ve ölçüm kaydı | Gerçekçi bir sorgu akışında isabet oranı, gecikme ve maliyeti ölçmek, Pareto analizi yapmak |

### 3.1 D1: Zorluk / yönlendirme veri seti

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

### 3.2 D2: Önbellek eşleşme veri seti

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

### 3.3 D3: İş yükü izi ve ölçüm kaydı

- **Sorgu akışı:** D1 ve D2'den üretilecek. Tekrar oranı Zipf dağılımıyla kontrol edilecek (örneğin %10, %30 ve %50 tekrar). Literatürdeki önbellek çalışmaları isabet oranını bu şekilde raporluyor.
- **Ölçülecekler:** Her çağrı için model, girdi ve çıktı token sayısı, TTFT, toplam gecikme, önbellek kararı (isabet/ıska ve benzerlik skoru), yönlendirici kararı ve güven skoru kaydedilecek.
- **Kullanım:** Bu loglardan ortalama ve P95 gecikme, maliyet ve doğruluk hesaplanacak. Eşik taramasıyla Pareto cephesi çıkarılacak. Bütçe duyarlı mod da bu loglar üzerinde çevrimdışı ayarlanacak.

### 3.4 Kalite, etik ve lisans

- **Veri kartı:** Her veri kaynağı için lisans, kaynak ve kullanım amacı bir veri kartında (*datasheet*) belgelenecek.
- **Kişisel veri:** Kişisel veri içeren metin kullanılmayacak (KVKK). Kamuya açık raporlar kullanılacak.
- **Sentetik ve çeviri veri:** Rastgele %10'u elle kontrol edilecek, hata oranı raporlanacak.
- **Veri sızıntısı:** Test setleri benchmark'ların kamuya açık test bölümleriyle çakışıyorsa bu not edilecek.

### 3.5 Takvim önerisi

| Hafta | İş |
|---|---|
| 1–2 | Hazır Türkçe veri setlerini indirme, lisans kontrolü, ortak formata (JSONL) dönüştürme |
| 3–4 | Küçük ve büyük model seçimi, çıkarım altyapısı (vLLM), değerlendirme betikleri |
| 5–7 | Ajan hattını kurma, Türkçe belge derlemi, adım loglarının toplanması |
| 8–9 | D1 etiketleme (iki modeli çalıştırma), insan etiketli alt küme |
| 10–11 | D2 çift üretimi (morfolojik varyantlar ve zor negatifler), elle kontrol |
| 12 | D3 iş yükü izleri, veri kartı, veri setinin sürümlenmesi |
