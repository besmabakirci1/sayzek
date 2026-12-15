"""Pilot deney 01 analizi: doğruluk, gecikme (ortalama/P95), CR maliyeti, kahin (oracle) yönlendirme.

Kullanım: python experiments/pilot_01/analyze.py
Çıktı:    raporlar/pilot_01_sonuclar.md
"""
import json
import os
import statistics
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CHAT = ["gemma-4-31b", "qwen3.8-flash-next", "deepseek-v4.1-flash", "glm-5.3"]
BIG = "glm-5.3"


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def pricing():
    path = HERE / "pricing.json"
    if not path.exists():
        load_env()
        req = urllib.request.Request(os.environ["EVREN_LLM_BASE_URL"] + "/models",
                                     headers={"X-API-Key": os.environ["EVREN_LLM_API_KEY"]})
        data = json.load(urllib.request.urlopen(req, timeout=60))["data"]
        path.write_text(json.dumps({m["id"]: m.get("pricing") for m in data}, indent=1))
    return json.loads(path.read_text())


def short(served, prices):
    """auto yanıtındaki tam repo adını (ör. zai/glm-5.3-fp8) kısa model adına eşle."""
    if served in prices:
        return served
    for k in prices:
        if k != "auto" and served and k.split("-")[0] in served.lower() and k.replace(".", "") in served.lower().replace(".", ""):
            return k
    return served


def cost(r, prices):
    m = r["model"] if r["model"] != "auto" else short(r.get("served_model"), prices)
    p = prices.get(m) or {}
    u = r.get("usage") or {}
    pt, ct = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    cached = ((u.get("prompt_tokens_details") or {}).get("cached_tokens")) or 0
    c = ((pt - cached) * (p.get("prompt_token_price") or 0)
         + cached * (p.get("cached_prompt_token_price") or p.get("prompt_token_price") or 0)
         + ct * (p.get("completion_token_price") or 0))
    # Yoğun saat çarpanı (×2) burada uygulanmaz; deney yoğun saat dışında koşulmalı.
    return c, cached, pt


def p95(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))] if xs else float("nan")


def main():
    prices = pricing()
    rows = [json.loads(l) for l in (HERE / "results.jsonl").read_text().splitlines()]
    ok = {}
    errors = [r for r in rows if "error" in r]
    for r in rows:
        if "error" not in r:
            ok[(r["model"], r["qid"])] = r
    qids = sorted({q for (_, q) in ok})
    models = [m for m in CHAT + ["auto"] if any(k[0] == m for k in ok)]
    L = ["# Pilot Deney 01: TurkishMMLU × EVREN modelleri", ""]
    L.append(f"- Soru sayısı: {len(qids)} (TurkishMMLU, konu × insan-zorluğu tabakalı örneklem)")
    L.append(f"- Ayarlar: sıfır-atış, `thinking: false`, `temperature: 0`, `max_tokens: 16`, sabit sistem istemi")
    L.append(f"- Başarısız çağrı: {len(errors)}")
    L.append("")
    L.append("## 1. Model bazında sonuçlar")
    L.append("")
    L.append("| Model | Doğruluk | Ort. gecikme (s) | P95 gecikme (s) | Ort. TTFT (s) | Toplam maliyet (CR) | 1000 soru başına (CR) | Önbellekli girdi oranı |")
    L.append("|---|---|---|---|---|---|---|---|")
    stats = {}
    for m in models:
        rs = [ok[(m, q)] for q in qids if (m, q) in ok]
        acc = sum(r["correct"] for r in rs) / len(rs)
        lat = [r["latency_s"] for r in rs]
        ttft = [r["ttft_s"] for r in rs if r["ttft_s"]]
        cs = [cost(r, prices) for r in rs]
        tc = sum(c for c, _, _ in cs)
        cached_ratio = sum(c for _, c, _ in cs) / max(1, sum(p for _, _, p in cs))
        stats[m] = dict(acc=acc, cost=tc / len(rs))
        L.append(f"| `{m}` | {acc:.1%} | {statistics.mean(lat):.2f} | {p95(lat):.2f} | "
                 f"{(statistics.mean(ttft) if ttft else float('nan')):.2f} | {tc:.4f} | {1000 * tc / len(rs):.3f} | {cached_ratio:.0%} |")
    L.append("")

    L.append("## 2. İnsan zorluğuna göre doğruluk")
    L.append("")
    L.append("| Model | kolay | orta | zor |")
    L.append("|---|---|---|---|")
    for m in models:
        cells = []
        for d in ("easy", "medium", "hard"):
            rs = [ok[(m, q)] for q in qids if (m, q) in ok and ok[(m, q)]["human_difficulty"] == d]
            cells.append(f"{sum(r['correct'] for r in rs) / len(rs):.0%} (n={len(rs)})" if rs else "-")
        L.append(f"| `{m}` | " + " | ".join(cells) + " |")
    L.append("")

    chat = [m for m in CHAT if m in models]
    full = [q for q in qids if all((m, q) in ok for m in chat)]
    if BIG in chat and len(chat) > 1 and full:
        order = sorted(chat, key=lambda m: stats[m]["cost"])
        L.append("## 3. Kahin (oracle) yönlendirme: üst sınır")
        L.append("")
        L.append("Her soru, onu doğru cevaplayan **en ucuz** modele gönderilseydi (hiçbiri doğru değilse en ucuz model). "
                 "Gerçek bir yönlendiricinin ulaşabileceği tavanı gösterir.")
        L.append("")
        oc, oa = 0.0, 0
        pick = defaultdict(int)
        for q in full:
            chosen = next((m for m in order if ok[(m, q)]["correct"]), order[0])
            pick[chosen] += 1
            oc += cost(ok[(chosen, q)], prices)[0]
            oa += ok[(chosen, q)]["correct"]
        big_c = sum(cost(ok[(BIG, q)], prices)[0] for q in full)
        big_a = sum(ok[(BIG, q)]["correct"] for q in full)
        L.append(f"| Strateji | Doğruluk | Maliyet (CR) | `{BIG}`'e göre maliyet |")
        L.append("|---|---|---|---|")
        L.append(f"| Hep `{BIG}` | {big_a / len(full):.1%} | {big_c:.4f} | 100% |")
        for m in order:
            if m == BIG:
                continue
            c = sum(cost(ok[(m, q)], prices)[0] for q in full)
            a = sum(ok[(m, q)]["correct"] for q in full)
            L.append(f"| Hep `{m}` | {a / len(full):.1%} | {c:.4f} | {c / big_c:.0%} |")
        L.append(f"| **Kahin yönlendirici** | **{oa / len(full):.1%}** | **{oc:.4f}** | **{oc / big_c:.0%}** |")
        L.append("")
        L.append("Kahinin seçtiği modeller: " + ", ".join(f"`{m}`: {pick[m]}" for m in order))
        L.append("")

        cheap = order[0]
        L.append(f"## 4. Model temelli zorluk etiketi ile insan zorluğu")
        L.append("")
        L.append(f"Model temelli etiket: **kolay** = en ucuz model (`{cheap}`) doğru; **zor** = `{cheap}` yanlış ama `{BIG}` doğru; "
                 "**çözülemez** = ikisi de yanlış.")
        L.append("")
        L.append("| İnsan zorluğu | kolay | zor | çözülemez |")
        L.append("|---|---|---|---|")
        for d in ("easy", "medium", "hard"):
            qs = [q for q in full if ok[(cheap, q)]["human_difficulty"] == d]
            cnt = defaultdict(int)
            for q in qs:
                s, b = ok[(cheap, q)]["correct"], ok[(BIG, q)]["correct"]
                cnt["kolay" if s else ("zor" if b else "çözülemez")] += 1
            L.append(f"| {d} (n={len(qs)}) | " + " | ".join(f"{cnt[k]}" for k in ("kolay", "zor", "çözülemez")) + " |")
        L.append("")

    if "auto" in models:
        L.append("## 5. EVREN `auto` yönlendirmesinin seçimleri")
        L.append("")
        cnt = defaultdict(int)
        for q in qids:
            r = ok.get(("auto", q))
            if r:
                cnt[(r.get("served_model"), (r.get("headers") or {}).get("x-evren-routing-reason"))] += 1
        L.append("| Seçilen model | Gerekçe başlığı | Adet |")
        L.append("|---|---|---|")
        for (m, why), n in sorted(cnt.items(), key=lambda kv: -kv[1]):
            L.append(f"| `{m}` | {why or '-'} | {n} |")
        L.append("")

    if errors:
        L.append("## Hatalar (ilk 10)")
        L.append("")
        for r in errors[:10]:
            L.append(f"- `{r['model']}` {r['qid']}: {r['error'][:200]}")
    (ROOT / "raporlar").mkdir(exist_ok=True)
    (ROOT / "raporlar" / "pilot_01_sonuclar.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
