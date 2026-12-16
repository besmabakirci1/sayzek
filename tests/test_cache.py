"""Önbellek deposu: arama, kiracı yalıtımı, bağlam, disk."""
import numpy as np
import pytest

from sayzek.cache import CacheStore


def unit(*x):
    v = np.array(x, dtype=np.float32)
    return v / np.linalg.norm(v)


def test_en_yakin_k_ve_siralama():
    s = CacheStore("e")
    s.add("a", unit(1, 0, 0), "s1", "c1")
    s.add("a", unit(1, 1, 0), "s2", "c2")
    s.add("a", unit(0, 0, 1), "s3", "c3")
    r = s.search("a", unit(1, 0.1, 0), k=2)
    assert [c.entry.text for c in r] == ["s1", "s2"]
    assert r[0].sim > r[1].sim
    assert len(s.search("a", unit(1, 0, 0), k=10)) == 3


def test_kiraci_yalitimi_ve_baglam():
    s = CacheStore("e")
    s.add("kurum-a", unit(1, 0), "soru", "gizli cevap")
    assert s.search("kurum-b", unit(1, 0)) == []
    assert s.search("kurum-a", unit(1, 0), ctx="baska-sistem-istemi") == []
    assert s.search("kurum-a", unit(1, 0))[0].sim == pytest.approx(1.0)


def test_disk_kaydet_yukle(tmp_path):
    s = CacheStore("e")
    s.add("a", unit(1, 0), "soru ı", "cevap ş", ctx="c", model="m")
    s.add("b", unit(0, 1), "x", "y")
    s.save(tmp_path)
    t = CacheStore.load(tmp_path, "e")
    assert len(t) == 2 and t.size("a") == 1
    c = t.search("a", unit(1, 0), ctx="c")[0]
    assert (c.entry.text, c.entry.answer, c.entry.model) == ("soru ı", "cevap ş", "m")
    with pytest.raises(ValueError):
        CacheStore.load(tmp_path, "baska-gomucu")
    assert len(CacheStore.load(tmp_path / "yok", "e")) == 0
