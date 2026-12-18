"""Round 4 R11: car-parts benchmark (Monash/Zenodo, 2,674 real intermittent
monthly series, Jan 1998-Mar 2002) — validates R6's rolling-origin model
selection against real-world intermittent demand, not just synthetic data.

Run with: python -m sanchay benchmark carparts
"""

from __future__ import annotations

import datetime as dt
import io
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from statsforecast import StatsForecast

from sanchay.agents.a03_forecaster import BASELINE_MODELS, INTERMITTENT_ONLY_MODELS, mase, pick_winner, wape
from sanchay.config import settings
from sanchay.db import Base, engine, get_session
from sanchay.models import Depot, Issue, Item

CARPARTS_ZIP_URL = "https://zenodo.org/api/records/4656021/files/car_parts_dataset_without_missing_values.zip/content"
DATA_DIR = Path(__file__).parent.parent / "data" / "benchmark"
BENCHMARK_DOC_PATH = Path(__file__).parent.parent.parent / "docs" / "BENCHMARK.md"

MIN_HISTORY_MONTHS = 12
N_WINDOWS = 6  # a03_forecaster uses up to 12, but 2,674 series x 5 models makes that too slow for a routine run
BENCH_PL_BASE = 90000  # clear of synthetic seed's PL-00231 / PL-10000+ range
BENCH_DEPOT_CODE = "DPO-BENCH-01"


def download_carparts(dest_dir: Path = DATA_DIR) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    tsf_path = dest_dir / "car_parts_dataset_without_missing_values.tsf"
    if tsf_path.exists():
        return tsf_path
    with urllib.request.urlopen(CARPARTS_ZIP_URL) as resp:  # noqa: S310 — fixed, known-good zenodo URL
        data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(dest_dir)
    return tsf_path


def parse_tsf(path: Path) -> list[dict]:
    """Minimal parser for the Monash .tsf format used by this dataset: an
    '@data' marker, then one line per series as 'name:start_timestamp:v1,v2,...'."""
    series = []
    in_data = False
    with path.open() as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            if line == "@data":
                in_data = True
                continue
            if not in_data or line.startswith(("@", "#")):
                continue
            name, start_str, values_str = line.split(":", 2)
            start = dt.datetime.strptime(start_str.strip(), "%Y-%m-%d %H-%M-%S").date()
            values = [float(v) for v in values_str.split(",")]
            series.append({"series_id": name, "start": start, "values": values})
    return series


def _next_month(d: dt.date) -> dt.date:
    return dt.date(d.year + (d.month // 12), (d.month % 12) + 1, 1)


def _to_long_df(series_list: list[dict]) -> pd.DataFrame:
    rows = []
    for s in series_list:
        month = s["start"]
        for v in s["values"]:
            rows.append({"unique_id": s["series_id"], "ds": month, "y": max(v, 0.0)})
            month = _next_month(month)
    df = pd.DataFrame(rows)
    df["ds"] = pd.to_datetime(df["ds"])
    return df


def run_model_selection(series_list: list[dict], n_windows: int = N_WINDOWS) -> dict[str, dict[str, dict]]:
    """Rolling-origin backtest of every R6 candidate model (car-parts demand is
    lumpy, so both the baseline and intermittent-only models compete). Returns
    {series_id: {model_name: {"mase": float | None, "wape": float}}}."""
    usable = [s for s in series_list if len(s["values"]) >= MIN_HISTORY_MONTHS + n_windows]
    if not usable:
        return {}
    df = _to_long_df(usable)
    model_specs = BASELINE_MODELS + INTERMITTENT_ONLY_MODELS
    sf = StatsForecast(models=[m for _, m in model_specs], freq="MS", n_jobs=1)
    cv = sf.cross_validation(df=df, h=1, n_windows=n_windows, step_size=1)

    scores: dict[str, dict[str, dict]] = {}
    for s in usable:
        sid = s["series_id"]
        rows = cv[cv["unique_id"] == sid].sort_values("ds")
        if rows.empty:
            continue
        actual = rows["y"].tolist()
        model_scores = {}
        for name, _ in model_specs:
            if name not in rows.columns:
                continue
            forecast_vals = rows[name].tolist()
            model_scores[name] = {"mase": mase(actual, forecast_vals, s["values"]), "wape": round(wape(actual, forecast_vals), 4)}
        scores[sid] = model_scores
    return scores


def summarize(scores: dict[str, dict[str, dict]]) -> dict:
    """Mean MASE per model (over series where it's defined) and a win count per
    model, using the same lowest-MASE/WAPE-fallback rule as `pick_winner`."""
    model_names = sorted({m for s in scores.values() for m in s})
    mase_values: dict[str, list[float]] = {m: [] for m in model_names}
    wins: dict[str, int] = dict.fromkeys(model_names, 0)
    for s in scores.values():
        for m, sc in s.items():
            if sc.get("mase") is not None:
                mase_values[m].append(sc["mase"])
        winner, _ = pick_winner(s)
        if winner:
            wins[winner] += 1
    mean_mase = {m: round(sum(v) / len(v), 4) for m, v in mase_values.items() if v}
    return {"series_scored": len(scores), "mean_mase": mean_mase, "win_counts": wins}


def write_benchmark_doc(summary: dict, doc_path: Path = BENCHMARK_DOC_PATH) -> None:
    lines = [
        "# Benchmark — Monash car parts dataset",
        "",
        "Round 4 R11: validates R6's rolling-origin model selection against 2,674 real",
        "intermittent monthly series (car parts sales, Jan 1998-Mar 2002), not just",
        "synthetic demo data. Source: https://zenodo.org/records/4656021",
        "(`car_parts_dataset_without_missing_values.tsf`).",
        "",
        f"Series scored: {summary['series_scored']}",
        "",
        "## Mean MASE per model (series where MASE is defined)",
        "",
        "| Model | Mean MASE |",
        "|---|---|",
    ]
    for m, v in sorted(summary["mean_mase"].items(), key=lambda kv: kv[1]):
        lines.append(f"| {m} | {v} |")
    lines += ["", "## Win counts (lowest MASE, WAPE fallback — same rule as `pick_winner`)", "", "| Model | Wins |", "|---|---|"]
    for m, v in sorted(summary["win_counts"].items(), key=lambda kv: -kv[1]):
        lines.append(f"| {m} | {v} |")
    doc_path.write_text("\n".join(lines) + "\n")


def load_benchmark_as_items(series_list: list[dict]) -> None:
    """DATA_MODE=benchmark: these series become the whole catalog (one bench
    depot, one item per series) — never mixed with the synthetic demo data."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = get_session()
    depot = Depot(code=BENCH_DEPOT_CODE, name="Benchmark Depot", zone="Benchmark", type="benchmark", lat=0.0, lng=0.0)
    session.add(depot)
    session.commit()

    for i, s in enumerate(series_list):
        item = Item(
            pl_number=f"PL-{BENCH_PL_BASE + i}",
            description=f"Car part {s['series_id']}",
            category="Benchmark",
            criticality="desirable",
            unit="nos",
            lot_size=1,
            unit_price=100.0,
        )
        session.add(item)
        session.flush()
        month = s["start"]
        for v in s["values"]:
            session.add(Issue(item_id=item.id, depot_id=depot.id, date=month, qty=v))
            month = _next_month(month)
    session.commit()


def read_benchmark_summary(doc_path: Path = BENCHMARK_DOC_PATH) -> dict | None:
    """Re-reads docs/BENCHMARK.md back into summarize()'s shape, for GET
    /benchmark — avoids persisting the summary twice. None if the doc hasn't
    been generated yet (python -m sanchay benchmark carparts hasn't run)."""
    if not doc_path.exists():
        return None
    text = doc_path.read_text()
    series_match = re.search(r"Series scored: (\d+)", text)
    series_scored = int(series_match.group(1)) if series_match else 0

    def _table_after(heading: str) -> dict[str, float]:
        if heading not in text:
            return {}
        after = text.split(heading, 1)[1]
        section = after.split("\n## ", 1)[0]  # stop before the next heading
        rows = re.findall(r"^\| (\S+) \| ([\d.]+) \|$", section, re.MULTILINE)
        return {name: float(value) for name, value in rows}

    mean_mase = _table_after("## Mean MASE per model")
    win_counts = {m: int(v) for m, v in _table_after("## Win counts").items()}
    return {"series_scored": series_scored, "mean_mase": mean_mase, "win_counts": win_counts}


def run_carparts_benchmark() -> dict:
    tsf_path = download_carparts()
    series_list = parse_tsf(tsf_path)
    scores = run_model_selection(series_list)
    summary = summarize(scores)
    write_benchmark_doc(summary)
    if settings.data_mode == "benchmark":
        load_benchmark_as_items(series_list)
    return summary
