"""Doğrulayıcı hattının ortak parçaları: veri okuma, test kilidi denetimi, çift kodlama, model, Verifier.

Model: çapraz kodlayıcı (cross-encoder). (önbellekteki, yeni) çifti tek dizi olarak kodlanır, belirteçler
ortalama havuzlanır (mmBERT'in kendi sınıflandırma havuzu da "mean"; Bilge'nin Sentence-Transformers
havuzu da ortalama), doğrusal kafa bir logit verir. Biçimbilim özellikleri açıksa logit'e küçük bir
MLP'nin çıktısı EKLENİR (logit = metin_kafası(h) + özellik_kafası(f)); böylece özelliklerin katkısı ayrık
ve yorumlanabilir kalır.

Tabanlar (HF kimlikleri doğrulandı, bkz. README):
  mmbert  jhu-clsp/mmBERT-base            ~307M parametre, fp32, tam ince ayar
  bilge   BILGEM-AI/Bilge-embedding-1B     ~1,3B parametre, bf16 gövde dondurulur + LoRA (peft)
"""
import json
import random
import re
from pathlib import Path

import numpy as np
import torch
from torch import nn

from features import N_FEATURES, batch_features, nfc

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data/tr_cachebench"

BASES = {
    "mmbert": {"hf": "jhu-clsp/mmBERT-base", "dtype": torch.float32, "lora": False, "remote": False},
    "bilge": {"hf": "BILGEM-AI/Bilge-embedding-1B", "dtype": torch.bfloat16, "lora": True, "remote": True},
}
# Bilge eğitimindeki "Yönerge: ...\nSorgu: " biçimi korunur
BILGE_PREFIX = "Yönerge: İki sorunun tam olarak aynı cevabı gerektirip gerektirmediğini belirleyin\nSorgu: "
BILGE_SEP = "\nİkinci soru: "


def device():
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


# ------------------------------------------------------------------ veri
def load_split(split, data_dir=DATA_DIR):
    """data_dir/*.jsonl içinden split alanı eşleşen kayıtlar (SOZLESME şeması)."""
    rows = []
    for p in sorted(Path(data_dir).glob("*.jsonl")):
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("split") == split:
                    rows.append(r)
    return rows


def locked_texts():
    """Test kilidi: cache_01'deki her metin (soru + varyantlar), katlanmış biçimde."""
    from features import fold, nfc
    out = set()
    for line in (ROOT / "experiments/cache_01/pairs.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out.add(fold(nfc(r["question"])))
            out.update(fold(nfc(v["text"])) for v in r["variants"])
    return out


def locked_qids():
    return set(json.loads((ROOT / "data/tr_cachebench/test_lock.json").read_text())["turkishmmlu_qids"])


def assert_no_leak(rows, what):
    """Eğitim/dev verisinde test kilidindeki metin ya da qid varsa DURDUR."""
    from features import fold, nfc
    texts, qids = locked_texts(), locked_qids()
    bad = [r["id"] for r in rows if fold(nfc(r["cached"])) in texts or fold(nfc(r["query"])) in texts
           or set(re.findall(r"tmmlu-\d{4}", f"{r.get('group', '')} {r.get('id', '')}")) & qids]
    if bad:
        raise SystemExit(f"TEST KİLİDİ İHLALİ ({what}): {len(bad)} kayıt, örn. {bad[:5]}")


def teacher_of(r, key="clef"):
    t = r.get("teacher") or {}
    v = t.get(key)
    return float(v) if v is not None else None


def halves(groups, seed=0):
    """Dürüst kalibrasyon için grupları rastgele iki yarıya ayır (analyze.py ile aynı yaklaşım)."""
    uniq = sorted(set(groups))
    perm = np.random.default_rng(seed).permutation(len(uniq)) % 2
    m = dict(zip(uniq, perm))
    return np.array([m[g] for g in groups])


# ------------------------------------------------------------------ kodlama
class PairEncoder:
    """Çifti belirteç kimliklerine çevirir. Her taraf ayrı kırpılır: baştan `head` + sondan kalan belirteç
    tutulur (soru kökü ve "doğrudur/yanlıştır" gibi kutup işaretleri çoğunlukla sondadır)."""

    def __init__(self, base, tokenizer, max_side=128, head=32):
        self.base, self.tok, self.max_side, self.head = base, tokenizer, max_side, head
        if base == "bilge":
            self.prefix = [tokenizer.bos_token_id] + tokenizer(BILGE_PREFIX, add_special_tokens=False)["input_ids"]
            self.sep = tokenizer(BILGE_SEP, add_special_tokens=False)["input_ids"]
            self.suffix = []
        else:  # mmBERT: [CLS] a [SEP] b [SEP]  (tokenizer'ın kendi çift biçimi: <bos> a <eos> b <eos>)
            self.prefix, self.sep, self.suffix = [tokenizer.cls_token_id], [tokenizer.sep_token_id], [tokenizer.sep_token_id]
        self.pad = tokenizer.pad_token_id

    def _clip(self, ids):
        if len(ids) <= self.max_side:
            return ids
        return ids[: self.head] + ids[-(self.max_side - self.head):]

    def __call__(self, pairs):
        A = self.tok([nfc(a) for a, _ in pairs], add_special_tokens=False)["input_ids"]
        B = self.tok([nfc(b) for _, b in pairs], add_special_tokens=False)["input_ids"]
        seqs = [self.prefix + self._clip(a) + self.sep + self._clip(b) + self.suffix for a, b in zip(A, B)]
        L = max(map(len, seqs))
        ids = torch.full((len(seqs), L), self.pad, dtype=torch.long)
        mask = torch.zeros((len(seqs), L), dtype=torch.long)
        for i, s in enumerate(seqs):  # sağa dolgu; çift yönlü dikkat olduğu için yön önemsiz
            ids[i, : len(s)] = torch.tensor(s)
            mask[i, : len(s)] = 1
        return ids, mask


# ------------------------------------------------------------------ model
class PairClassifier(nn.Module):
    def __init__(self, base, use_features=True, lora_r=16, grad_ckpt=False, freeze_embeddings=False):
        super().__init__()
        from transformers import AutoModel
        cfg = BASES[base]
        self.base = base
        enc = AutoModel.from_pretrained(cfg["hf"], trust_remote_code=cfg["remote"], dtype=cfg["dtype"])
        if grad_ckpt:
            enc.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        if cfg["lora"]:
            from peft import LoraConfig, get_peft_model
            enc = get_peft_model(enc, LoraConfig(
                r=lora_r, lora_alpha=2 * lora_r, lora_dropout=0.05,
                target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
        if freeze_embeddings and not cfg["lora"]:
            # mmBERT'te 256k sözcük × 768 ≈ 197M parametre gömme tablosunda; dondurmak AdamW belleğini ~2,4 GB azaltır
            enc.get_input_embeddings().weight.requires_grad_(False)
        self.encoder = enc
        H = enc.config.hidden_size
        self.norm = nn.LayerNorm(H)
        self.drop = nn.Dropout(0.1)
        self.text_head = nn.Linear(H, 1)
        self.use_features = use_features
        if use_features:
            self.feat_head = nn.Sequential(nn.Linear(N_FEATURES, 32), nn.GELU(), nn.Linear(32, 1))

    def forward(self, ids, mask, feats=None):
        h = self.encoder(input_ids=ids, attention_mask=mask).last_hidden_state
        m = mask.unsqueeze(-1).to(h.dtype)
        pooled = ((h * m).sum(1) / m.sum(1).clamp(min=1)).float()
        logit = self.text_head(self.drop(self.norm(pooled))).squeeze(-1)
        if self.use_features:
            logit = logit + self.feat_head(feats).squeeze(-1)
        return logit

    def trainable_state(self):
        names = {n for n, p in self.named_parameters() if p.requires_grad}
        return {k: v.detach().cpu() for k, v in self.state_dict().items() if k in names}


# ------------------------------------------------------------------ Verifier (SOZLESME arayüzü)
class Verifier:
    """SOZLESME: score(pairs: list[(cached, query)]) -> np.ndarray, P(aynı cevap)."""

    def __init__(self, run_dir, dev=None):
        self.run_dir = Path(run_dir)
        self.cfg = json.loads((self.run_dir / "config.json").read_text())
        self.name = self.cfg["run"]
        self.dev = dev or device()
        if self.cfg["base"] == "features_only":
            w = json.loads((self.run_dir / "logreg.json").read_text())
            self.coef, self.intercept = np.array(w["coef"]), w["intercept"]
            self.model = None
            return
        from transformers import AutoTokenizer
        self.model = PairClassifier(self.cfg["base"], self.cfg["features"], self.cfg.get("lora_r", 16),
                                    freeze_embeddings=self.cfg.get("freeze_embeddings", False))
        state = torch.load(self.run_dir / "best.pt", map_location="cpu")
        missing = set(self.model.trainable_state()) - set(state)
        if missing:
            raise RuntimeError(f"kontrol noktasında eksik ağırlık: {sorted(missing)[:5]}")
        self.model.load_state_dict(state, strict=False)
        self.model.to(self.dev).eval()
        tok = AutoTokenizer.from_pretrained(BASES[self.cfg["base"]]["hf"])
        self.enc = PairEncoder(self.cfg["base"], tok, self.cfg["max_side"], self.cfg["head_tokens"])

    @torch.no_grad()
    def score(self, pairs, batch_size=32):
        feats = batch_features(pairs)
        if self.model is None:
            return 1 / (1 + np.exp(-(feats @ self.coef + self.intercept)))
        out = []
        for i in range(0, len(pairs), batch_size):
            ids, mask = self.enc(pairs[i: i + batch_size])
            f = torch.from_numpy(feats[i: i + batch_size]).to(self.dev)
            out.append(torch.sigmoid(self.model(ids.to(self.dev), mask.to(self.dev), f)).float().cpu().numpy())
        return np.concatenate(out) if out else np.zeros(0)
