"""Anlamsal önbellek deposu.

Her kiracı (tenant) için ayrı bölüm: normalize gömme matrisi + girdiler (soru, cevap, meta). Arama yalnızca
isteği yapan kiracının bölümünde yapılır; kurumlar arası isabet yapısal olarak imkânsızdır (KVKK/savunma).
Ayrıca bağlam özeti (ctx: sistem istemi vb.) eşleşmeyen girdiler aday olamaz.

Disk biçimi: <dizin>/<kiracı-özeti>/{vectors.npy, entries.jsonl, meta.json}
"""
import hashlib
import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np


@dataclass
class Entry:
    id: str
    text: str           # önbellekteki soru
    answer: str         # dönülecek cevap
    ctx: str = ""       # bağlam özeti (sistem istemi); farklı bağlamda isabet yok
    model: str = ""     # cevabı üreten model
    created: float = field(default_factory=time.time)
    meta: dict = field(default_factory=dict)


@dataclass
class Candidate:
    entry: Entry
    sim: float


class _Partition:
    def __init__(self, dim: int | None = None):
        self.entries: list[Entry] = []
        self.vecs = np.zeros((0, dim or 0), dtype=np.float32)

    def add(self, vec: np.ndarray, entry: Entry):
        v = np.asarray(vec, dtype=np.float32).reshape(1, -1)
        v /= max(float(np.linalg.norm(v)), 1e-12)
        self.vecs = v if len(self.entries) == 0 else np.vstack([self.vecs, v])
        self.entries.append(entry)


def _slug(tenant: str) -> str:
    return hashlib.sha256(tenant.encode()).hexdigest()[:16]


class CacheStore:
    def __init__(self, embedder_name: str):
        self.embedder_name = embedder_name
        self._parts: dict[str, _Partition] = {}

    def __len__(self):
        return sum(len(p.entries) for p in self._parts.values())

    def size(self, tenant: str) -> int:
        p = self._parts.get(tenant)
        return len(p.entries) if p else 0

    def add(self, tenant: str, vec: np.ndarray, text: str, answer: str, *, ctx: str = "", model: str = "",
            meta: dict | None = None) -> Entry:
        e = Entry(id=uuid.uuid4().hex[:12], text=text, answer=answer, ctx=ctx, model=model, meta=meta or {})
        self._parts.setdefault(tenant, _Partition()).add(vec, e)
        return e

    def search(self, tenant: str, vec: np.ndarray, k: int = 1, ctx: str = "") -> list[Candidate]:
        """Kiracının bölümünde, aynı bağlamdaki en yakın k girdi (kosinüs, azalan)."""
        p = self._parts.get(tenant)
        if p is None or not p.entries:
            return []
        q = np.asarray(vec, dtype=np.float32).reshape(-1)
        q = q / max(float(np.linalg.norm(q)), 1e-12)
        sims = p.vecs @ q
        ok = np.array([e.ctx == ctx for e in p.entries])
        sims = np.where(ok, sims, -np.inf)
        k = min(k, int(ok.sum()))
        if k == 0:
            return []
        top = np.argpartition(-sims, k - 1)[:k]
        top = top[np.argsort(-sims[top])]
        return [Candidate(p.entries[i], float(sims[i])) for i in top]

    # ------------------------------------------------------------ disk
    def save(self, root: Path):
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        index = {}
        for tenant, p in self._parts.items():
            d = root / _slug(tenant)
            d.mkdir(exist_ok=True)
            np.save(d / "vectors.npy", p.vecs)
            (d / "entries.jsonl").write_text(
                "".join(json.dumps(asdict(e), ensure_ascii=False) + "\n" for e in p.entries))
            index[_slug(tenant)] = tenant
        (root / "meta.json").write_text(json.dumps({"embedder": self.embedder_name, "tenants": index},
                                                   ensure_ascii=False, indent=1))

    @classmethod
    def load(cls, root: Path, embedder_name: str) -> "CacheStore":
        root = Path(root)
        store = cls(embedder_name)
        meta_path = root / "meta.json"
        if not meta_path.exists():
            return store
        meta = json.loads(meta_path.read_text())
        if meta["embedder"] != embedder_name:
            raise ValueError(f"önbellek {meta['embedder']} ile kurulmuş; {embedder_name} ile yüklenemez")
        for slug, tenant in meta["tenants"].items():
            d = root / slug
            p = _Partition()
            p.vecs = np.load(d / "vectors.npy")
            p.entries = [Entry(**json.loads(l)) for l in (d / "entries.jsonl").read_text().splitlines() if l.strip()]
            store._parts[tenant] = p
        return store
