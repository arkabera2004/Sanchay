"""CLI: `python -m accelerators.sanchay.eval.run_accuracy [--full] [--sample-per-pattern N]`
(S4R.02). Runs data_intake + demand_profiler to get each pair's cleaned
series and predicted label, then backtests every pair (or a stratified
sample) and writes docs/sanchay/stages/accuracy-<label>.json plus a
markdown table by TRUE pattern and by PREDICTED label.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
from multiprocessing import Pool
from pathlib import Path

from wayam_sanchay.store import get_connection

from accelerators.sanchay.eval.accuracy import score_pairs
from core import Workflow

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data" / "sanchay"
OUT_DIR = ROOT / "docs" / "sanchay" / "stages"
AS_OF = "2026-12-07"
SEED = 73


def _load_pairs(sample_per_pattern: int | None) -> list[dict]:
    from wayam_sanchay.workflow import data_intake, demand_profiler

    wf = Workflow([data_intake, demand_profiler], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": AS_OF})
    if result["status"] != "done":
        raise RuntimeError(f"intake/profiler failed: {result}")

    conn = get_connection()
    try:
        item_depot = {(r["pl_number"], r["depot_code"]): r["pattern"] for r in conn.execute("SELECT pl_number, depot_code, pattern FROM sanchay_item_depot")}
        profiles = {(r["pl_number"], r["depot_code"]): (r["pattern_label"], r["months_of_history"]) for r in conn.execute("SELECT pl_number, depot_code, pattern_label, months_of_history FROM sanchay_profile")}
        monthly_rows = conn.execute("SELECT pl_number, depot_code, month, qty_cleaned FROM sanchay_demand_monthly ORDER BY month").fetchall()
        series_by_key: dict[tuple[str, str], list[float]] = {}
        for row in monthly_rows:
            series_by_key.setdefault((row["pl_number"], row["depot_code"]), []).append(row["qty_cleaned"])
        months_rows = conn.execute("SELECT DISTINCT month FROM sanchay_demand_monthly ORDER BY month").fetchall()
        months = [dt.date.fromisoformat(r["month"]) for r in months_rows]
        items_by_pl = {r["pl_number"]: r for r in conn.execute("SELECT pl_number, description, family FROM sanchay_items")}
    finally:
        conn.close()

    candidate_texts, candidate_series = {}, {}
    for (pl, depot), (label, _) in profiles.items():
        if label != "New" and pl in items_by_pl:
            item = items_by_pl[pl]
            candidate_texts[f"{pl}|{depot}"] = f"{item['description']} {item['family']}"
            candidate_series[f"{pl}|{depot}"] = series_by_key.get((pl, depot), [])

    keys = list(item_depot.keys())
    if sample_per_pattern is not None:
        rng = random.Random(SEED)
        by_true: dict[str, list[tuple[str, str]]] = {}
        for key in keys:
            by_true.setdefault(item_depot[key], []).append(key)
        keys = []
        for group in by_true.values():
            rng.shuffle(group)
            keys.extend(group[:sample_per_pattern])

    pairs = []
    for key in keys:
        predicted_label, real_months = profiles.get(key, ("Steady", 0))
        kwargs = {}
        if predicted_label == "New":
            item = items_by_pl.get(key[0])
            item_text = f"{item['description']} {item['family']}" if item else ""
            kwargs = {"item_text": item_text, "candidate_texts": candidate_texts, "candidate_series": candidate_series}
        pairs.append({
            "key": key,
            "true_pattern": item_depot[key],
            "predicted_label": predicted_label,
            "real_months": real_months,
            "series": series_by_key.get(key, []),
            "months": months,
            "kwargs": kwargs,
        })
    return pairs


def _backtest_one(pair: dict) -> dict:
    from accelerators.sanchay.eval.accuracy import backtest_rows_for_pair

    rows = backtest_rows_for_pair(pair["series"], pair["months"], pair["predicted_label"], **pair["kwargs"])
    return {**pair, "rows": rows}


def run(full: bool, sample_per_pattern: int, processes: int) -> dict:
    pairs = _load_pairs(None if full else sample_per_pattern)
    with Pool(processes) as pool:
        scored = pool.map(_backtest_one, pairs)

    by_true = score_pairs([{"pattern": p["true_pattern"], "rows": p["rows"], "real_months": p["real_months"]} for p in scored])
    by_predicted = score_pairs([{"pattern": p["predicted_label"], "rows": p["rows"], "real_months": p["real_months"]} for p in scored])
    return {"n_pairs": len(scored), "full": full, "by_true_pattern": by_true, "by_predicted_label": by_predicted}


def _format_table(scored: dict, title: str) -> str:
    lines = [f"### {title}", "", "| pattern | n | pooled accuracy | mean of pairs | bias | range coverage | AAC baseline |", "|---|---|---|---|---|---|---|"]
    for pattern, entry in scored["by_pattern"].items():
        baseline = f"{entry['aac_baseline_accuracy']:.3f}" if "aac_baseline_accuracy" in entry else "n/a"
        mean_of_pairs = f"{entry['mean_of_pairs']:.3f}" if "mean_of_pairs" in entry else "n/a"
        lines.append(f"| {pattern} | {entry['n']} | {entry['pooled_accuracy']:.3f} | {mean_of_pairs} | {entry['bias']:.3f} | {entry['range_coverage']:.3f} | {baseline} |")
    overall = scored["overall"]
    lines.append(f"| **Overall** | {overall['n']} | **{overall['pooled_accuracy']:.3f}** | - | {overall['bias']:.3f} | {overall['range_coverage']:.3f} | - |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="score all 2,840 pairs instead of a stratified sample")
    parser.add_argument("--sample-per-pattern", type=int, default=40)
    parser.add_argument("--processes", type=int, default=4)
    parser.add_argument("--label", default=None, help="suffix for the output json/md filenames, e.g. 'before'")
    args = parser.parse_args()

    result = run(args.full, args.sample_per_pattern, args.processes)
    label = args.label or ("full" if args.full else f"sample{args.sample_per_pattern}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / f"accuracy-{label}.json"
    json_path.write_text(json.dumps(result, indent=2, default=str))

    md = "\n\n".join([
        f"## Accuracy - {label} ({result['n_pairs']} pairs)",
        _format_table(result["by_true_pattern"], "By TRUE pattern (Board 4 basis)"),
        _format_table(result["by_predicted_label"], "By PREDICTED label"),
    ])
    md_path = OUT_DIR / f"accuracy-{label}.md"
    md_path.write_text(md + "\n")
    print(md)
    print(f"\nwrote {json_path} and {md_path}")


if __name__ == "__main__":
    main()
