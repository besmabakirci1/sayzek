"""Önbellek pilotu 02, adım 2: doğrulayıcıların karşılaştırılması.

Karar kuralı: sim >= τ (gömme benzerliği) VE doğrulayıcı puanı >= θ ise önbellekten dön.
Ölçütler (cache_01 ile aynı):
  IO  isabet oranı       = doğru isabet / olumlu sorgu
  YIP yanlış isabet payı = yanlış isabet / tüm isabetler
Dürüst kalibrasyon: kaynak sorular rastgele iki yarıya bölünür; (τ, θ) bir yarıda "YIP <= hedef" koşuluyla
IO'yu en büyütecek şekilde seçilir, öbür yarıda ölçülür; iki yön ortalanır. Aynı veride seçip ölçmek
("iyimser") ayrıca raporlanır.

Kullanım:  python experiments/cache_02/analyze.py
Çıktı:     experiments/cache_02/sonuclar.md, etiket_denetimi.md
"""
import json
import re
import unicodedata
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run import build_pairs  # noqa: E402

TARGETS = [0.05, 0.01]
TAU_GRID = np.round(np.concatenate([np.arange(0.70, 0.99, 0.01), np.arange(0.99, 1.0001, 0.002)]), 3)
NAMES = {"sim": "Yalnız gömme eşiği (cache_01)", "kural_kaba": "Sözcüksel kural, kaba (maliyetsiz)",
         "kural": "Sözcüksel kural, seçici (maliyetsiz)",
         "reranker": "qwen3-reranker-8b (talimatlı)", "clef": "clef (karar modeli)",
         "laya": "laya (karar modeli, mmBERT)", "glm": "glm-5.3 hakemi", "deepseek": "deepseek-v4.1-flash hakemi",
         "kural+clef": "Kural + clef", "kural+reranker": "Kural + reranker"}

# ---------------------------------------------------------------- sözcüksel fark kuralı
ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
# Kutup (anlamı tersine çeviren) işaretleri. Kaba sürüm: herhangi birinin sayısı farklıysa ret.
POLARITY = {
    "degil": re.compile(r"\bdegil"),
    "yanlis": re.compile(r"\byanlis"),
    "dogru": re.compile(r"\bdogru"),
    "olumsuz_fiil": re.compile(r"\w+(?:maz|mez|mayan|meyen|mamis|memis|madi|medi|mamak|memek)\w*\b"),
    "haric": re.compile(r"\bharic|\bdisinda"),
    "yok": re.compile(r"\byok(?:tur|tu)?\b"),
    "en_az_cok": re.compile(r"\ben (?:az|cok|buyuk|kucuk|fazla)"),
}
# Seçici sürüm: olumsuzluk eki yalnızca kelime sonundaki çekim kalıbında; doğru/yanlış yalnızca yön değişirse
NEG_VERB = re.compile(r"\b\w{2,}(?:m[iu]yor|maz|mez|mad[ıi]|med[i]|mam[ıi]s|memis|mayan|meyen|mamal[ıi]|memeli)"
                      r"(?:d[iı]r|t[iı]r|lar|ler|s[iı]n[iı]z)?\b")
DEGIL = re.compile(r"\bdegil")
DOGRU, YANLIS = re.compile(r"\bdogru"), re.compile(r"\b(?:yanlis|hatal)")


def fold(s):
    s = unicodedata.normalize("NFC", s)  # TurkishMMLU kaynakları NFD; birleşik harfe çevir
    s = s.replace("I", "ı").replace("İ", "i").lower().translate(ASCII)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s.,]", " ", s)).strip()


def _near_copy_swap(a, b):
    """Uzun ve neredeyse aynı metinde içerik kelimesi değişmesi: varlık/kavram değişimi."""
    pa = {w[:5] for w in a.split() if len(w) > 2}
    pb = {w[:5] for w in b.split() if len(w) > 2}
    if not pa or not pb:
        return False
    return len(pa & pb) / len(pa | pb) >= 0.85 and pa != pb and min(len(pa), len(pb)) >= 8


def rule_ok_kaba(a, b):
    a, b = fold(a), fold(b)
    if sorted(NUM.findall(a)) != sorted(NUM.findall(b)):
        return False
    if any(len(p.findall(a)) != len(p.findall(b)) for p in POLARITY.values()):
        return False
    return not _near_copy_swap(a, b)


def rule_ok(a, b):
    """True: kural iki sorunun aynı cevabı hak ettiğine itiraz etmiyor (seçici sürüm)."""
    a, b = fold(a), fold(b)
    na, nb = NUM.findall(a), NUM.findall(b)
    if na and nb and sorted(na) != sorted(nb):  # iki tarafta da rakam var ve farklı
        return False
    # Kutup: (doğru − yanlış) yönü ile olumsuzluk sayısının paritesi
    def polarity(t):
        d = len(DOGRU.findall(t)) - len(YANLIS.findall(t))
        neg = (len(NEG_VERB.findall(t)) + len(DEGIL.findall(t))) % 2
        return (np.sign(d), neg)
    pa, pb = polarity(a), polarity(b)
    # "yanlıştır" ile "doğru değildir" eşdeğer: yön × parite çarpımı karşılaştırılır
    eff = lambda p: (p[0] if p[0] else 1) * (-1 if p[1] else 1)  # noqa: E731
    if eff(pa) != eff(pb):
        return False
    return not _near_copy_swap(a, b)


# ---------------------------------------------------------------- ölçüm
def auc(score, label):
    """Mann-Whitney U ile ROC AUC (eşitlikler ortalama sıra)."""
    score, label = np.asarray(score, float), np.asarray(label, bool)
    if label.all() or (~label).all():
        return float("nan")
    order = score.argsort()
    ranks = np.empty(len(score))
    s_sorted = score[order]
    i = 0
    while i < len(score):
        j = i
        while j + 1 < len(score) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    npos = label.sum()
    return float((ranks[label].sum() - npos * (npos + 1) / 2) / (npos * (~label).sum()))


def theta_grid(s):
    u = np.unique(s)
    if len(u) > 60:
        u = np.unique(np.quantile(s, np.linspace(0, 1, 61)))
    return np.concatenate([[-np.inf], u])


def operating_points(sim, s, label, positive):
    """Her (τ, θ) için (io, yip, isabet sayısı)."""
    out = []
    npos = positive.sum()
    for tau in TAU_GRID:
        base = sim >= tau
        for th in theta_grid(s[base]) if base.any() else [-np.inf]:
            hit = base & (s >= th)
            nh = hit.sum()
            ch = (hit & label).sum()
            out.append((tau, th, ch / npos, (nh - ch) / nh if nh else 0.0, nh))
    return out


def pick(points, target):
    ok = [p for p in points if p[3] <= target and p[4] > 0]
    return max(ok, key=lambda p: (p[2], -p[3])) if ok else None


def evaluate(sim, s, label, positive, groups, target):
    """İyimser (aynı veride) ve dürüst (çapraz) IO/YIP."""
    best = pick(operating_points(sim, s, label, positive), target)
    honest = []
    for g in (0, 1):
        cal, test = groups == g, groups != g
        p = pick(operating_points(sim[cal], s[cal], label[cal], positive[cal]), target)
        if p is None:
            honest.append((0.0, 0.0))
            continue
        tau, th = p[0], p[1]
        hit = test & (sim >= tau) & (s >= th)
        nh, ch = hit.sum(), (hit & label).sum()
        honest.append((ch / positive[test].sum(), (nh - ch) / nh if nh else 0.0))
    return best, tuple(np.mean(honest, axis=0))


def honest_decisions(sim, s, label, positive, groups, target):
    """Her satır için çapraz kalibre edilmiş karar: eşikler öbür yarıda seçilir."""
    hit = np.zeros(len(sim), bool)
    for g in (0, 1):
        cal, test = groups == g, groups != g
        p = pick(operating_points(sim[cal], s[cal], label[cal], positive[cal]), target)
        if p is not None:
            hit |= test & (sim >= p[0]) & (s >= p[1])
    return hit

EMB_SEC = 0.104  # qwen3-embedding-8b, EVREN, cache_01 ölçümü (sorgu başına)
SMALL_SEC = 0.030  # damıtılmış küçük doğrulayıcı için VARSAYIM (300M çapraz kodlayıcı, GPU)


def latency_section(rows, sim, scores, label, positive, groups, verifier_secs):
    """Pilot_01'deki gerçek glm-5.3 gecikme/maliyetiyle hat senaryoları (YIP <= %5, dürüst kalibrasyon)."""
    root = HERE.parents[1]
    price = json.loads((root / "experiments/pilot_01/pricing.json").read_text())["glm-5.3"]
    llm = {}
    for l in (root / "experiments/pilot_01/results.jsonl").read_text().splitlines():
        x = json.loads(l)
        if x.get("model") == "glm-5.3" and x.get("latency_s") is not None:
            u = x.get("usage", {})
            cin = u.get("prompt_tokens", 0) * price["prompt_token_price"]
            cout = u.get("completion_tokens", 0) * price["completion_token_price"]
            llm[x["qid"]] = (x["latency_s"], cin, cout)
    keep = np.array([r["id"].split("#")[0] in llm for r in rows])
    if "clef" not in scores or keep.sum() < 100:
        return []
    qid = [r["id"].split("#")[0] for r in rows]
    L = np.array([llm[q][0] if k else 0 for q, k in zip(qid, keep)])
    cin = np.array([llm[q][1] if k else 0 for q, k in zip(qid, keep)])
    cout = np.array([llm[q][2] if k else 0 for q, k in zip(qid, keep)])
    hit = honest_decisions(sim, scores["clef"], label, positive, groups, 0.05)
    tc = verifier_secs["clef"]
    clef_cr = 0.000232  # 1000 çağrı 0,232 CR (ölçülen)
    wrong = hit & ~label
    sc = {
        "Önbelleksiz (her sorgu glm-5.3'e)": (L, cin + cout, np.zeros(len(L), bool)),
        "Seri: gömme → clef → (ret ise) LLM": (EMB_SEC + tc + np.where(hit, 0, L),
                                              clef_cr + np.where(hit, 0, cin + cout), wrong),
        "Paralel: clef ile LLM aynı anda, isabette LLM iptal": (
            EMB_SEC + np.where(hit, tc, np.maximum(tc, L)),
            clef_cr + np.where(hit, cin + cout * np.minimum(1, tc / np.maximum(L, 1e-9)), cin + cout), wrong),
        "Damıtılmış küçük doğrulayıcı (varsayım: clef kalitesi, 30 ms)": (
            EMB_SEC + SMALL_SEC + np.where(hit, 0, L), np.where(hit, 0, cin + cout), wrong),
    }
    base_cost = (cin + cout)[keep].sum()
    out = ["", "## Gecikme ve maliyet: hat senaryoları", "",
           f"Her sorgu için kaynak sorusunun pilot_01'de `glm-5.3`'e sorulduğunda ölçülen gerçek gecikmesi ve token "
           f"maliyeti kullanıldı ({keep.sum()} sorgu). `clef` süresi her çift için ölçülen değer. Karar: `clef`, "
           f"YIP ≤ %5 hedefi, dürüst kalibrasyon. Gömme süresi {EMB_SEC * 1000:.0f} ms (cache_01). "
           "Pilottaki cevaplar kısa (tek şık) olduğu için LLM gecikmesi düşük; uzun cevaplarda önbelleğin "
           "gecikme kazancı daha büyük olur.", "",
           "| Senaryo | Ortalama gecikme | Medyan | P95 | Göreli maliyet | Önbellek kaynaklı yanlış cevap |",
           "|---|---|---|---|---|---|"]
    for name, (lat, cost, wr) in sc.items():
        lat, cost, wr = lat[keep], cost[keep], wr[keep]
        out.append(f"| {name} | {lat.mean():.2f} sn | {np.median(lat):.2f} sn | {np.percentile(lat, 95):.2f} sn | "
                   f"{cost.sum() / base_cost:.0%} | {wr.mean():.1%} |")
    out += ["", f"İsabet (önbellekten dönen) sorgu oranı: {hit[keep].mean():.1%}. Paralel senaryoda isabet olan "
            "sorgularda iptal edilen LLM çağrısının girdi token'larının tamamı ve çıktı token'larının "
            "`clef` süresine düşen kesri faturalanmış sayıldı (EVREN'in iptal faturalaması henüz ölçülmedi)."]
    return out


def main():
    rows = build_pairs()
    idx = {r["id"]: k for k, r in enumerate(rows)}
    n = len(rows)
    sim = np.array([r["sim"] for r in rows])
    label = np.array([r["label"] for r in rows])
    positive = np.array([r["positive"] for r in rows])
    vtype = np.array([r["type"] for r in rows])
    rng = np.random.default_rng(0)
    src_group = rng.permutation(max(r["src"] for r in rows) + 1) % 2
    groups = np.array([src_group[r["src"]] for r in rows])

    scores = {"sim": sim.copy(),
              "kural_kaba": np.array([float(rule_ok_kaba(r["cand_text"], r["query"])) for r in rows]),
              "kural": np.array([float(rule_ok(r["cand_text"], r["query"])) for r in rows])}
    secs, crs = defaultdict(list), defaultdict(float)
    raw = [json.loads(l) for l in (HERE / "scores.jsonl").read_text().splitlines() if l.strip()]
    tmp = defaultdict(lambda: np.full(n, np.nan))
    for x in raw:
        if x["score"] is not None and x["id"] in idx:
            tmp[x["verifier"]][idx[x["id"]]] = x["score"]
            secs[x["verifier"]].append(x["seconds"])
            crs[x["verifier"]] += x["cr"]
    for v, arr in tmp.items():
        miss = np.isnan(arr).sum()
        if miss:
            print(f"UYARI {v}: {miss} çiftte puan yok; reddedildi sayılıyor (0)")
        scores[v] = np.nan_to_num(arr, nan=0.0)
    if "clef" in scores:
        scores["kural+clef"] = scores["clef"] * scores["kural"]
    if "reranker" in scores:
        scores["kural+reranker"] = scores["reranker"] * scores["kural"]

    L = ["# Önbellek pilotu 02: hazır doğrulayıcılar Türkçe önbellek isabetini düzeltebiliyor mu?", "",
         f"- Veri: cache_01'in {n} sorgusu ({positive.sum()} olumlu, {(~positive).sum()} olumsuz); "
         f"aday = `qwen3-embedding-8b` (ham) ile en yakın önbellek sorusu.",
         f"- Etiket: olumlu varyant ve aday kendi kaynağı ise \"isabet etmeli\" ({label.sum()} çift).",
         "- Karar: benzerlik ≥ τ **ve** doğrulayıcı puanı ≥ θ. IO: isabet oranı; YIP: yanlış isabet payı.",
         "- **Dürüst**: (τ, θ) kaynak soruların yarısında seçildi, öbür yarısında ölçüldü (iki yön ortalaması). "
         "**İyimser**: aynı veride seçilip ölçüldü (üst sınır).", "",
         "## Özet", "",
         "| Doğrulayıcı | AUC (tümü) | AUC (sim ≥ 0,90) | YIP ≤ %5: dürüst IO / YIP | YIP ≤ %5: iyimser IO | "
         "YIP ≤ %1: dürüst IO / YIP | ms/çağrı (medyan) | CR / 1000 çağrı |",
         "|---|---|---|---|---|---|---|---|"]
    gray = sim >= 0.90
    summary = {}
    for v in ["sim", "kural_kaba", "kural", "reranker", "clef", "laya", "glm", "deepseek", "kural+clef", "kural+reranker"]:
        if v not in scores:
            continue
        s = scores[v]
        b5, h5 = evaluate(sim, s, label, positive, groups, 0.05)
        b1, h1 = evaluate(sim, s, label, positive, groups, 0.01)
        summary[v] = {"auc": auc(s, label), "auc_gray": auc(s[gray], label[gray]), "honest5": h5, "honest1": h1,
                      "best5": b5, "best1": b1}
        ms = f"{1000 * np.median(secs[v]):.0f}" if secs.get(v) else "0"
        cr = f"{1000 * crs[v] / len(secs[v]):.3f}" if secs.get(v) else "0"
        L.append(f"| {NAMES[v]} | {summary[v]['auc']:.3f} | {summary[v]['auc_gray']:.3f} | "
                 f"{h5[0]:.1%} / {h5[1]:.1%} | {(b5 or (0, 0, 0))[2]:.1%} | {h1[0]:.1%} / {h1[1]:.1%} | {ms} | {cr} |")

    # Varyant türüne göre: iyimser YIP≤5% çalışma noktasında
    types = ["yeniden_ifade", "bicimbilimsel", "ascii", "yakin_farkli", "olumsuzlama"]
    L += ["", "## Varyant türüne göre (iyimser YIP ≤ %5 çalışma noktası)", "",
          "Olumlu türlerde (✓) doğru isabet oranı yüksek, olumsuz türlerde (✗) sızma oranı düşük olmalı.", "",
          "| Doğrulayıcı | τ / θ | " + " | ".join(f"{t} {'✓' if t in types[:3] else '✗'}" for t in types) + " |",
          "|---|---|" + "---|" * len(types)]
    for v, sm in summary.items():
        b = sm["best5"]
        if not b:
            continue
        hit = (sim >= b[0]) & (scores[v] >= b[1])
        cells = []
        for t in types:
            m = vtype == t
            cells.append(f"{(hit & m & label).sum() / m.sum():.0%}" if t in types[:3] else f"{(hit & m).sum() / m.sum():.0%}")
        th = "-" if not np.isfinite(b[1]) else f"{b[1]:.2f}"
        L.append(f"| {NAMES[v]} | {b[0]} / {th} | " + " | ".join(cells) + " |")

    # Hakemler arası uyum
    if "glm" in scores and "deepseek" in scores:
        agree = (scores["glm"] == scores["deepseek"]).mean()
        L += ["", f"glm-5.3 ile deepseek-v4.1-flash hakemlerinin uyumu: {agree:.1%}."]
    L += latency_section(rows, sim, scores, label, positive, groups,
                         clef_secs(rows))
    (HERE / "sonuclar.md").write_text("\n".join(L) + "\n")
    (HERE / "results.json").write_text(json.dumps(
        {v: {k: (list(map(float, x)) if isinstance(x, tuple) else x) for k, x in sm.items()}
         for v, sm in summary.items()}, ensure_ascii=False, indent=1, default=float))
    write_audit(rows, scores, label)
    print("\n".join(L))


def write_audit(rows, scores, label):
    """Güçlü doğrulayıcıların hepsinin etiketle çeliştiği çiftler: olası etiket hatası, insan kontrolüne."""
    need = [v for v in ("clef", "glm", "deepseek") if v in scores]
    if len(need) < 3:
        return
    yes = (scores["clef"] >= 0.5) & (scores["glm"] >= 0.5) & (scores["deepseek"] >= 0.5)
    no = (scores["clef"] < 0.5) & (scores["glm"] < 0.5) & (scores["deepseek"] < 0.5)
    sus = np.where((yes & ~label) | (no & label))[0]
    L = ["# cache_02 etiket denetimi", "",
         "Üç doğrulayıcının (clef, glm-5.3, deepseek-v4.1-flash) hepsinin etiketle çeliştiği çiftler. "
         "Her satır için **Karar** sütununu doldurun: `etiket doğru` / `etiket yanlış` / `belirsiz`. "
         "Sonuç, veri setindeki etiket gürültüsünün tahmini olarak raporlanacak.", "",
         f"Toplam {len(sus)} çift ({(yes & ~label).sum()} tanesi 'olumsuz' etiketli ama üçü de aynı dedi; "
         f"{(no & label).sum()} tanesi 'olumlu' etiketli ama üçü de farklı dedi).", "",
         "| # | Tür | Etiket | Önbellekteki soru | Yeni soru | Karar |", "|---|---|---|---|---|---|"]
    for k, i in enumerate(sus, 1):
        r = rows[i]
        esc = lambda t: t.replace("|", "\\|").replace("\n", " ")  # noqa: E731
        L.append(f"| {k} | {r['type']} | {'aynı' if r['label'] else 'farklı'} | {esc(r['cand_text'])} | "
                 f"{esc(r['query'])} | |")
    (HERE / "etiket_denetimi.md").write_text("\n".join(L) + "\n")



def clef_secs(rows):
    """clef'in her çift için ölçülen süresi (eksikse medyan)."""
    sec = {}
    for l in (HERE / "scores.jsonl").read_text().splitlines():
        x = json.loads(l)
        if x["verifier"] == "clef":
            sec[x["id"]] = x["seconds"]
    med = float(np.median(list(sec.values())))
    return {"clef": np.array([sec.get(r["id"], med) for r in rows])}


if __name__ == "__main__":
    main()
