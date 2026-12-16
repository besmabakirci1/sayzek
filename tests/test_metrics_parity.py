"""Ölçüt eşleşmesi: sayzek.eval.metrics ve RuleVerifier, experiments/cache_02/analyze.py ile aynı sonucu vermeli.

cache_01 verisi (pairs.jsonl + qwen3 gömmeleri) ve cache_02/scores.jsonl yalnızca OKUNUR. Bu veri test kilidi
altındadır; burada yalnızca ölçüm tanımlarının eşdeğerliği sınanır (hiçbir eşik/model bu veriden üretilmez).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest

from sayzek.eval import metrics as M
from sayzek.verifiers import RuleVerifier

ROOT = Path(__file__).resolve().parents[1]
C2 = ROOT / "experiments/cache_02"
need = [ROOT / "experiments/cache_01/pairs.jsonl", ROOT / "experiments/cache_01/emb/qwen3-embedding-8b__ham.npy",
        ROOT / "experiments/cache_01/emb/qwen3-embedding-8b__ham__q.npy"]
pytestmark = pytest.mark.skipif(not all(p.exists() for p in need), reason="cache_01 verisi yok")


@pytest.fixture(scope="module")
def data():
    sys.path.insert(0, str(C2))
    import analyze as A  # noqa: E402
    rows = A.build_pairs()
    sim = np.array([r["sim"] for r in rows])
    label = np.array([r["label"] for r in rows])
    positive = np.array([r["positive"] for r in rows])
    rng = np.random.default_rng(0)
    src_group = rng.permutation(max(r["src"] for r in rows) + 1) % 2
    groups = np.array([src_group[r["src"]] for r in rows])
    scores = {"sim": sim.copy()}
    sc = C2 / "scores.jsonl"
    if sc.exists():
        idx = {r["id"]: k for k, r in enumerate(rows)}
        tmp = defaultdict(lambda: np.full(len(rows), np.nan))
        for l in sc.read_text().splitlines():
            x = json.loads(l)
            if x["score"] is not None and x["id"] in idx:
                tmp[x["verifier"]][idx[x["id"]]] = x["score"]
        for v in ("clef", "reranker"):
            if v in tmp:
                scores[v] = np.nan_to_num(tmp[v], nan=0.0)
    return A, rows, sim, label, positive, groups, scores


def test_kural_birebir(data):
    A, rows, *_ = data
    ours = RuleVerifier().score([(r["cand_text"], r["query"]) for r in rows])
    ref = np.array([float(A.rule_ok(r["cand_text"], r["query"])) for r in rows])
    assert np.array_equal(ours, ref)


@pytest.mark.parametrize("name", ["sim", "clef", "reranker", "kural"])
def test_auc_ve_degerlendirme_esit(data, name):
    A, rows, sim, label, positive, groups, scores = data
    if name == "kural":
        s = RuleVerifier().score([(r["cand_text"], r["query"]) for r in rows])
    elif name in scores:
        s = scores[name]
    else:
        pytest.skip(f"{name} puanı scores.jsonl'de yok")
    assert abs(M.auc(s, label) - A.auc(s, label)) <= 1e-9
    gray = sim >= 0.90
    assert abs(M.auc(s[gray], label[gray]) - A.auc(s[gray], label[gray])) <= 1e-9
    for target in M.TARGETS:
        b_ours, h_ours = M.evaluate(sim, s, label, positive, groups, target)
        b_ref, h_ref = A.evaluate(sim, s, label, positive, groups, target)
        assert np.allclose(h_ours, h_ref, atol=1e-9, rtol=0)
        assert (b_ours is None) == (b_ref is None)
        if b_ours is not None:
            assert np.allclose(np.array(b_ours, float), np.array(b_ref, float), atol=1e-9, rtol=0, equal_nan=True)
        assert np.array_equal(M.honest_decisions(sim, s, label, positive, groups, target),
                              A.honest_decisions(sim, s, label, positive, groups, target))


def test_sonuclar_json_ile_ayni(data):
    """cache_02/results.json'daki kayıtlı AUC'ler de yeniden üretilir."""
    A, rows, sim, label, positive, groups, scores = data
    res_path = C2 / "results.json"
    if not res_path.exists():
        pytest.skip("results.json yok")
    res = json.loads(res_path.read_text())
    for v in ("sim", "clef", "reranker"):
        if v in res and v in scores:
            assert abs(M.auc(scores[v], label) - res[v]["auc"]) <= 1e-9
