"""S5R.01: calibrates the final `imms_stock_today.csv` snapshot so the
default policy, computed from the generator's own TRUE parameters (true
demand rate, true vendor lead time - never through Sanchay's forecaster
or Purti), produces exactly 14 exceptions on the as-of date: 3 under 30
days of cover, 5 safety items, 4 with a real transfer possible, 2 low
confidence (Board 5's own "checks the generator runs on itself"). Only
the final on-hand snapshot is adjusted - the 36-month history,
stockouts and AAC-on-record are untouched.
"""

from __future__ import annotations

import datetime as dt
import random

from wayam_sanchay.policy import (
    daily_rate,
    days_of_cover,
    dues_on_time,
    is_exception,
    max_cover_days_for_criticality,
    reorder_point,
    review_days_for_criticality,
    safety_stock,
    surplus_at_donor,
    z_for_criticality,
)

from genlib.demand import _season_multiplier
from genlib.policy import POLICY

TARGET_COUNTS = {"under 30 days": 3, "safety": 5, "transfer possible": 4, "low confidence": 2}
SAFE_MARGIN_DAYS = 10  # how far above the true reorder point a non-target pair is bumped to -
# kept small so bumping a pair out of exception doesn't accidentally push its
# own cover past the 120-day donor threshold and contaminate another pair's
# transfer-possible classification


class PairTrueStats:
    __slots__ = ("L", "key", "late_share", "rate", "review_days", "rop", "sd_L")

    def __init__(self, key, rate, L, sd_L, late_share, rop, review_days):
        self.key, self.rate, self.L, self.sd_L = key, rate, L, sd_L
        self.late_share, self.rop, self.review_days = late_share, rop, review_days


def _true_last_month_rate(
    key: tuple[str, str], months: list[dt.date], params: dict, fleet_ratio: dict, overhaul_ratio: dict,
    stocked_since_by_key: dict, shift_start: int, _depth: int = 0,
) -> float:
    """The noise-free expected demand for `months[-1]` - the same
    deterministic mean `genlib.demand.simulate_monthly_demand` draws
    its Poisson/lognormal/Bernoulli values around, native to genlib so
    this self-check never depends on anything outside the generator."""
    p = params[key]
    i = len(months) - 1
    month = months[i]
    depot = key[1]
    shift_mult = (1 + p.level_shift_pct) if i >= shift_start else 1.0

    if p.pattern == "Steady":
        level = p.level * (1 + p.drift_per_month * i)
        return max(0.0, level * _season_multiplier(month, p.season_amp) * shift_mult)
    if p.pattern == "Seasonal":
        season = 1 + p.season_amp * (1 if month.month in (7, 8, 9) else -0.3)
        fleet_r = fleet_ratio.get((depot, month), 1.0)
        overhaul_r = overhaul_ratio.get((depot, month), 1.0)
        return max(0.0, p.level * season * (1 + p.fleet_coef * (fleet_r - 1)) * (1 + p.overhaul_coef * (overhaul_r - 1)) * shift_mult)
    if p.pattern == "Lumpy":
        overhaul_r = overhaul_ratio.get((depot, month), 1.0)
        p_issue = min(p.lumpy_p * (1.3 if p.lumpy_overhaul_linked and overhaul_r > 1.2 else 1.0), 0.95)
        mean_lot = p.lumpy_lot_mu * (2.718281828 ** (p.lumpy_lot_sigma**2 / 2)) if p.lumpy_lot_mu > 0 else 0.0
        return p_issue * mean_lot * shift_mult
    # New
    if p.analog_key is None or p.analog_key not in params or _depth > 5:
        return 0.0
    analog_rate = _true_last_month_rate(p.analog_key, months, params, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start, _depth + 1)
    stocked_since = stocked_since_by_key.get(key)
    if stocked_since is not None and month < stocked_since:
        return 0.0
    return analog_rate * p.new_ratio


def _true_stats(key, item, vendor, months, params, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start) -> PairTrueStats:
    rate = daily_rate(_true_last_month_rate(key, months, params, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start))
    if vendor:
        L, sd_L, late_share = vendor.mean_lead_time_days, vendor.lead_time_spread_days, vendor.late_share
    else:
        L, sd_L, late_share = 45.0, 9.0, 0.15
    z = z_for_criticality(item.criticality, POLICY)
    sd_daily_true = rate * 0.15
    ss = safety_stock(z, L, sd_daily_true, rate, sd_L)
    max_cover = max_cover_days_for_criticality(item.criticality, POLICY)
    rop = reorder_point(rate, L, ss, max_cover)
    review_days = review_days_for_criticality(item.criticality, POLICY)
    return PairTrueStats(key, rate, L, sd_L, late_share, rop, review_days)


def _latest_po_vendor(orders) -> dict[tuple[str, str], str]:
    latest: dict[tuple[str, str], tuple[dt.date, str]] = {}
    for o in orders:
        key = (o.pl_number, o.depot_code)
        if key not in latest or o.ordered_on > latest[key][0]:
            latest[key] = (o.ordered_on, o.vendor_name)
    return {k: v[1] for k, v in latest.items()}


def _open_orders_by_key(orders) -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for o in orders:
        if o.status == "open":
            out.setdefault((o.pl_number, o.depot_code), []).append({"promised_on": o.promised_on, "qty": o.qty})
    return out


def count_true_exceptions(
    sim, pairs, items, vendors, params, fleet_ratio, overhaul_ratio, months, shift_start,
) -> tuple[int, dict[str, int]]:
    """A fresh, full scan of every pair's true-parameter exception
    status (after calibration) - the self-check Board 5 asks for.
    Category priority: low confidence (New/Lumpy pattern) > transfer
    possible (a real donor - another depot of the same item with
    surplus_at_donor > 0 under true parameters) > safety (safety/vital
    criticality) > under 30 days of cover (whatever's left). The hero
    pair itself is excluded - board 5 lists "Hero shortage" as its own
    separate planted case, distinct from the 14-pair exception queue,
    even though it's a true exception by the same formula."""
    from genlib.planted import HERO_DEPOT, HERO_PL

    items_by_pl = {i.pl_number: i for i in items}
    vendors_by_name = {v.name: v for v in vendors}
    stocked_since_by_key = {(p.pl_number, p.depot_code): p.stocked_since for p in pairs}
    as_of = months[-1]
    latest_po_vendor = _latest_po_vendor(sim.orders)
    open_orders = _open_orders_by_key(sim.orders)

    pairs_by_pl: dict[str, list[str]] = {}
    for p in pairs:
        pairs_by_pl.setdefault(p.pl_number, []).append(p.depot_code)

    def stats_for(key: tuple[str, str]) -> PairTrueStats | None:
        item = items_by_pl.get(key[0])
        if item is None or key not in params:
            return None
        vendor = vendors_by_name.get(latest_po_vendor.get(key))
        return _true_stats(key, item, vendor, months, params, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start)

    def has_real_donor(pl: str, exclude_depot: str) -> bool:
        for depot in pairs_by_pl.get(pl, []):
            if depot == exclude_depot:
                continue
            donor_key = (pl, depot)
            donor_s = stats_for(donor_key)
            if donor_s is None:
                continue
            donor_on_hand = sim.stock_today.get(donor_key, 0.0)
            donor_cover = days_of_cover(donor_on_hand, donor_s.rate)
            if surplus_at_donor(donor_on_hand, donor_s.rop, donor_s.rate, donor_cover) > 0:
                return True
        return False

    breakdown = {"under 30 days": 0, "safety": 0, "transfer possible": 0, "low confidence": 0}
    total = 0
    for p in pairs:
        key = (p.pl_number, p.depot_code)
        if key == (HERO_PL, HERO_DEPOT):
            continue
        s = stats_for(key)
        if s is None:
            continue
        on_hand = sim.stock_today.get(key, 0.0)
        dues = dues_on_time(open_orders.get(key, []), as_of, s.L + s.review_days, s.late_share)
        if not is_exception(on_hand, dues, s.rop):
            continue
        total += 1
        item = items_by_pl[p.pl_number]
        cover = days_of_cover(on_hand, s.rate)
        if p.pattern in ("New", "Lumpy"):
            category = "low confidence"
        elif has_real_donor(p.pl_number, p.depot_code):
            category = "transfer possible"
        elif item.criticality in ("safety", "vital"):
            category = "safety"
        elif cover < 30:
            category = "under 30 days"
        else:
            category = "transfer possible"
        breakdown[category] += 1
    return total, breakdown


def calibrate_true_exceptions(
    sim, pairs, items, vendors, params, fleet_ratio, overhaul_ratio, months, shift_start, rng: random.Random,
) -> list[tuple[str, str, str]]:
    """Mutates `sim.stock_today` in place. Returns the final 14
    (pl_number, depot_code, category) list."""
    from genlib.planted import DONOR_PAIRS, HERO_DEPOT, HERO_DONOR_DEPOT, HERO_PL, NAMED_ITEMS

    items_by_pl = {i.pl_number: i for i in items}
    vendors_by_name = {v.name: v for v in vendors}
    stocked_since_by_key = {(p.pl_number, p.depot_code): p.stocked_since for p in pairs}
    pairs_by_pl: dict[str, list[str]] = {}
    for p in pairs:
        pairs_by_pl.setdefault(p.pl_number, []).append(p.depot_code)
    as_of = months[-1]

    latest_po_vendor = _latest_po_vendor(sim.orders)
    open_orders = _open_orders_by_key(sim.orders)

    def stats_for(key: tuple[str, str]) -> PairTrueStats | None:
        item = items_by_pl.get(key[0])
        if item is None or key not in params:
            return None
        vendor = vendors_by_name.get(latest_po_vendor.get(key))
        return _true_stats(key, item, vendor, months, params, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start)

    def is_true_exception(key: tuple[str, str], s: PairTrueStats) -> tuple[bool, float, float]:
        on_hand = sim.stock_today.get(key, 0.0)
        dues = dues_on_time(open_orders.get(key, []), as_of, s.L + s.review_days, s.late_share)
        cover = days_of_cover(on_hand, s.rate)
        return is_exception(on_hand, dues, s.rop), cover, dues

    # --- choose the 14 targets -------------------------------------------------
    named_by_pl = {pl: (family, pattern, depot) for pl, _desc, family, _crit, _rate, pattern, depot in NAMED_ITEMS}
    donor_targets = {pl for pl, _depot, _cover in DONOR_PAIRS if pl != HERO_PL}  # 3020 4411, 3050 0932

    targets: list[tuple[str, str, str]] = []
    # Low confidence: the two already-Lumpy named items (board 5's own "Lumpy, low confidence" case + the Elastomeric pad).
    for pl in ("3040 1120", "3080 5513"):
        depot = named_by_pl[pl][2]
        targets.append((pl, depot, "low confidence"))
    # Transfer possible: the two already-planted donor relationships.
    for pl in sorted(donor_targets):
        depot = named_by_pl[pl][2]
        targets.append((pl, depot, "transfer possible"))
    # Safety: the named Roller bearing, plus 4 more safety/vital pairs with a long true lead time (>45 days)
    # so a near-reorder-point stock level still clears 30 days of cover.
    targets.append(("3010 2308", named_by_pl["3010 2308"][2], "safety"))

    already_targeted_pls = {t[0] for t in targets} | {HERO_PL}
    new_donor_pairs: list[tuple[str, str, str, float]] = []  # (pl, donor_depot, target_depot, surplus_days)

    def _no_sibling_is_structurally_a_donor(pl: str, home_depot: str, max_cover_days: float) -> bool:
        """True only if every OTHER depot of this item could in
        principle be suppressed below the 120-day donor gate without
        dropping below its own reorder point - some items' reorder
        point alone already implies more than 120 days of cover (very
        long lead time or high safety stock), which makes "no real
        donor anywhere" structurally impossible for them."""
        for sibling_depot in pairs_by_pl.get(pl, []):
            if sibling_depot == home_depot:
                continue
            s = stats_for((pl, sibling_depot))
            if s is None or s.rate <= 0:
                continue
            if s.rop / s.rate > max_cover_days:
                return False
        return True

    def pick_candidates(
        n: int, *, criticality_in: tuple[str, ...] | None, pattern_not_in: tuple[str, ...],
        lead_time_min: float | None, lead_time_max: float | None, require_no_structural_donor: bool = False,
    ) -> list[tuple[str, str]]:
        pool = [
            p for p in pairs
            if p.pl_number not in already_targeted_pls and p.pattern not in pattern_not_in
            and (criticality_in is None or items_by_pl[p.pl_number].criticality in criticality_in)
        ]
        rng.shuffle(pool)
        chosen = []
        for p in pool:
            key = (p.pl_number, p.depot_code)
            s = stats_for(key)
            if s is None or s.rate <= 0:
                continue
            if lead_time_min is not None and s.L < lead_time_min:
                continue
            if lead_time_max is not None and s.L > lead_time_max:
                continue
            if require_no_structural_donor and not _no_sibling_is_structurally_a_donor(p.pl_number, p.depot_code, 110.0):
                continue
            dues = dues_on_time(open_orders.get(key, []), as_of, s.L + s.review_days, s.late_share)
            if dues > s.rop * 0.2:
                continue  # a big open order due soon would mask the shortage regardless of on_hand
            chosen.append((p.pl_number, p.depot_code))
            already_targeted_pls.add(p.pl_number)
            if len(chosen) == n:
                break
        return chosen

    for pl, depot in pick_candidates(4, criticality_in=("safety", "vital"), pattern_not_in=("New", "Lumpy"), lead_time_min=45.0, lead_time_max=90.0, require_no_structural_donor=True):
        targets.append((pl, depot, "safety"))

    for pl, depot in pick_candidates(2, criticality_in=("desirable", "essential"), pattern_not_in=("New", "Lumpy"), lead_time_min=None, lead_time_max=None):
        donor_depot_choices = [d for d in pairs_by_pl[pl] if d != depot]
        donor_depot = rng.choice(donor_depot_choices)
        targets.append((pl, depot, "transfer possible"))
        new_donor_pairs.append((pl, donor_depot, depot, 130.0))

    for pl, depot in pick_candidates(3, criticality_in=("essential", "desirable"), pattern_not_in=("New", "Lumpy", "Seasonal"), lead_time_min=None, lead_time_max=None, require_no_structural_donor=True):
        targets.append((pl, depot, "under 30 days"))

    # --- suppress every true exception that is not a chosen target -------------
    # Never touch the hero pair, its own planted donor, or any existing/new
    # donor depot - their on_hand is asserted exactly elsewhere (the hero
    # checks) or deliberately set to a real surplus (the donor relationships).
    protected_keys = {(HERO_PL, HERO_DEPOT), (HERO_PL, HERO_DONOR_DEPOT)}
    for pl, donor_depot, _cover in DONOR_PAIRS:
        protected_keys.add((pl, donor_depot))
    target_keys = {(t[0], t[1]) for t in targets}

    for p in pairs:
        key = (p.pl_number, p.depot_code)
        if key in target_keys or key in protected_keys:
            continue
        s = stats_for(key)
        if s is None:
            continue
        exc, _cover, dues = is_true_exception(key, s)
        if exc:
            sim.stock_today[key] = s.rop - dues + s.rate * SAFE_MARGIN_DAYS

    # --- plant the donors for the 2 new transfer-possible pairs -----------------
    for pl, donor_depot, _target_depot, surplus_days in new_donor_pairs:
        donor_key = (pl, donor_depot)
        s = stats_for(donor_key)
        if s is not None:
            sim.stock_today[donor_key] = s.rop + s.rate * surplus_days

    # --- make sure the two already-planted donor relationships (not the
    # hero's) are real surpluses under the TRUE formula too - their old
    # "95/100 days of cover" figures were sized against the old AAC-based
    # reorder point, not this one, and can land short of it. ------------------
    for pl, donor_depot, _old_cover_days in DONOR_PAIRS:
        if pl == HERO_PL:
            continue
        donor_key = (pl, donor_depot)
        s = stats_for(donor_key)
        if s is not None:
            sim.stock_today[donor_key] = max(sim.stock_today.get(donor_key, 0.0), s.rop + s.rate * 130.0)

    # --- "safety" and "under 30 days" must have NO real donor anywhere ---------
    # Otherwise they'd be reclassified as "transfer possible" by the same test
    # count_true_exceptions() uses. Cap every sibling depot's cover just under
    # the 120-day donor threshold.
    for pl, depot, category in targets:
        if category not in ("safety", "under 30 days"):
            continue
        for sibling_depot in pairs_by_pl.get(pl, []):
            if sibling_depot == depot:
                continue
            sibling_key = (pl, sibling_depot)
            if sibling_key in protected_keys or sibling_key in target_keys:
                continue
            s = stats_for(sibling_key)
            if s is None:
                continue
            on_hand = sim.stock_today.get(sibling_key, 0.0)
            cover = days_of_cover(on_hand, s.rate)
            if surplus_at_donor(on_hand, s.rop, s.rate, cover) > 0:
                # A fixed, comfortable cover just under the 120-day donor gate -
                # still clears its own reorder point whenever that's possible
                # (rop/rate <= 115; otherwise the pair is structurally a donor
                # and require_no_structural_donor already screened it out of
                # the candidate pool).
                sim.stock_today[sibling_key] = max(s.rop, s.rate * 115.0)

    # --- trip each of the 14 targets into its own category ----------------------
    for pl, depot, category in targets:
        key = (pl, depot)
        s = stats_for(key)
        if s is None:
            continue
        dues = dues_on_time(open_orders.get(key, []), as_of, s.L + s.review_days, s.late_share)
        target_cover_days = 20.0 if category == "under 30 days" else max(s.L * 0.5, 40.0)
        on_hand = max(0.0, min(s.rop - dues - 1.0, target_cover_days * s.rate))
        sim.stock_today[key] = on_hand

    return targets
