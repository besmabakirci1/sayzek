"""EVREN doğrulayıcıları: clef (karar modeli), talimatlı reranker, LLM hakemi.
Talimat ve istemler experiments/cache_02/run.py ile aynıdır (ölçümlerle karşılaştırılabilirlik için)."""
from .base import RemoteVerifier

INSTR_EN = "Given a cached question, judge whether the new question is the same question and requires exactly the same answer"
INSTR_TR = "Yeni soru, önbellekteki soruyla aynı soru mu ve tam olarak aynı cevabı mı gerektirir?"
JUDGE_SYS = ("Sen bir anlamsal önbellek doğrulayıcısısın. Önbellekteki bir soru ile yeni bir soru verilecek. "
             "Önbellekteki sorunun cevabı yeni soruya da AYNEN doğru cevap olacaksa EVET, cevap değişecekse "
             "ya da emin değilsen HAYIR yaz. Yalnızca EVET ya da HAYIR yaz.")


class ClefVerifier(RemoteVerifier):
    """/systemone noul sorusu: P(aynı cevap)."""

    def __init__(self, client, model: str = "clef", instruction: str = INSTR_TR):
        super().__init__(client)
        self.model, self.instruction, self.name = model, instruction, model

    async def _one(self, client, cached, query):
        ans = await client.systemone(self.model, {"onbellekteki_soru": cached, "yeni_soru": query},
                                     {"ayni_cevap": {"type": "noul", "instructions": self.instruction}})
        return float(ans["ayni_cevap"]["noul"])


class RerankerVerifier(RemoteVerifier):
    """qwen3-reranker-8b, eşdeğerlik talimatıyla (talimatsız alaka puanlar, eşdeğerlik değil)."""

    def __init__(self, client, model: str = "qwen3-reranker-8b", instruction: str = INSTR_EN):
        super().__init__(client)
        self.model, self.instruction, self.name = model, instruction, "reranker"

    async def _one(self, client, cached, query):
        return (await client.rerank(self.model, cached, [query], self.instruction))[0]


class LLMJudgeVerifier(RemoteVerifier):
    """Sohbet modeli hakem: EVET → 1, HAYIR ya da çözümlenemeyen cevap → 0 (güvenli taraf)."""

    def __init__(self, client, model: str, system: str = JUDGE_SYS):
        super().__init__(client)
        self.model, self.system, self.name = model, system, f"hakem:{model}"

    async def _one(self, client, cached, query):
        d = await client.chat({"model": self.model, "temperature": 0, "max_tokens": 5, "thinking": False,
                               "messages": [{"role": "system", "content": self.system},
                                            {"role": "user", "content": f"ÖNBELLEKTEKİ SORU: {cached}\n\nYENİ SORU: {query}"}]})
        text = (d["choices"][0]["message"].get("content") or "").strip().upper()
        return 1.0 if text.startswith("EVET") else 0.0
