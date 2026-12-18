"""Round 4 R11: car-parts benchmark machinery, exercised against a real
20-series slice of the actual dataset (tests/fixtures/carparts_sample.tsf) —
no network needed."""

from pathlib import Path

from sanchay.benchmark import (
    load_benchmark_as_items,
    parse_tsf,
    read_benchmark_summary,
    run_model_selection,
    summarize,
    write_benchmark_doc,
)
from sanchay.db import Base, engine, get_session
from sanchay.models import Depot, Issue, Item

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "carparts_sample.tsf"


def test_parse_tsf_reads_every_series():
    series = parse_tsf(FIXTURE_PATH)
    assert len(series) == 20
    assert all(s["series_id"] and s["values"] for s in series)
    assert series[0]["series_id"] == "T1"


def test_run_model_selection_scores_every_candidate_model():
    series = parse_tsf(FIXTURE_PATH)
    scores = run_model_selection(series)
    assert scores
    for model_scores in scores.values():
        assert "SeasonalNaive" in model_scores
        assert "CrostonClassic" in model_scores
        for s in model_scores.values():
            assert s["wape"] >= 0


def test_summarize_reports_mean_mase_and_win_counts():
    series = parse_tsf(FIXTURE_PATH)
    scores = run_model_selection(series)
    summary = summarize(scores)
    assert summary["series_scored"] == len(scores)
    assert sum(summary["win_counts"].values()) == len(scores)
    assert all(v >= 0 for v in summary["mean_mase"].values())


def test_write_benchmark_doc_renders_tables(tmp_path):
    summary = {"series_scored": 2, "mean_mase": {"ADIDA": 0.9}, "win_counts": {"ADIDA": 2}}
    doc_path = tmp_path / "BENCHMARK.md"
    write_benchmark_doc(summary, doc_path=doc_path)
    text = doc_path.read_text()
    assert "ADIDA" in text
    assert "Series scored: 2" in text


def test_read_benchmark_summary_round_trips_write_benchmark_doc(tmp_path):
    summary = {"series_scored": 3, "mean_mase": {"ADIDA": 0.9, "TSB": 0.75}, "win_counts": {"ADIDA": 2, "TSB": 1}}
    doc_path = tmp_path / "BENCHMARK.md"
    write_benchmark_doc(summary, doc_path=doc_path)
    read_back = read_benchmark_summary(doc_path=doc_path)
    assert read_back == summary


def test_read_benchmark_summary_none_when_doc_missing(tmp_path):
    assert read_benchmark_summary(doc_path=tmp_path / "missing.md") is None


def test_load_benchmark_as_items_creates_bench_depot_and_items():
    series = parse_tsf(FIXTURE_PATH)
    load_benchmark_as_items(series)

    session = get_session()
    depot = session.query(Depot).filter_by(code="DPO-BENCH-01").one()
    items = session.query(Item).filter(Item.pl_number.like("PL-900%")).all()
    assert len(items) == 20
    issues = session.query(Issue).filter_by(depot_id=depot.id).all()
    assert len(issues) == sum(len(s["values"]) for s in series)

    # Re-create a clean DB afterwards so later test files in the same run
    # don't inherit this benchmark-only catalog.
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
