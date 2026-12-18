"""Planted named cases (Board 5 S2.16) — the hero example used throughout
the UI screens, plus the other named items the handoff's screens show by PL
number. Injected after assign_patterns() but before assign_pattern_params(),
by relabeling an existing item/pair in place (never deleting one, so none of
its other pairs get orphaned) and preferring a same-pattern pair to relabel
so the 1,420/760/540/120 pattern mix stays exact. Their demand/stock numbers
are then overridden to the exact figures the screens show (a stochastic
simulation can't be relied on to land on them by chance — this is the
standard "planted golden example" technique, not a shortcut around the real
formulas every other pair uses).
"""

from __future__ import annotations

import datetime as dt

HERO_PL = "3010 2217"
HERO_DEPOT = "WD-A"
HERO_DONOR_DEPOT = "WD-D"
HERO_VENDOR_NAME = "Vendor 1042"

# (pl_number, description, family, criticality, unit_rate_rs, pattern, depot)
NAMED_ITEMS = [
    (HERO_PL, "Composition brake block", "Brake gear", "safety", 402.0, "Seasonal", HERO_DEPOT),
    ("3010 2308", "Roller bearing, cartridge type", "Bearings", "safety", 1180.0, "Seasonal", "WD-C"),
    ("3020 4411", "Coil spring, outer", "Springs", "vital", 2450.0, "Steady", HERO_DEPOT),
    ("3040 1120", "Elastomeric pad", "Elastomeric parts", "vital", 860.0, "Lumpy", "WD-F"),
    ("3050 0932", "Side bearer pad", "Pivot and liner parts", "essential", 540.0, "Steady", "WD-B"),
    ("3060 7715", "Air brake hose", "Hoses and pipes", "vital", 1340.0, "New", "WD-H"),
    ("3060 7702", "Air brake hose", "Hoses and pipes", "vital", 1290.0, "Steady", "WD-H"),
    ("3070 2044", "Centre pivot liner", "Pivot and liner parts", "essential", 980.0, "Seasonal", "WD-E"),
    ("3080 5513", "Wear plate", "Wear parts", "essential", 610.0, "Lumpy", "WD-G"),
    ("3090 8821", "Brake beam", "Brake gear", "vital", 3200.0, "Steady", "WD-J"),
]
NAMED_PLS = {pl for pl, *_rest in NAMED_ITEMS}

# Donor pairs the Depots/transfer screens name explicitly.
DONOR_PAIRS = [
    (HERO_PL, HERO_DONOR_DEPOT, 140),
    ("3020 4411", "WD-H", 100),  # "Coil spring, outer" surplus at H, transfer H->A
    ("3050 0932", "WD-K", 95),  # "Side bearer pad" surplus at K, transfer K->C
]


def _relabel_item_for(rng, items: list, items_by_pl: dict, pairs: list, pairs_by_key: dict, pl: str, pattern: str) -> object:
    """Picks an existing item not already named, renames it to `pl` in
    place, and relabels all of its existing pairs to match — nothing is
    deleted, so nothing is orphaned. Prefers an item whose depot-pairs
    already include one with the target pattern (keeps the mix exact)."""
    same_pattern_items = {
        p.pl_number for p in pairs if p.pattern == pattern and p.pl_number not in NAMED_PLS
    }
    candidates = [i for i in items if i.pl_number in same_pattern_items] or [
        i for i in items if i.pl_number not in NAMED_PLS
    ]
    victim = rng.choice(candidates)
    old_pl = victim.pl_number

    del items_by_pl[old_pl]
    victim.pl_number = pl
    items_by_pl[pl] = victim

    for p in pairs:
        if p.pl_number == old_pl:
            key = (old_pl, p.depot_code)
            pairs_by_key.pop(key, None)
            p.pl_number = pl
            pairs_by_key[(pl, p.depot_code)] = p

    return victim


def _ensure_pair_at_depot(rng, pairs: list, pairs_by_key: dict, pl: str, depot: str, pattern: str, protect: set[str] = frozenset()) -> None:
    if (pl, depot) in pairs_by_key:
        pairs_by_key[(pl, depot)].pattern = pattern
        return
    # Move one of this item's own existing pairs to the required depot — it
    # already belongs to the right item, just the wrong depot. Never move a
    # pair at a depot this item is already pinned to (`protect`). Prefer one
    # that already has the target pattern, so the global mix stays exact.
    this_item_pairs = [p for p in pairs if p.pl_number == pl and p.depot_code not in protect]
    same_pattern = [p for p in this_item_pairs if p.pattern == pattern]
    candidates = same_pattern or this_item_pairs or [p for p in pairs if p.pl_number == pl]
    mover = rng.choice(candidates)
    del pairs_by_key[(pl, mover.depot_code)]
    mover.depot_code = depot
    mover.pattern = pattern
    pairs_by_key[(pl, depot)] = mover


def inject_named_items(rng, items: list, items_by_pl: dict, pairs: list, pairs_by_key: dict, as_of: dt.date) -> None:
    depots_by_pl: dict[str, set[str]] = {}
    for pl, *_rest, depot in NAMED_ITEMS:
        depots_by_pl.setdefault(pl, set()).add(depot)
    for pl, donor_depot, _target in DONOR_PAIRS:
        depots_by_pl.setdefault(pl, set()).add(donor_depot)

    for pl, desc, family, criticality, rate, pattern, depot in NAMED_ITEMS:
        if pl not in items_by_pl:
            _relabel_item_for(rng, items, items_by_pl, pairs, pairs_by_key, pl, pattern)
        item = items_by_pl[pl]
        item.description, item.family, item.criticality, item.unit_rate_rs = desc, family, criticality, rate
        item.introduced_on = as_of - dt.timedelta(days=90 if pattern == "New" else 1500)

        _ensure_pair_at_depot(rng, pairs, pairs_by_key, pl, depot, pattern, protect=depots_by_pl[pl] - {depot})

    for pl, donor_depot, _target_days in DONOR_PAIRS:
        _ensure_pair_at_depot(rng, pairs, pairs_by_key, pl, donor_depot, "Steady", protect=depots_by_pl[pl] - {donor_depot})


HERO_SEASON_AMP = 0.30


def _hero_season(month: dt.date) -> float:
    """Monsoon-peak shape (Board 5): July-September run high, the rest of
    the year a bit below, same formula as the generator's own Seasonal
    pairs (demand.py's _season_multiplier)."""
    return 1 + HERO_SEASON_AMP if month.month in (7, 8, 9) else 1 - 0.3 * HERO_SEASON_AMP


HERO_SHIFT_PCT = 0.19
HERO_SHIFT_WEEKS = 6


def override_hero_series(rng, series: dict, months: list[dt.date]) -> None:
    """Replaces the hero's randomly-simulated series with a crafted one,
    BEFORE AAC is computed and BEFORE stock is simulated, so both come out
    consistent with the story instead of needing yet another patch: a
    monsoon-peak seasonal shape at a ~1,200/month average throughout (AAC
    on record = 14,400 from the first 24 months, rescaled back to that
    mean). The level shift itself is applied later, directly to the UDM
    ledger's own daily rows (apply_hero_udm_shift) rather than here - the
    self-check compares six real weeks against the six before, and a
    month-granularity bump can't land on an exact week boundary."""
    hero_key = (HERO_PL, HERO_DEPOT)
    baseline = [1200 * _hero_season(m) * (1.0 + rng.uniform(-0.02, 0.02)) for m in months[:24]]
    mean_baseline = sum(baseline) / len(baseline)
    baseline = [v * (1200 / mean_baseline) for v in baseline]

    recent = [1200 * _hero_season(m) * (1.0 + rng.uniform(-0.01, 0.01)) for m in months[24:]]
    series[hero_key] = baseline + recent


def apply_hero_udm_shift(udm_rows: list[dict], as_of: dt.date) -> None:
    """Scales the hero's own UDM issue rows up by HERO_SHIFT_PCT for the
    HERO_SHIFT_WEEKS weeks ending the day before `as_of`, leaving earlier
    rows alone - "issues up 22% in the last six weeks" at the exact
    week-level granularity the self-check and level-shift detector read."""
    cutoff = as_of - dt.timedelta(days=7 * HERO_SHIFT_WEEKS)
    for row in udm_rows:
        is_hero_issue = row["pl_number"] == HERO_PL and row["depot_code"] == HERO_DEPOT and row["kind"] == "issue"
        if is_hero_issue and dt.date.fromisoformat(row["date"]) >= cutoff:
            row["qty"] = round(row["qty"] * (1 + HERO_SHIFT_PCT))


def apply_final_overrides(series: dict, sim, months: list[dt.date]) -> None:
    """After stock simulation: pin the hero's on-hand to exactly 820 and its
    open PO to the exact named vendor/qty/dates (plus 3-of-its-last-5-late),
    and size each donor pair's surplus to its target days of cover."""
    hero_key = (HERO_PL, HERO_DEPOT)
    sim.monthend[hero_key][-1] = 820
    sim.stock_today[hero_key] = 820

    hero_orders = sorted(
        (o for o in sim.orders if o.pl_number == HERO_PL and o.depot_code == HERO_DEPOT),
        key=lambda o: o.ordered_on,
    )
    for o in hero_orders:
        o.vendor_name = HERO_VENDOR_NAME
    closed = [o for o in hero_orders if o.status == "closed"]
    for i, o in enumerate(closed[-5:]):
        is_late = i < 3
        o.due_on = o.promised_on + dt.timedelta(days=15) if is_late else o.promised_on
        o.received_on = o.due_on

    open_order = next((o for o in hero_orders if o.status != "closed"), None)
    if open_order is not None:
        open_order.qty = 4000
        open_order.promised_on = dt.date(2026, 12, 18)
        open_order.due_on = dt.date(2027, 1, 12)
        open_order.status = "open"
    else:
        from genlib.stock import Order

        open_order = Order(
            po_no=f"PO-HERO-{HERO_PL.replace(' ', '')}", pl_number=HERO_PL, depot_code=HERO_DEPOT,
            vendor_name=HERO_VENDOR_NAME, qty=4000, ordered_on=dt.date(2026, 11, 20),
            promised_on=dt.date(2026, 12, 18), due_on=dt.date(2027, 1, 12), status="open",
        )
        sim.orders.append(open_order)

    for pl, donor_depot, target_days in DONOR_PAIRS:
        key = (pl, donor_depot)
        if key not in sim.monthend:
            continue
        donor_series = series.get(key, [1200.0] * len(months))
        daily_rate = max((sum(donor_series[-6:]) / 6) / 30, 1.0)
        surplus_on_hand = round(daily_rate * target_days)
        sim.monthend[key][-1] = surplus_on_hand
        sim.stock_today[key] = surplus_on_hand
