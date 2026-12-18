"""Depots, vendors, items and item-depot pairs (Board 5 S2.02-S2.06).

Deterministic given a seeded `random.Random` — callers pass in one RNG
instance (seed 73) so the whole generator reproduces byte-for-byte.
"""

from __future__ import annotations

import datetime as dt
import random
from dataclasses import dataclass, field

DEPOT_LETTERS = "ABCDEFGHIJKL"
DIVISIONS = ["Central", "Western"]

FAMILIES = [
    "Brake gear", "Bearings", "Springs", "Elastomeric parts", "Hoses and pipes",
    "Pivot and liner parts", "Wear parts", "Couplers", "Underframe parts",
    "Bogie frames", "Fasteners", "Electrical parts",
]

CRITICALITIES = ["safety", "vital", "essential", "desirable"]
INDIAN_STATES = [
    "Maharashtra", "Gujarat", "Punjab", "Haryana", "Uttar Pradesh", "Bihar",
    "West Bengal", "Odisha", "Tamil Nadu", "Karnataka", "Telangana", "Rajasthan",
]

# Item descriptions by family, for the items the hero/named cases need plus
# enough variety that 260 items don't look mechanically repeated.
DESCRIPTIONS_BY_FAMILY = {
    "Brake gear": ["Composition brake block", "Brake beam", "Brake shoe key", "Brake cylinder piston"],
    "Bearings": ["Roller bearing, cartridge type", "Axle box bearing", "Bearing adapter"],
    "Springs": ["Coil spring, outer", "Coil spring, inner", "Leaf spring", "Suspension spring"],
    "Elastomeric parts": ["Elastomeric pad", "Rubber buffer pad", "Draft gear rubber"],
    "Hoses and pipes": ["Air brake hose", "Vacuum hose", "Brake pipe coupling"],
    "Pivot and liner parts": ["Centre pivot liner", "Side bearer pad", "Bolster liner"],
    "Wear parts": ["Wear plate", "Guide wear plate", "Liner wear plate"],
    "Couplers": ["Coupler knuckle", "Coupler yoke", "Draft gear coupler"],
    "Underframe parts": ["Underframe bracket", "Underframe cross member"],
    "Bogie frames": ["Bogie frame side member", "Bogie bolster"],
    "Fasteners": ["High tensile bolt set", "Cotter pin set", "Split pin set"],
    "Electrical parts": ["Earth brush", "Axle generator brush", "Marker light lamp"],
}


@dataclass
class Depot:
    code: str
    name: str
    division: str
    kind: str
    wagons_based: int


@dataclass
class Vendor:
    name: str
    vendor_group: str
    families: list[str]
    state: str
    mean_lead_time_days: float
    lead_time_spread_days: float
    late_share: float
    unreliable: bool


@dataclass
class Item:
    pl_number: str
    description: str
    family: str
    criticality: str
    unit: str
    pack_size: int
    unit_rate_rs: float
    wagon_use: str
    vendor_group: str
    introduced_on: dt.date


@dataclass
class ItemDepotPair:
    pl_number: str
    depot_code: str
    stocked_since: dt.date
    bin: str
    pattern: str
    aac_on_record: float | None = None
    aac_set_on: dt.date | None = None
    extra: dict = field(default_factory=dict)


def build_depots() -> list[Depot]:
    depots = []
    for i, letter in enumerate(DEPOT_LETTERS):
        depots.append(
            Depot(
                code=f"WD-{letter}",
                name=f"Wagon depot {letter}",
                division=DIVISIONS[i % 2],
                kind="wagon depot",
                wagons_based=800 + (i * 97) % 900,
            )
        )
    return depots


def build_vendors(rng: random.Random) -> list[Vendor]:
    vendors = []
    unreliable_idx = set(rng.sample(range(180), 25))
    for i in range(180):
        unreliable = i in unreliable_idx
        n_families = rng.choice([1, 2, 3])
        families = rng.sample(FAMILIES, n_families)
        mean_lt = rng.uniform(30, 110)
        vendors.append(
            Vendor(
                name=f"Vendor {1001 + i}",
                vendor_group=f"VG{(i % 12) + 1}",
                families=families,
                state=rng.choice(INDIAN_STATES),
                mean_lead_time_days=round(mean_lt, 1),
                lead_time_spread_days=round(mean_lt * rng.uniform(0.12, 0.25), 1),
                late_share=round(rng.uniform(0.45, 0.65), 2) if unreliable else round(rng.uniform(0.03, 0.25), 2),
                unreliable=unreliable,
            )
        )
    return vendors


def _pl_number(rng: random.Random, family_idx: int, used: set[str]) -> str:
    while True:
        suffix = rng.randint(0, 9999)
        pl = f"30{family_idx:02d} {suffix:04d}"
        if pl not in used:
            used.add(pl)
            return pl


def build_items(rng: random.Random, as_of: dt.date, vendors: list[Vendor]) -> list[Item]:
    items = []
    used_pl: set[str] = set()
    vendor_groups = sorted({v.vendor_group for v in vendors})

    for i in range(260):
        family = FAMILIES[i % 12]
        family_idx = FAMILIES.index(family) + 10  # keeps the "30xx" family digits away from 00
        desc = rng.choice(DESCRIPTIONS_BY_FAMILY[family])
        criticality = rng.choices(CRITICALITIES, weights=[0.12, 0.28, 0.35, 0.25])[0]
        is_new = rng.random() < (120 / 2840 * 3)  # rough bias; pattern is finalised per-pair in demand.py
        introduced_on = (
            as_of - dt.timedelta(days=rng.randint(30, 150)) if is_new
            else as_of - dt.timedelta(days=rng.randint(400, 365 * 8))
        )
        items.append(
            Item(
                pl_number=_pl_number(rng, family_idx, used_pl),
                description=desc,
                family=family,
                criticality=criticality,
                unit="nos",
                pack_size=rng.choice([1, 1, 1, 10, 25, 50, 100]),
                unit_rate_rs=round(rng.choice([
                    rng.uniform(4, 200), rng.uniform(200, 2000),
                    rng.uniform(2000, 12000), rng.uniform(12000, 48000),
                ]), 2),
                wagon_use=rng.choice(["BOXN", "BCN", "BTPN", "all wagon types"]),
                vendor_group=rng.choice(vendor_groups),
                introduced_on=introduced_on,
            )
        )
    return items


def build_item_depot_pairs(rng: random.Random, depots: list[Depot], items: list[Item], as_of: dt.date) -> list[ItemDepotPair]:
    """2,840 pairs, 190-252 per depot (here: 8 depots x 237 + 4 depots x 236 = 2,840)."""
    per_depot_counts = [237] * 8 + [236] * 4
    rng.shuffle(per_depot_counts)

    pairs = []
    for depot, count in zip(depots, per_depot_counts, strict=True):
        chosen_items = rng.sample(items, count)
        for item in chosen_items:
            stocked_since = max(item.introduced_on, as_of - dt.timedelta(days=rng.randint(60, 365 * 6)))
            pairs.append(
                ItemDepotPair(
                    pl_number=item.pl_number,
                    depot_code=depot.code,
                    stocked_since=stocked_since,
                    bin=f"{rng.choice('ABCDEFGH')}-{rng.randint(1, 40):02d}",
                    pattern="",  # assigned in demand.py
                )
            )
    return pairs
