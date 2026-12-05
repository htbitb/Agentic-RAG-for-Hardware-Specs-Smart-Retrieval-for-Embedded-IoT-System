"""Bảng tóm tắt theo Biểu mẫu final (mục 2): tasks/runs, TSR mean ± SD qua seed, cost và latency
cùng mẫu số (mỗi task-run), tính lại hoàn toàn từ raw results (scores.jsonl) của một hay nhiều thư mục kết quả.

    python -m eval.tools.seed_table eval/results/test_p7
    python -m eval.tools.seed_table eval/results/test_g4h_ctrl eval/results/test_g4h_a6_c5 --md

Quy ước (giống eval/report.py): run lỗi hạ tầng (`infra`) bị loại khỏi TSR, cost và latency nhưng được đếm riêng.
TSR theo seed = trung bình `tsr_pass` qua các task của seed đó; mean/SD lấy qua các seed (SD mẫu, ddof=1).
TSR gộp = trung bình qua task của (trung bình qua seed) — đúng con số trong bảng chính của báo cáo.
Cost = USD theo giá cấu hình của gateway (không phải hoá đơn); latency = thời gian tường của một run (s).
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path


def load(dirs: list[Path]) -> list[dict]:
    rows = []
    for d in dirs:
        p = d / "scores.jsonl"
        if not p.is_file():
            sys.exit(f"missing {p}")
        for line in p.open(encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                r["_dir"] = d.name
                rows.append(r)
    return rows


def summarize(rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["_dir"], r["system"], r.get("variant") or "")].append(r)
    out = []
    for (d, system, variant), rs in sorted(groups.items()):
        ok = [r for r in rs if not r["infra"]]
        by_seed: dict[int, list[bool]] = defaultdict(list)
        by_task: dict[str, list[bool]] = defaultdict(list)
        for r in ok:
            by_seed[r["seed"]].append(bool(r["tsr_pass"]))
            by_task[r["task_id"]].append(bool(r["tsr_pass"]))
        seed_tsr = [100 * sum(v) / len(v) for _, v in sorted(by_seed.items())]
        pooled = 100 * st.mean(st.mean(v) for v in by_task.values()) if by_task else float("nan")
        usd = [r["usage"].get("usd") or 0.0 for r in ok]
        lat = sorted(r.get("latency_s") or 0.0 for r in ok)
        out.append({
            "dir": d, "system": system + (f"/{variant}" if variant else ""),
            "tasks": len({r["task_id"] for r in rs}), "runs": len(rs), "infra": len(rs) - len(ok),
            "seeds": len(by_seed), "tsr_pooled": pooled,
            "tsr_seed": seed_tsr,
            "tsr_mean": st.mean(seed_tsr) if seed_tsr else float("nan"),
            "tsr_sd": st.stdev(seed_tsr) if len(seed_tsr) > 1 else float("nan"),
            "usd_per_run": st.mean(usd) if usd else 0.0, "usd_total": sum(usd),
            "lat_mean": st.mean(lat) if lat else 0.0,
            "lat_p50": st.median(lat) if lat else 0.0,
            "lat_p95": lat[min(len(lat) - 1, int(round(0.95 * (len(lat) - 1))))] if lat else 0.0,
        })
    return out


def to_md(summary: list[dict]) -> str:
    head = ("| Thư mục | Hệ | Tasks / runs (infra) | TSR gộp % | TSR theo seed % | mean ± SD | USD / run | "
            "Latency p50 / mean / p95 (s) |\n|---|---|---|---|---|---|---|---|\n")
    lines = []
    for s in summary:
        seeds = " / ".join(f"{x:.1f}" for x in s["tsr_seed"])
        lines.append(
            f"| {s['dir']} | {s['system']} | {s['tasks']} / {s['runs']} ({s['infra']}) | {s['tsr_pooled']:.1f} | {seeds} | "
            f"{s['tsr_mean']:.1f} ± {s['tsr_sd']:.1f} | {s['usd_per_run']:.4f} | "
            f"{s['lat_p50']:.1f} / {s['lat_mean']:.1f} / {s['lat_p95']:.1f} |")
    return head + "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dirs", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true", help="in JSON thay vì Markdown")
    a = ap.parse_args(argv)
    summary = summarize(load(a.dirs))
    print(json.dumps(summary, ensure_ascii=False, indent=1) if a.json else to_md(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
