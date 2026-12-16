"""Yapılandırma: ortam değişkenleri ve .env (pydantic-settings).

SAYZEK_ önekli değişkenler vekili yapılandırır. EVREN bağlantısı için mevcut adlar
(EVREN_LLM_BASE_URL, EVREN_LLM_API_KEY) önek olmadan okunur. Anahtar SecretStr olarak
tutulur; repr/log çıktısında görünmez.
"""
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SAYZEK_", env_file=".env", extra="ignore")

    # ---- EVREN
    evren_base_url: str = Field("https://evren-llmapi.ssyz.org.tr/v1",
                                validation_alias=AliasChoices("SAYZEK_EVREN_BASE_URL", "EVREN_LLM_BASE_URL"))
    evren_api_key: SecretStr = Field(SecretStr(""),
                                     validation_alias=AliasChoices("SAYZEK_EVREN_API_KEY", "EVREN_LLM_API_KEY"))
    evren_timeout_s: float = 120.0
    evren_max_retries: int = 4
    evren_concurrency: int = 8          # model başına varsayılan eşzamanlı istek sınırı
    evren_concurrency_overrides: dict[str, int] = {"glm-5.3": 4}  # glm-5.3 ~6 paralelde 503 veriyor
    evren_global_concurrency: int = 4   # yoğunlukta hesap başına tüm modellerde toplam sınır (429 fair_share)

    # ---- gömme ve önbellek
    embedder: Literal["bilge", "evren"] = "bilge"
    evren_embedding_model: str = "qwen3-embedding-8b"
    cache_dir: Path = Path("var/cache")
    top_k: int = 3                      # doğrulayıcıya gönderilecek en fazla aday sayısı

    # ---- doğrulayıcılar
    small_verifier: str = "none"        # none | rule | cross_encoder:<dizin>
    gray_verifier: Literal["clef", "reranker", "llm_judge", "none"] = "clef"
    judge_model: str = "gemma-4-31b"    # gray_verifier=llm_judge için
    rule_veto: bool = True              # sözcüksel kural itiraz ederse doğrudan ıska
    thresholds_path: Path | None = None  # calibration.Thresholds JSON'u; verilirse aşağıdakileri ezer
    tau: float = 0.90                   # gömme benzerliği alt sınırı (KALİBRE EDİLMEMİŞ varsayılan)
    theta_high: float = 1.01            # küçük doğrulayıcı: ≥ ise doğrudan dön (varsayılan: hiçbir zaman)
    theta_low: float = -0.01            # küçük doğrulayıcı: < ise doğrudan ret (varsayılan: hiçbir zaman)
    theta_gray: float = 0.5             # gri bölge doğrulayıcısı (clef) eşiği

    # ---- hat
    mode: Literal["seri", "spekulatif"] = "spekulatif"
    default_model: str = "gemma-4-31b"
    router: Literal["fixed", "rule"] = "fixed"
    log_path: Path = Path("var/log/kararlar.jsonl")
    default_tenant: str = "varsayilan"
