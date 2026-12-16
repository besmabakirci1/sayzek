"""Türkçe önbellek doğrulayıcısının eğitimi (çapraz kodlayıcı + isteğe bağlı biçimbilim özellikleri).

Kayıp:  (1 − α) · BCE(logit, altın/üretici etiketi)  +  α · BCE(logit, teacher.clef)   [yalnız öğretmeni olan satırlarda]
        α = --distill_weight (0: damıtma yok). Öğretmeni olmayan satırlarda yalnız etiket kaybı kullanılır.
Erken durdurma: her değerlendirmede dev AUC'si (eşitlikte dev kaybı); --patience değerlendirme boyunca iyileşme
yoksa durur. En iyi ağırlıklar out/<run>/best.pt'ye yazılır (yalnız eğitilen parametreler: mmBERT'te tümü,
Bilge'de LoRA + kafa).

Kullanım örnekleri:
  python train.py --base mmbert --run mmbert_feat --features
  python train.py --base mmbert --run mmbert_nofeat --no-features
  python train.py --base bilge  --run bilge_feat  --features --batch_size 8 --grad_accum 4 --grad_ckpt
  python train.py --base features_only --run feat_logreg      # yalnız biçimbilim özellikleri (lojistik regresyon)
  --distill_weight 0.5  → clef damıtması (veride teacher.clef varsa)
"""
import argparse
import json
import math
import resource
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (BASES, DATA_DIR, HERE, PairClassifier, PairEncoder, assert_no_leak, device,  # noqa: E402
                    load_split, set_seed, teacher_of)
from features import FEATURE_NAMES, batch_features  # noqa: E402
from analyze import auc  # noqa: E402  (features.py yolu ekledi; ölçüt tanımı cache_02 ile aynı)


def peak_mem():
    """(MPS sürücü belleği GB, süreç maksimum RSS GB)."""
    mps = torch.mps.driver_allocated_memory() / 2**30 if torch.backends.mps.is_available() else 0.0
    return mps, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30  # macOS: bayt


def prep(rows):
    pairs = [(r["cached"], r["query"]) for r in rows]
    y = np.array([float(r["label"]) for r in rows], np.float32)
    t = np.array([teacher_of(r) if teacher_of(r) is not None else np.nan for r in rows], np.float32)
    return pairs, y, t, batch_features(pairs)


def train_features_only(a, tr, dv, out):
    from sklearn.linear_model import LogisticRegression
    _, ytr, _, ftr = prep(tr)
    _, ydv, _, fdv = prep(dv)
    clf = LogisticRegression(max_iter=2000, C=1.0).fit(ftr, ytr)
    dev_auc = auc(clf.decision_function(fdv), ydv.astype(bool))
    (out / "logreg.json").write_text(json.dumps({"coef": clf.coef_[0].tolist(), "intercept": float(clf.intercept_[0]),
                                                 "features": FEATURE_NAMES}, ensure_ascii=False, indent=1))
    return {"best_dev_auc": dev_auc, "epochs_run": 0}


@torch.no_grad()
def dev_eval(model, enc, pairs, y, feats, dev, bs):
    model.eval()
    logits = []
    for i in range(0, len(pairs), bs):
        ids, mask = enc(pairs[i: i + bs])
        logits.append(model(ids.to(dev), mask.to(dev), torch.from_numpy(feats[i: i + bs]).to(dev)).float().cpu())
    lg = torch.cat(logits)
    loss = F.binary_cross_entropy_with_logits(lg, torch.from_numpy(y)).item()
    model.train()
    return auc(lg.numpy(), y.astype(bool)), loss


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", choices=[*BASES, "features_only"], required=True)
    ap.add_argument("--run", required=True, help="çalıştırma adı; çıktı out/<run>/")
    ap.add_argument("--data_dir", default=str(DATA_DIR))
    ap.add_argument("--out_root", default=str(HERE / "out"))
    ap.add_argument("--features", action=argparse.BooleanOptionalAction, default=True,
                    help="biçimbilim özellikleri kafaya eklensin mi (ablasyon: --no-features)")
    ap.add_argument("--distill_weight", type=float, default=0.0, help="α: teacher.clef yumuşak hedef ağırlığı")
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--max_steps", type=int, default=0, help=">0 ise bu kadar optimizasyon adımında dur (duman)")
    ap.add_argument("--batch_size", type=int, default=16)
    ap.add_argument("--grad_accum", type=int, default=1)
    ap.add_argument("--lr", type=float, default=None, help="gövde öğrenme oranı (mmBERT 3e-5, Bilge LoRA 2e-4)")
    ap.add_argument("--head_lr", type=float, default=1e-3)
    ap.add_argument("--weight_decay", type=float, default=0.01)
    ap.add_argument("--warmup", type=float, default=0.06)
    ap.add_argument("--max_side", type=int, default=128, help="taraf başına en fazla belirteç")
    ap.add_argument("--head_tokens", type=int, default=32, help="kırpmada baştan tutulacak belirteç")
    ap.add_argument("--lora_r", type=int, default=16)
    ap.add_argument("--freeze_embeddings", action=argparse.BooleanOptionalAction, default=True,
                    help="mmBERT sözcük gömme tablosunu dondur (bellek); Bilge'de LoRA zaten gövdeyi dondurur")
    ap.add_argument("--grad_ckpt", action="store_true", help="gradyan kontrol noktası (Bilge'de bellek için)")
    ap.add_argument("--swap_aug", action=argparse.BooleanOptionalAction, default=True,
                    help="eğitimde (önbellek, sorgu) sırasını %%50 olasılıkla değiştir")
    ap.add_argument("--evals_per_epoch", type=int, default=2)
    ap.add_argument("--patience", type=int, default=3)
    ap.add_argument("--seed", type=int, default=13)
    a = ap.parse_args()

    set_seed(a.seed)
    out = Path(a.out_root) / a.run
    out.mkdir(parents=True, exist_ok=True)
    tr, dv = load_split("train", a.data_dir), load_split("dev", a.data_dir)
    if not tr or not dv:
        raise SystemExit(f"{a.data_dir} içinde train/dev kaydı yok (train={len(tr)}, dev={len(dv)})")
    assert_no_leak(tr, "train")
    assert_no_leak(dv, "dev")
    cfg = {**vars(a), "run": a.run, "n_train": len(tr), "n_dev": len(dv),
           "n_train_teacher": int(sum(teacher_of(r) is not None for r in tr)),
           "hf_id": BASES.get(a.base, {}).get("hf"), "feature_names": FEATURE_NAMES}
    print(f"[{a.run}] train={len(tr)} dev={len(dv)} öğretmenli={cfg['n_train_teacher']} taban={a.base}")
    if a.distill_weight > 0 and cfg["n_train_teacher"] == 0:
        print("UYARI: distill_weight > 0 ama eğitimde teacher.clef yok; yalnız etiket kaybı kullanılacak")
    t0 = time.time()

    if a.base == "features_only":
        cfg["features"] = True
        res = train_features_only(a, tr, dv, out)
    else:
        res = train_nn(a, tr, dv, out, cfg)
    cfg.update(res, train_seconds=round(time.time() - t0, 1))
    (out / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1, default=str))
    (HERE / "runs").mkdir(exist_ok=True)
    (HERE / "runs" / f"{a.run}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: cfg[k] for k in ("best_dev_auc", "epochs_run", "train_seconds") if k in cfg}, ensure_ascii=False))


def train_nn(a, tr, dv, out, cfg):
    from transformers import AutoTokenizer
    dev = device()
    lr = a.lr or (2e-4 if BASES[a.base]["lora"] else 3e-5)
    cfg["lr"] = lr
    model = PairClassifier(a.base, a.features, a.lora_r, a.grad_ckpt, a.freeze_embeddings).to(dev)
    model.train()
    n_tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    n_all = sum(p.numel() for p in model.parameters())
    cfg.update(params_total=n_all, params_trainable=n_tr)
    print(f"parametre: toplam {n_all / 1e6:.0f}M, eğitilen {n_tr / 1e6:.1f}M, cihaz {dev}")
    enc = PairEncoder(a.base, AutoTokenizer.from_pretrained(BASES[a.base]["hf"]), a.max_side, a.head_tokens)

    pairs, y, t, feats = prep(tr)
    dpairs, dy, _, dfeats = prep(dv)
    head = [p for n, p in model.named_parameters() if p.requires_grad and not n.startswith("encoder.")]
    body = [p for n, p in model.named_parameters() if p.requires_grad and n.startswith("encoder.")]
    opt = torch.optim.AdamW([{"params": body, "lr": lr}, {"params": head, "lr": a.head_lr}],
                            weight_decay=a.weight_decay)
    steps_per_epoch = math.ceil(len(pairs) / (a.batch_size * a.grad_accum))
    total = steps_per_epoch * a.epochs if not a.max_steps else min(a.max_steps, steps_per_epoch * a.epochs)
    warm = max(1, int(a.warmup * total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: (s + 1) / warm if s < warm else max(0.0, (total - s) / max(1, total - warm)))
    eval_every = max(1, steps_per_epoch // a.evals_per_epoch)
    rng = np.random.default_rng(a.seed)
    best, bad, step, log = (-1.0, float("inf")), 0, 0, []
    peak = (0.0, 0.0)
    stop = False
    ep = 0
    for ep in range(1, a.epochs + 1):
        order = rng.permutation(len(pairs))
        micro = [order[i: i + a.batch_size] for i in range(0, len(order), a.batch_size)]
        opt.zero_grad(set_to_none=True)
        for k, idx in enumerate(micro):
            bp = [pairs[i][::-1] if a.swap_aug and rng.random() < 0.5 else pairs[i] for i in idx]
            ids, mask = enc(bp)
            logit = model(ids.to(dev), mask.to(dev), torch.from_numpy(feats[idx]).to(dev))
            yy = torch.from_numpy(y[idx]).to(dev)
            loss = F.binary_cross_entropy_with_logits(logit, yy)
            tt = torch.from_numpy(t[idx])
            has = ~torch.isnan(tt)
            if a.distill_weight > 0 and has.any():
                hm = has.to(dev)
                kd = F.binary_cross_entropy_with_logits(logit[hm], tt[has].to(dev))
                loss = (1 - a.distill_weight) * loss + a.distill_weight * kd
            (loss / a.grad_accum).backward()
            if (k + 1) % a.grad_accum and k + 1 != len(micro):
                continue
            torch.nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g["params"]], 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            m = peak_mem()
            peak = (max(peak[0], m[0]), max(peak[1], m[1]))
            if step % 10 == 0:
                print(f"  ep{ep} adım {step}/{total} kayıp {loss.item():.4f} mps {m[0]:.1f} GB")
            if step % eval_every == 0 or step == total:
                d_auc, d_loss = dev_eval(model, enc, dpairs, dy, dfeats, dev, a.batch_size * 2)
                log.append({"step": step, "epoch": ep, "dev_auc": d_auc, "dev_loss": d_loss, "train_loss": loss.item()})
                print(f"  [dev] adım {step}: AUC {d_auc:.4f} kayıp {d_loss:.4f}")
                key = (np.nan_to_num(d_auc, nan=-1.0), -d_loss)
                if key > (best[0], -best[1]):
                    best, bad = (key[0], d_loss), 0
                    torch.save(model.trainable_state(), out / "best.pt")
                else:
                    bad += 1
                    if bad >= a.patience:
                        print("  erken durdurma")
                        stop = True
                        break
            if step >= total:
                stop = True
                break
        if stop:
            break
    (out / "train_log.jsonl").write_text("".join(json.dumps(x) + "\n" for x in log))
    return {"best_dev_auc": best[0], "best_dev_loss": best[1], "epochs_run": ep, "steps": step,
            "peak_mps_gb": round(peak[0], 2), "peak_rss_gb": round(peak[1], 2)}


if __name__ == "__main__":
    main()
