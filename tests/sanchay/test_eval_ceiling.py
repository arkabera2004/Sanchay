import datetime as dt

from accelerators.sanchay.eval.ceiling import _lognormal_mean, _ratio_by_depot_month, oracle_series

MONTH = dt.date(2026, 7, 1)  # a monsoon month


def _steady_params(level=100.0, season_amp=0.5, drift=0.0, level_shift_pct=0.0):
    return {
        "pattern": "Steady", "level": level, "season_amp": season_amp, "drift_per_month": drift,
        "fleet_coef": "0", "overhaul_coef": "0", "lumpy_p": "0", "lumpy_lot_mu": "0", "lumpy_lot_sigma": "0.5",
        "lumpy_overhaul_linked": "False", "level_shift_pct": level_shift_pct, "new_ratio": "1.0",
        "analog_pl": "", "analog_depot": "",
    }


def test_oracle_steady_hand_worked_monsoon_month():
    """level=100, season_amp=0.5, month in monsoon -> 100 * 1.5 = 150."""
    params = {("PL", "D"): _steady_params()}
    values = oracle_series(("PL", "D"), [MONTH], params, fleet_ratio={}, overhaul_ratio={}, stocked_since_by_key={}, shift_start=99)
    assert abs(values[0] - 150.0) < 1e-9


def test_oracle_steady_applies_level_shift_after_shift_start():
    params = {("PL", "D"): _steady_params(season_amp=0.0, level_shift_pct=0.2)}
    months = [dt.date(2026, 1, 1), dt.date(2026, 2, 1)]
    values = oracle_series(("PL", "D"), months, params, fleet_ratio={}, overhaul_ratio={}, stocked_since_by_key={}, shift_start=1)
    assert abs(values[0] - 100.0) < 1e-9
    assert abs(values[1] - 120.0) < 1e-9


def test_oracle_seasonal_scales_by_fleet_and_overhaul_ratio():
    params = {("PL", "D"): {
        "pattern": "Seasonal", "level": 100.0, "season_amp": 0.0, "drift_per_month": "0",
        "fleet_coef": 0.5, "overhaul_coef": 0.0, "lumpy_p": "0", "lumpy_lot_mu": "0", "lumpy_lot_sigma": "0.5",
        "lumpy_overhaul_linked": "False", "level_shift_pct": "0", "new_ratio": "1.0", "analog_pl": "", "analog_depot": "",
    }}
    non_monsoon = dt.date(2026, 1, 1)
    fleet_ratio = {("D", non_monsoon): 1.2}  # 20% above the depot's own average
    values = oracle_series(("PL", "D"), [non_monsoon], params, fleet_ratio=fleet_ratio, overhaul_ratio={}, stocked_since_by_key={}, shift_start=99)
    # season = 1 + 0*(-0.3) = 1; fleet multiplier = 1 + 0.5*(1.2-1) = 1.1 -> 100*1*1.1 = 110
    assert abs(values[0] - 110.0) < 1e-9


def test_oracle_lumpy_is_probability_times_mean_lot():
    params = {("PL", "D"): {
        "pattern": "Lumpy", "level": "0", "season_amp": "0", "drift_per_month": "0",
        "fleet_coef": "0", "overhaul_coef": "0", "lumpy_p": 0.2, "lumpy_lot_mu": 10.0, "lumpy_lot_sigma": 0.0,
        "lumpy_overhaul_linked": "False", "level_shift_pct": "0", "new_ratio": "1.0", "analog_pl": "", "analog_depot": "",
    }}
    values = oracle_series(("PL", "D"), [MONTH], params, fleet_ratio={}, overhaul_ratio={}, stocked_since_by_key={}, shift_start=99)
    # sigma=0 -> lognormal mean = mu itself = 10; 0.2 * 10 = 2.0
    assert abs(values[0] - 2.0) < 1e-9


def test_oracle_new_scales_its_analogs_own_oracle():
    analog_key, new_key = ("ANALOG", "D"), ("NEW", "D")
    params = {
        analog_key: _steady_params(level=100.0, season_amp=0.0),
        new_key: {
            "pattern": "New", "level": "0", "season_amp": "0", "drift_per_month": "0", "fleet_coef": "0",
            "overhaul_coef": "0", "lumpy_p": "0", "lumpy_lot_mu": "0", "lumpy_lot_sigma": "0.5",
            "lumpy_overhaul_linked": "False", "level_shift_pct": "0", "new_ratio": 0.5,
            "analog_pl": "ANALOG", "analog_depot": "D",
        },
    }
    values = oracle_series(new_key, [MONTH], params, fleet_ratio={}, overhaul_ratio={}, stocked_since_by_key={}, shift_start=99)
    assert abs(values[0] - 50.0) < 1e-9  # analog's 100 * new_ratio 0.5


def test_oracle_new_is_zero_before_stocked_since():
    analog_key, new_key = ("ANALOG", "D"), ("NEW", "D")
    params = {
        analog_key: _steady_params(level=100.0, season_amp=0.0),
        new_key: {
            "pattern": "New", "level": "0", "season_amp": "0", "drift_per_month": "0", "fleet_coef": "0",
            "overhaul_coef": "0", "lumpy_p": "0", "lumpy_lot_mu": "0", "lumpy_lot_sigma": "0.5",
            "lumpy_overhaul_linked": "False", "level_shift_pct": "0", "new_ratio": 1.0,
            "analog_pl": "ANALOG", "analog_depot": "D",
        },
    }
    values = oracle_series(new_key, [MONTH], params, fleet_ratio={}, overhaul_ratio={}, stocked_since_by_key={new_key: dt.date(2027, 1, 1)}, shift_start=99)
    assert values[0] == 0.0


def test_lognormal_mean_hand_worked():
    """mu=10, sigma=0 -> mean = 10 * exp(0) = 10."""
    assert abs(_lognormal_mean(10.0, 0.0) - 10.0) < 1e-9


def test_ratio_by_depot_month_hand_worked():
    rows = [
        {"depot_code": "D", "month": "2026-01-01", "wagons_based": "80"},
        {"depot_code": "D", "month": "2026-02-01", "wagons_based": "120"},
    ]
    ratios = _ratio_by_depot_month(rows, "wagons_based")
    # average = 100 -> ratios 0.8 and 1.2
    assert abs(ratios[("D", dt.date(2026, 1, 1))] - 0.8) < 1e-9
    assert abs(ratios[("D", dt.date(2026, 2, 1))] - 1.2) < 1e-9
