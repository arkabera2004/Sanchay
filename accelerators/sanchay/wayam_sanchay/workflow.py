"""weekly_run and nightly_cover_check workflows (core.Workflow + @step).
data_intake and demand_profiler are the first two steps (Board 4 steps
1-2); the rest of weekly_run/nightly_cover_check are filled in at Stage 5."""

from __future__ import annotations

import csv
import datetime as dt
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from core import Ctx, Workflow, step
from wayam_sanchay.analysis import DataIntakeError, check_freshness, store_reference_tables
from wayam_sanchay.backtest import accuracy as backtest_accuracy_score
from wayam_sanchay.backtest import accuracy_from_wape, rolling_origin_forecasts
from wayam_sanchay.cleaning import build_monthly_totals, cap_outliers, dedupe_issues, monthly_series_for_range, repair_stockout_months
from wayam_sanchay.confidence import confidence_band
from wayam_sanchay.forecasters.seasonal_categories import load_item_categories
from wayam_sanchay.forecasters.seasonal_challenger import safe_forecast_with_challenger
from wayam_sanchay.forecasters.seasonal_exog import load_fleet_holdings, load_overhaul_schedule
from wayam_sanchay.forecasters.seasonal_global import SeasonalPairInput, build_training_frame, save_models, train_global_models
from wayam_sanchay.planner import build_options, build_reasons
from wayam_sanchay.policy import (
    aac_proposed,
    daily_rate,
    days_of_cover,
    demand_qty,
    dues_on_time,
    exception_tags,
    expected_arrival,
    is_exception,
    max_cover_days_for_criticality,
    net_need,
    reorder_point,
    review_days_for_criticality,
    safety_stock,
    sd_daily_from_residuals,
    surplus_at_donor,
    transfer_qty,
    z_for_criticality,
)
from wayam_sanchay.profiling import (
    classify_pattern,
    detect_level_shift,
    monthly_seasonal_index,
    months_of_history,
    week_start_dates,
    weekly_net_demand,
)
from wayam_sanchay.purti import (
    build_lead_time_index,
    build_vendor_lead_time_index,
    latest_po_vendor_by_pair,
    lead_time_for_pair,
    load_po_lead_times,
    load_vendor_groups,
)
from wayam_sanchay.rules import safe_forecast
from wayam_sanchay.store import get_connection

FORECASTER_MAX_FALLBACK_SHARE = 0.05
HISTORY_MONTHS = 36
FORECASTER_PARALLEL_MIN_PAIRS = 50


def _history_months(as_of: dt.date, n: int = HISTORY_MONTHS) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


@step("data_intake")
def data_intake(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    check_freshness(data_path, as_of_date)
    counts = store_reference_tables(data_path)
    ctx.log("reference tables loaded", **counts)
    return {"data_dir": data_dir, "as_of": as_of, **counts}


@step("demand_profiler")
def demand_profiler(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    """Cleans each pair's monthly issue series (dedupe, stockout repair,
    outlier cap), labels its pattern, checks for a recent level shift from
    its UDM ledger, and persists both to sanchay_demand_monthly/profile."""
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    months = _history_months(as_of_date)

    issues_path = data_path / "imms_issues.csv"
    if not issues_path.exists():
        raise DataIntakeError(f"missing source file: {issues_path.name}")
    with issues_path.open(newline="") as f:
        deduped, n_dropped = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)

    ledger_by_pair: dict[tuple[str, str], list[dict]] = {}
    ledger_path = data_path / "udm_ledger.csv"
    if ledger_path.exists():
        with ledger_path.open(newline="") as f:
            for row in csv.DictReader(f):
                ledger_by_pair.setdefault((row["pl_number"], row["depot_code"]), []).append(row)

    days_at_zero_by_key: dict[tuple[str, str, str], int] = {}
    monthend_path = data_path / "imms_stock_monthend.csv"
    if monthend_path.exists():
        with monthend_path.open(newline="") as f:
            for row in csv.DictReader(f):
                days_at_zero_by_key[(row["pl_number"], row["depot_code"], row["month"])] = int(row["days_at_zero"])

    conn = get_connection()
    try:
        pairs = conn.execute("SELECT pl_number, depot_code FROM sanchay_item_depot").fetchall()
        for pair in pairs:
            key = (pair["pl_number"], pair["depot_code"])
            raw_series = monthly_series_for_range(totals.get(key, {}), months)
            days_at_zero = [days_at_zero_by_key.get((key[0], key[1], m.isoformat()), 0) for m in months]
            repaired, was_repaired = repair_stockout_months(raw_series, days_at_zero)
            label, adi, cv2, strength = classify_pattern(repaired, months=months)
            capped, was_capped = cap_outliers(repaired, pattern=label)

            for month, raw, cleaned, rep_flag, cap_flag in zip(months, raw_series, capped, was_repaired, was_capped, strict=True):
                conn.execute(
                    "INSERT OR REPLACE INTO sanchay_demand_monthly "
                    "(pl_number, depot_code, month, qty_raw, qty_cleaned, was_stockout_repaired, was_outlier_capped) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (key[0], key[1], month.isoformat(), raw, cleaned, int(rep_flag), int(cap_flag)),
                )

            shift_detected, shift_pct, shift_note = False, 0.0, "no udm_ledger rows for this pair"
            if key in ledger_by_pair:
                weekly = weekly_net_demand(ledger_by_pair[key], as_of_date)
                seasonal_index = monthly_seasonal_index(repaired, months)
                shift_detected, shift_pct, shift_note = detect_level_shift(weekly, week_start_dates(as_of_date), seasonal_index)

            conn.execute(
                "INSERT OR REPLACE INTO sanchay_profile "
                "(pl_number, depot_code, pattern_label, adi, cv2, seasonal_strength, months_of_history, "
                "level_shift_detected, level_shift_pct, level_shift_note) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    key[0], key[1], label, adi if adi != float("inf") else None, cv2, strength,
                    months_of_history(repaired), int(shift_detected), shift_pct, shift_note,
                ),
            )
        conn.commit()
    finally:
        conn.close()

    ctx.log("profiled pairs", profiled=len(pairs), issues_deduped=n_dropped)
    return {"profiled_pairs": len(pairs)}


_forecast_worker_ctx: dict = {}


def _init_forecast_worker(
    months: list[dt.date], seasonal_models: object, seasonal_frame: object, fleet: object, overhaul: object,
    item_categories: object, seasonal_pairs_by_key: dict, items_by_pl: dict,
    candidate_texts: dict, candidate_meta: dict, candidate_series: dict,
) -> None:
    """Runs once per worker process (ProcessPoolExecutor's initializer),
    not once per pair - the shared global Seasonal model and candidate
    pools would otherwise be re-pickled on every one of 2,840 tasks."""
    _forecast_worker_ctx.update(
        months=months, seasonal_models=seasonal_models, seasonal_frame=seasonal_frame,
        fleet=fleet, overhaul=overhaul, item_categories=item_categories,
        seasonal_pairs_by_key=seasonal_pairs_by_key, items_by_pl=items_by_pl,
        candidate_texts=candidate_texts, candidate_meta=candidate_meta, candidate_series=candidate_series,
    )


def _forecast_one_pair(key: tuple[str, str], label: str, series: list[float]) -> dict:
    """One pair's own forecast fit - the per-pair body of the
    `forecaster` step's old serial loop, unchanged, just made callable
    from a worker process so pairs can fit in parallel (S5S.03: this
    loop is ~99% of weekly_run's wall clock)."""
    ctx = _forecast_worker_ctx
    months = ctx["months"]

    if label == "Seasonal" and ctx["seasonal_models"] is not None:
        result, scores = safe_forecast_with_challenger(
            ctx["seasonal_pairs_by_key"][key], ctx["seasonal_models"], ctx["seasonal_frame"], ctx["fleet"], ctx["overhaul"], ctx["item_categories"],
        )
        is_fallback = result.model.startswith("fallback")
        winner_wape = (scores["lightgbm_wape"] if scores["winner"] == "lightgbm_quantile" else scores["sarima_wape"]) if scores else 1.0
        pair_accuracy = accuracy_from_wape(winner_wape)
        backtest_rows = [] if scores is None else scores["backtest_rows"]
    else:
        kwargs = {}
        if label == "New":
            item = ctx["items_by_pl"].get(key[0])
            item_text = f"{item['description']} {item['family']}" if item else ""
            item_meta = {"depot": key[1], "wagon_use": item["wagon_use"] if item else "", "family": item["family"] if item else "", "vendor_group": item["vendor_group"] if item else ""}
            kwargs = {
                "item_text": item_text, "item_meta": item_meta,
                "candidate_texts": ctx["candidate_texts"], "candidate_meta": ctx["candidate_meta"], "candidate_series": ctx["candidate_series"],
            }

        result = safe_forecast(series, months, label, horizon=12, **kwargs)
        is_fallback = result.model.startswith("fallback")

        backtest_rows = [] if is_fallback else rolling_origin_forecasts(series, months, label, **kwargs)
        pair_accuracy = 1.0
        if backtest_rows:
            pair_accuracy = backtest_accuracy_score([r["actual"] for r in backtest_rows], [r["forecast"] for r in backtest_rows])

    band = confidence_band(pair_accuracy, label)
    sd_daily = sd_daily_from_residuals(backtest_rows)

    aac_baseline = sum(series[-24:]) / min(24, len(series)) if series else 0.0
    if label == "Seasonal" and ctx["seasonal_models"] is not None:
        pair_months = ctx["seasonal_pairs_by_key"][key].months
        months_for_backtest = pair_months[len(pair_months) - len(backtest_rows):]
    else:
        months_for_backtest = [r["month"] for r in backtest_rows]
    backtest_out = [
        {"month": m.isoformat() if hasattr(m, "isoformat") else m, "actual": r["actual"], "forecast": r["forecast"], "aac_baseline": r.get("aac_baseline", aac_baseline)}
        for m, r in zip(months_for_backtest, backtest_rows, strict=True)
    ]

    return {
        "key": key, "model": result.model, "is_fallback": is_fallback,
        "horizon_months": result.horizon_months, "q10": result.q10, "q50": result.q50, "q90": result.q90,
        "band": band, "sd_daily": sd_daily, "pair_accuracy": pair_accuracy, "drivers": result.drivers,
        "backtest": backtest_out,
    }


@step("forecaster")
def forecaster(ctx: Ctx, data_dir: str, as_of: str, pairs_limit: int | None = None, **_: object) -> dict:
    """Forecasts every pair by its own pattern_label (S4.01-S4.13,
    S4R.05-14 for Seasonal's global model), bands confidence from a
    full 12-origin backtest (the global model's own backtest
    scores, for Seasonal), and persists to sanchay_forecast. A pair
    whose profile (S5R.06) flagged a recent level shift has every
    quantile scaled by (1 + level_shift_pct) - the UDM-issues signal
    detects a rate change weeks before it shows up in a full month of
    history, so the forecast's own level is nudged to the already-
    detected new rate rather than waiting for the model to catch up.
    Fails the run if more than FORECASTER_MAX_FALLBACK_SHARE of pairs
    needed the naive fallback - `pairs_limit` exists only so tests
    don't have to forecast all 2,840 pairs; a real run never passes it."""
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    months = _history_months(as_of_date)

    conn = get_connection()
    try:
        profiles = conn.execute(
            "SELECT pl_number, depot_code, pattern_label, level_shift_detected, level_shift_pct FROM sanchay_profile "
            "ORDER BY pl_number, depot_code"
        ).fetchall()
        if pairs_limit is not None:
            profiles = profiles[:pairs_limit]
        level_shift_factor_by_key = {
            (r["pl_number"], r["depot_code"]): 1.0 + r["level_shift_pct"] for r in profiles if r["level_shift_detected"]
        }

        items_by_pl = {row["pl_number"]: dict(row) for row in conn.execute("SELECT pl_number, description, family, wagon_use, vendor_group FROM sanchay_items")}
        monthly_rows = conn.execute("SELECT pl_number, depot_code, month, qty_cleaned FROM sanchay_demand_monthly ORDER BY month").fetchall()
        series_by_key: dict[tuple[str, str], list[float]] = {}
        for row in monthly_rows:
            series_by_key.setdefault((row["pl_number"], row["depot_code"]), []).append(row["qty_cleaned"])

        candidate_texts, candidate_meta, candidate_series = {}, {}, {}
        for pl, depot, label in ((r["pl_number"], r["depot_code"], r["pattern_label"]) for r in profiles):
            if label != "New" and pl in items_by_pl:
                item = items_by_pl[pl]
                candidate_texts[f"{pl}|{depot}"] = f"{item['description']} {item['family']}"
                candidate_meta[f"{pl}|{depot}"] = {"depot": depot, "wagon_use": item["wagon_use"], "family": item["family"], "vendor_group": item["vendor_group"]}
                candidate_series[f"{pl}|{depot}"] = series_by_key.get((pl, depot), [])

        # Seasonal is the one pattern Board 4 asks for a single model
        # shared across every pair, so it's trained once here, not
        # inside the per-pair loop below.
        seasonal_rows = [r for r in profiles if r["pattern_label"] == "Seasonal"]
        seasonal_models = seasonal_frame = fleet = overhaul = item_categories = None
        if seasonal_rows:
            fleet, overhaul, item_categories = load_fleet_holdings(data_path), load_overhaul_schedule(data_path), load_item_categories(data_path)
            seasonal_pairs = [
                SeasonalPairInput(pl_number=r["pl_number"], depot=r["depot_code"], months=months, series=series_by_key.get((r["pl_number"], r["depot_code"]), []))
                for r in seasonal_rows
            ]
            seasonal_frame = build_training_frame(seasonal_pairs, fleet, overhaul, item_categories)
            seasonal_models = train_global_models(seasonal_frame)
            save_models(seasonal_models, seasonal_frame)
        seasonal_pairs_by_key = {(p.pl_number, p.depot): p for p in seasonal_pairs} if seasonal_rows else {}

        fallback_count = 0
        results_by_key: dict[tuple[str, str], dict] = {}
        init_args = (months, seasonal_models, seasonal_frame, fleet, overhaul, item_categories, seasonal_pairs_by_key, items_by_pl, candidate_texts, candidate_meta, candidate_series)
        if len(profiles) >= FORECASTER_PARALLEL_MIN_PAIRS:
            with ProcessPoolExecutor(initializer=_init_forecast_worker, initargs=init_args) as executor:
                futures = {
                    executor.submit(_forecast_one_pair, (row["pl_number"], row["depot_code"]), row["pattern_label"], series_by_key.get((row["pl_number"], row["depot_code"]), [])): (row["pl_number"], row["depot_code"])
                    for row in profiles
                }
                for future in as_completed(futures):
                    res = future.result()
                    results_by_key[res["key"]] = res
        else:
            # Below the threshold, ProcessPoolExecutor's own worker-spawn
            # overhead (seconds) costs more than it saves - run in-process
            # instead. Every pairs_limit test in this suite lands here.
            _init_forecast_worker(*init_args)
            for row in profiles:
                key = (row["pl_number"], row["depot_code"])
                results_by_key[key] = _forecast_one_pair(key, row["pattern_label"], series_by_key.get(key, []))

        for row in profiles:
            key = (row["pl_number"], row["depot_code"])
            res = results_by_key[key]
            fallback_count += int(res["is_fallback"])

            shift_factor = level_shift_factor_by_key.get(key, 1.0)
            for month, q10, q50, q90 in zip(res["horizon_months"], res["q10"], res["q50"], res["q90"], strict=True):
                conn.execute(
                    "INSERT OR REPLACE INTO sanchay_forecast (pl_number, depot_code, month, model, q10, q50, q90, confidence_band, is_fallback) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (key[0], key[1], month.isoformat(), res["model"], q10 * shift_factor, q50 * shift_factor, q90 * shift_factor, res["band"], int(res["is_fallback"])),
                )
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_demand_stats (pl_number, depot_code, sd_daily, pair_accuracy, drivers_json) VALUES (?,?,?,?,?)",
                (key[0], key[1], res["sd_daily"], res["pair_accuracy"], json.dumps(res["drivers"])),
            )
            for b in res["backtest"]:
                conn.execute(
                    "INSERT OR REPLACE INTO sanchay_backtest (pl_number, depot_code, month, actual, forecast, aac_baseline) VALUES (?,?,?,?,?,?)",
                    (key[0], key[1], b["month"], b["actual"], b["forecast"], b["aac_baseline"]),
                )
        conn.commit()
    finally:
        conn.close()

    fallback_share = fallback_count / len(profiles) if profiles else 0.0
    if fallback_share > FORECASTER_MAX_FALLBACK_SHARE:
        raise RuntimeError(f"{fallback_share:.1%} of pairs needed the fallback forecaster (> {FORECASTER_MAX_FALLBACK_SHARE:.0%} limit)")

    ctx.log("forecasted pairs", forecasted=len(profiles), fallback=fallback_count)
    return {"forecasted_pairs": len(profiles), "fallback_pairs": fallback_count}


@step("stock_policy")
def stock_policy(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    """Board 3's own numbers (S5.01-S5.11) per pair - daily_rate,
    safety_stock, reorder_point, aac_proposed - from the forecast,
    Purti's lead time, and policy.json. Reads the forecaster step's own
    output (sanchay_forecast, sanchay_demand_stats), so it must run
    after it. Days of cover, exceptions and donor surplus are
    `cover_monitor`'s own job, not this step's (Board 3 names them as
    two separate steps)."""
    data_path = Path(data_dir)
    with (data_path / "policy.json").open() as f:
        policy = json.load(f)

    po_rows = load_po_lead_times(data_path)
    vendor_groups = load_vendor_groups(data_path)
    latest_po_vendor = latest_po_vendor_by_pair(data_path)

    conn = get_connection()
    try:
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        vendor_lead_time_index = build_vendor_lead_time_index(po_rows, items_by_pl)
        lead_time_index = build_lead_time_index(po_rows, vendor_groups, items_by_pl)
        sd_daily_by_key = {(r["pl_number"], r["depot_code"]): r["sd_daily"] for r in conn.execute("SELECT pl_number, depot_code, sd_daily FROM sanchay_demand_stats")}

        forecast_by_key: dict[tuple[str, str], list[tuple[dt.date, float, str]]] = {}
        for r in conn.execute("SELECT pl_number, depot_code, month, q50, confidence_band FROM sanchay_forecast ORDER BY month"):
            key = (r["pl_number"], r["depot_code"])
            forecast_by_key.setdefault(key, []).append((dt.date.fromisoformat(r["month"]), r["q50"], r["confidence_band"]))

        pairs = 0
        for key, horizon in forecast_by_key.items():
            pl = key[0]
            item = items_by_pl.get(pl)
            if item is None or not horizon:
                continue
            next_month_q50 = horizon[0][1]
            next_12_q50 = [v for _, v, _ in horizon[:12]]
            sd_daily = sd_daily_by_key.get(key, 0.0)

            rate = daily_rate(next_month_q50)
            vendor_name = latest_po_vendor.get(key, "")
            lt = lead_time_for_pair(vendor_name, item["vendor_group"], item["family"], vendor_lead_time_index, lead_time_index)
            z = z_for_criticality(item["criticality"], policy)
            stock_safety = safety_stock(z, lt["mean_days"], sd_daily, rate, lt["sd_days"])
            max_cover = max_cover_days_for_criticality(item["criticality"], policy)
            rop = reorder_point(rate, lt["mean_days"], stock_safety, max_cover)
            aac = aac_proposed(next_12_q50, item["pack_size"])

            conn.execute(
                "INSERT OR REPLACE INTO sanchay_stock_policy (pl_number, depot_code, daily_rate, days_of_cover, "
                "lead_time_days, sd_lead_time_days, lead_time_source, late_share, sd_daily, safety_stock, reorder_point, "
                "aac_proposed, on_hand, dues_on_time, is_exception, exception_tags, surplus_at_donor) "
                "VALUES (?,?,?,0,?,?,?,?,?,?,?,?,0,0,0,'',0)",
                (
                    key[0], key[1], rate, lt["mean_days"], lt["sd_days"],
                    lt["source"], lt["late_share"], sd_daily, stock_safety, rop, aac,
                ),
            )
            pairs += 1
        conn.commit()
    finally:
        conn.close()

    ctx.log("stock policy computed", pairs=pairs)
    return {"pairs": pairs}


def _transfer_possible(own_depot: str, pl: str, surplus_by_pl: dict[str, list[tuple[str, float]]], pack_size: int) -> bool:
    """True only if another depot holding this PL has surplus enough
    to fill at least one pack - a donor with less than a pack of
    surplus can't actually transfer anything (Board 3's "transfer
    possible" should be rare, not on every exception)."""
    threshold = max(pack_size, 0)
    return any(depot != own_depot and surplus >= threshold for depot, surplus in surplus_by_pl.get(pl, []))


@step("cover_monitor")
def cover_monitor(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    """Days of cover, exceptions and donor surplus (Board 3 S5.10) per
    pair, from stock_policy's own output plus current stock and open
    orders - must run after `stock_policy`."""
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    with (data_path / "policy.json").open() as f:
        policy = json.load(f)

    conn = get_connection()
    try:
        policy_by_key = {(r["pl_number"], r["depot_code"]): dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")}
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        forecast_confidence_by_key = {
            (r["pl_number"], r["depot_code"]): r["confidence_band"]
            for r in conn.execute("SELECT pl_number, depot_code, MIN(month) AS month, confidence_band FROM sanchay_forecast GROUP BY pl_number, depot_code")
        }
        on_hand_by_key = {(r["pl_number"], r["depot_code"]): r["on_hand"] for r in conn.execute("SELECT pl_number, depot_code, on_hand FROM sanchay_stock_today")}

        open_orders_by_key: dict[tuple[str, str], list[dict]] = {}
        for r in conn.execute("SELECT pl_number, depot_code, promised_on, qty FROM sanchay_orders WHERE status = 'open'"):
            key = (r["pl_number"], r["depot_code"])
            open_orders_by_key.setdefault(key, []).append({"promised_on": dt.date.fromisoformat(r["promised_on"]), "qty": r["qty"]})

        # Pass 1: every per-pair number except transfer_possible, which
        # needs every pair's own surplus known first.
        base = {}
        for key, row in policy_by_key.items():
            pl, depot = key
            item = items_by_pl.get(pl)
            if item is None:
                continue
            rate = row["daily_rate"]
            on_hand = on_hand_by_key.get(key, 0.0)
            cover = days_of_cover(on_hand, rate)
            window_days = row["lead_time_days"] + review_days_for_criticality(item["criticality"], policy)
            dues = dues_on_time(open_orders_by_key.get(key, []), as_of_date, window_days, row["late_share"])
            exc = is_exception(on_hand, dues, row["reorder_point"])
            surplus = surplus_at_donor(on_hand, row["reorder_point"], rate, cover)
            base[key] = {
                "pl": pl, "depot": depot, "on_hand": on_hand, "cover": cover, "dues": dues, "is_exception": exc,
                "surplus": surplus, "criticality": item["criticality"],
                "confidence_band": forecast_confidence_by_key.get(key, "High"),
            }

        surplus_by_pl: dict[str, list[tuple[str, float]]] = {}
        for row in base.values():
            if row["surplus"] > 0:
                surplus_by_pl.setdefault(row["pl"], []).append((row["depot"], row["surplus"]))

        exception_count = 0
        for key, row in base.items():
            transfer_possible = _transfer_possible(row["depot"], row["pl"], surplus_by_pl, items_by_pl[row["pl"]]["pack_size"])
            tags = exception_tags(row["cover"], row["criticality"], row["dues"], transfer_possible, row["confidence_band"]) if row["is_exception"] else []
            exception_count += int(row["is_exception"])
            conn.execute(
                "UPDATE sanchay_stock_policy SET days_of_cover = ?, on_hand = ?, dues_on_time = ?, "
                "is_exception = ?, exception_tags = ?, surplus_at_donor = ? WHERE pl_number = ? AND depot_code = ?",
                (row["cover"], row["on_hand"], row["dues"], int(row["is_exception"]), ",".join(tags), row["surplus"], key[0], key[1]),
            )
        conn.commit()
    finally:
        conn.close()

    ctx.log("cover monitored", pairs=len(base), exceptions=exception_count)
    return {"pairs": len(base), "exceptions": exception_count}


@step("recoupment_planner")
def recoupment_planner(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    """Drafts a recoupment proposal for every exception the stock_policy
    step flagged (Board 3 S5.12-S5.13): net_need -> demand_qty, the
    best real donor's surplus -> transfer_qty, Sankalp's 3 priced
    options, and sourced reasons - then pauses the run for a stores
    officer's decision (S5.14)."""
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    with (data_path / "policy.json").open() as f:
        policy = json.load(f)

    conn = get_connection()
    try:
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        policy_rows = {(r["pl_number"], r["depot_code"]): dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")}
        exceptions = [row for row in policy_rows.values() if row["is_exception"]]

        donors_by_pl: dict[str, list[tuple[str, float]]] = {}
        for row in policy_rows.values():
            if row["surplus_at_donor"] > 0:
                donors_by_pl.setdefault(row["pl_number"], []).append((row["depot_code"], row["surplus_at_donor"]))

        open_orders_by_key: dict[tuple[str, str], list[dt.date]] = {}
        for r in conn.execute("SELECT pl_number, depot_code, promised_on FROM sanchay_orders WHERE status = 'open'"):
            open_orders_by_key.setdefault((r["pl_number"], r["depot_code"]), []).append(dt.date.fromisoformat(r["promised_on"]))

        proposal_ids = []
        for row in exceptions:
            pl, depot = row["pl_number"], row["depot_code"]
            item = items_by_pl.get(pl)
            if item is None:
                continue

            existing = conn.execute(
                "SELECT id, status FROM sanchay_proposal WHERE pl_number = ? AND depot_code = ? ORDER BY id DESC LIMIT 1",
                (pl, depot),
            ).fetchone()
            if existing is not None:
                if existing["status"] == "pending":
                    proposal_ids.append(existing["id"])
                continue  # already drafted (decided or still pending) - resuming a paused run must not redraft it

            review_days = review_days_for_criticality(item["criticality"], policy)
            window_days = row["lead_time_days"] + review_days
            forecast_over_window = row["daily_rate"] * window_days
            need = net_need(forecast_over_window, row["safety_stock"], row["on_hand"], row["dues_on_time"])
            demand = demand_qty(need, item["pack_size"], row["aac_proposed"])

            donor_candidates = [(d, s) for d, s in donors_by_pl.get(pl, []) if d != depot]
            transfer, donor_depot = 0.0, None
            if donor_candidates:
                donor_depot, donor_surplus = max(donor_candidates, key=lambda pair: pair[1])
                transfer = transfer_qty(donor_surplus, max(need, 0.0), item["pack_size"])

            open_po_arrival_days = None
            promised_dates = open_orders_by_key.get((pl, depot))
            if promised_dates:
                earliest_arrival = min(expected_arrival(d, row["late_share"]) for d in promised_dates)
                open_po_arrival_days = (earliest_arrival - as_of_date).days

            options = build_options(
                transfer, demand, item["unit_rate_rs"], item["pack_size"], row["days_of_cover"], row["lead_time_days"], row["sd_lead_time_days"],
                open_po_arrival_days=open_po_arrival_days,
            )
            reasons = build_reasons(pl, depot, row["on_hand"], row["daily_rate"], row["lead_time_days"], row["lead_time_source"], row["dues_on_time"])

            cur = conn.execute(
                "INSERT INTO sanchay_proposal (pl_number, depot_code, transfer_qty, transfer_from_depot, demand_qty, status, created_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (pl, depot, transfer, donor_depot, demand, "pending", as_of_date.isoformat()),
            )
            proposal_id = cur.lastrowid
            proposal_ids.append(proposal_id)
            for opt in options:
                conn.execute(
                    "INSERT INTO sanchay_proposal_option (proposal_id, label, days_without_stock_low, days_without_stock_high, "
                    "cost_now, wagons_held_up, risk, recommended) VALUES (?,?,?,?,?,?,?,?)",
                    (proposal_id, opt.label, opt.days_without_stock_low, opt.days_without_stock_high, opt.cost_now, opt.wagons_held_up, opt.risk, int(opt.recommended)),
                )
            for reason in reasons:
                conn.execute(
                    "INSERT INTO sanchay_proposal_reason (proposal_id, source, text, record_ref) VALUES (?,?,?,?)",
                    (proposal_id, reason["source"], reason["text"], reason["record_ref"]),
                )
        conn.commit()
    finally:
        conn.close()

    ctx.log("recoupment proposals drafted", proposals=len(proposal_ids))
    if proposal_ids:
        ctx.needs_you(type="consent", required_role="stores_officer", payload={"proposal_ids": proposal_ids})
    return {"proposals": len(proposal_ids)}


# S5.15/S5R.05's two workflows, the real 6-step chain (board 3 names
# stock_policy, cover_monitor, recoupment_planner as three separate
# steps, matching the weekly-run screen's 6 step cards).
weekly_run = Workflow(
    [data_intake, demand_profiler, forecaster, stock_policy, cover_monitor, recoupment_planner], kind="weekly_run",
)

# Reuses the last weekly run's own forecast and stock_policy numbers
# (neither is touched here) - only stock/orders are refreshed before
# re-checking cover and re-planning.
nightly_cover_check = Workflow([data_intake, cover_monitor, recoupment_planner], kind="nightly_cover_check")
