"""Synthetic data generator — Section 3.7. Deterministic (fixed seed).

~60 items x up to 8 depots x 36 months of issue history, with injected
faults (wrong entries, one-off spikes, stockout gaps, late POs, lead
times longer than assumed). Includes the golden brake-block example from
Section 3.5, reproduced exactly (see docs/DECISIONS.md for the worked
derivation of its numbers).

Run with: python -m sanchay seed
"""

from __future__ import annotations

import datetime as dt
import random

from sanchay.db import Base, engine, get_session
from sanchay.models import (
    AacRecord,
    Depot,
    FleetPlan,
    Issue,
    Item,
    LeadTimeObservation,
    PurchaseOrder,
    Receipt,
    StockPosition,
    Vendor,
)

RNG_SEED = 42
CATEGORIES = ["Brake gear", "Wheel sets", "Electrical", "Couplers", "Bogie parts", "Fasteners"]
# Round 4 R3: plausible per-unit price ranges (INR) by category, for ABC classification by
# annual issue value — Wheel sets/Bogie parts are large castings (expensive), Fasteners are cheap.
PRICE_RANGE_BY_CATEGORY = {
    "Brake gear": (400, 1500),
    "Wheel sets": (8000, 25000),
    "Electrical": (200, 3000),
    "Couplers": (2000, 9000),
    "Bogie parts": (5000, 18000),
    "Fasteners": (10, 150),
}
CRITICALITIES = ["vital", "essential", "desirable"]
PATTERNS = ["steady", "seasonal", "lumpy", "new"]
MONTHS_OF_HISTORY = 36


def _months_back(n: int, from_date: dt.date) -> list[dt.date]:
    months = []
    y, m = from_date.year, from_date.month
    for i in range(n, 0, -1):
        total = (y * 12 + (m - 1)) - i
        months.append(dt.date(total // 12, total % 12 + 1, 1))
    return months


def _seasonal_multiplier(month: int) -> float:
    return 1.22 if month in (6, 7, 8) else 1.0


def seed() -> None:
    random.seed(RNG_SEED)
    # Separate RNG for unit_price (Round 4 R3) so adding it doesn't shift the
    # existing deterministic stream's draw order and perturb unrelated data
    # (stock positions, issue noise, etc.) that depends on `random` directly.
    price_rng = random.Random(RNG_SEED + 1)
    today = dt.date.today()

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = get_session()

    depots = [
        Depot(code="DPO-WAG-01", name="Wagon Depot 1", zone="Central", type="wagon depot", lat=23.2, lng=77.4),
        Depot(code="DPO-WAG-02", name="Wagon Depot 2", zone="Central", type="wagon depot", lat=23.5, lng=77.9),
        Depot(code="DPO-WAG-03", name="Wagon Depot 3", zone="Western", type="wagon depot", lat=19.1, lng=72.9),
        Depot(code="DPO-WAG-04", name="Wagon Depot 4", zone="Eastern", type="wagon depot", lat=22.6, lng=88.4),
        Depot(code="DPO-LOCO-01", name="Loco Shed 1", zone="Northern", type="loco shed", lat=28.6, lng=77.2),
        Depot(code="DPO-LOCO-02", name="Loco Shed 2", zone="Southern", type="loco shed", lat=13.1, lng=80.3),
        Depot(code="DPO-CARR-01", name="Carriage Depot 1", zone="Western", type="carriage depot", lat=18.5, lng=73.9),
        Depot(code="DPO-CARR-02", name="Carriage Depot 2", zone="Eastern", type="carriage depot", lat=25.6, lng=85.1),
    ]
    session.add_all(depots)
    session.commit()
    depot_by_code = {d.code: d for d in depots}

    vendor_slow = Vendor(name="Vendor A (Slow Casting Works)", assumed_lead_time_days=45)
    vendor_reliable = Vendor(name="Vendor B (Reliable Forge Co)", assumed_lead_time_days=45)
    general_vendors = [Vendor(name=f"Vendor {chr(67 + i)}", assumed_lead_time_days=45) for i in range(4)]
    session.add_all([vendor_slow, vendor_reliable, *general_vendors])
    session.commit()

    months = _months_back(MONTHS_OF_HISTORY, today)

    # --- Golden example: Composition brake block (Section 3.5) ---------
    golden_item = Item(
        pl_number="PL-00231",
        description="Composition brake block",
        category="Brake gear",
        criticality="vital",
        unit="nos",
        lot_size=100,  # supplied in pallets of 100
        unit_price=850.0,
    )
    session.add(golden_item)
    session.commit()

    golden_depot = depot_by_code["DPO-WAG-01"]
    source_depot = depot_by_code["DPO-WAG-02"]

    _seed_issue_history(session, golden_item, golden_depot, months, base_monthly=1450, noise_std=60)
    _seed_issue_history(session, golden_item, source_depot, months, base_monthly=600, noise_std=25)

    session.add(StockPosition(item_id=golden_item.id, depot_id=golden_depot.id, date=today, on_hand=1837))
    session.add(StockPosition(item_id=golden_item.id, depot_id=source_depot.id, date=today, on_hand=1929))

    session.add(
        PurchaseOrder(
            po_no="PO-GOLD-001",
            item_id=golden_item.id,
            depot_id=golden_depot.id,
            vendor_id=vendor_slow.id,
            qty=3000,
            due_date=today - dt.timedelta(days=10),
            status="late",
        )
    )
    session.add(
        PurchaseOrder(
            po_no="PO-GOLD-002",
            item_id=golden_item.id,
            depot_id=source_depot.id,
            vendor_id=vendor_reliable.id,
            qty=1200,
            due_date=today - dt.timedelta(days=200),
            status="received",
        )
    )

    for delta in (63, 67, 70, 73, 77):
        ordered = today - dt.timedelta(days=400 + delta)
        session.add(
            LeadTimeObservation(
                vendor_id=vendor_slow.id,
                item_id=golden_item.id,
                ordered=ordered,
                received=ordered + dt.timedelta(days=delta),
            )
        )
    for delta in (43, 45, 47, 45, 45):
        ordered = today - dt.timedelta(days=300 + delta)
        session.add(
            LeadTimeObservation(
                vendor_id=vendor_reliable.id,
                item_id=golden_item.id,
                ordered=ordered,
                received=ordered + dt.timedelta(days=delta),
            )
        )

    session.add(AacRecord(item_id=golden_item.id, depot_id=golden_depot.id, year=today.year - 1, on_record_qty=14400))

    for depot in depots:
        for m in months:
            session.add(
                FleetPlan(depot_id=depot.id, month=m, holdings=random.randint(80, 220), overhauls=random.randint(0, 6))
            )

    session.commit()

    # --- General catalog: ~59 more items, spread across depots ---------
    for i in range(59):
        pattern = PATTERNS[i % len(PATTERNS)]
        criticality = CRITICALITIES[i % len(CRITICALITIES)]
        category = CATEGORIES[i % len(CATEGORIES)]
        item = Item(
            pl_number=f"PL-{10000 + i}",
            description=f"{category} component #{i + 1}",
            category=category,
            criticality=criticality,
            unit="nos",
            unit_price=price_rng.uniform(*PRICE_RANGE_BY_CATEGORY[category]),
        )
        session.add(item)
        session.commit()

        item_depots = random.sample(depots, k=random.randint(3, len(depots)))
        base_monthly = random.uniform(80, 2000)
        vendor = random.choice(general_vendors)

        for depot in item_depots:
            inject_fault = random.random() < 0.2
            history_months = months if pattern != "new" else months[-6:]
            qty_rows = _seed_issue_history(
                session,
                item,
                depot,
                history_months,
                base_monthly=base_monthly * random.uniform(0.7, 1.3),
                noise_std=base_monthly * (0.5 if pattern == "lumpy" else 0.1),
                seasonal=pattern == "seasonal",
                inject_fault=inject_fault,
            )
            daily_rate = (sum(qty_rows) / len(qty_rows) / 30) if qty_rows else base_monthly / 30
            # Mixed distribution so most item-depots end up comfortably stocked (Cover
            # Health lands ~85-92%), a small warning band, and a genuine minority of
            # critical ones (<5%) — a flat uniform(15, 160) put ~half the catalog below
            # a typical reorder point, which isn't realistic for a healthy network.
            roll = random.random()
            if roll < 0.90:
                cover_days = random.uniform(110, 240)
            elif roll < 0.97:
                cover_days = random.uniform(55, 100)
            else:
                cover_days = random.uniform(8, 35)
            session.add(
                StockPosition(
                    item_id=item.id,
                    depot_id=depot.id,
                    date=today,
                    on_hand=round(daily_rate * cover_days, 1),
                )
            )
            if random.random() < 0.15:
                session.add(
                    PurchaseOrder(
                        po_no=f"PO-{item.pl_number}-{depot.code}",
                        item_id=item.id,
                        depot_id=depot.id,
                        vendor_id=vendor.id,
                        qty=round(base_monthly * 2, 1),
                        due_date=today + dt.timedelta(days=random.randint(-20, 40)),
                        status=random.choice(["open", "late"]),
                    )
                )

        lead_time_mean = random.uniform(30, 75)
        for _ in range(3):
            delta = max(10, round(random.gauss(lead_time_mean, 5)))
            ordered = today - dt.timedelta(days=200 + delta)
            session.add(
                LeadTimeObservation(
                    vendor_id=vendor.id, item_id=item.id, ordered=ordered, received=ordered + dt.timedelta(days=delta)
                )
            )

        session.add(
            AacRecord(
                item_id=item.id,
                depot_id=item_depots[0].id,
                year=today.year - 1,
                on_record_qty=round(base_monthly * 12, 1),
            )
        )

    session.commit()
    session.close()


def _seed_issue_history(
    session,
    item: Item,
    depot: Depot,
    months: list[dt.date],
    *,
    base_monthly: float,
    noise_std: float,
    seasonal: bool = True,
    inject_fault: bool = False,
) -> list[float]:
    qty_rows: list[float] = []
    stockout_idx = random.randint(0, len(months) - 1) if inject_fault and len(months) > 3 else None
    wrong_entry_idx = random.randint(0, len(months) - 1) if inject_fault else None

    for idx, month in enumerate(months):
        mult = _seasonal_multiplier(month.month) if seasonal else 1.0
        qty = max(0.0, random.gauss(base_monthly * mult, noise_std))
        injected_fault = None

        if idx == stockout_idx:
            qty = 0.0
            injected_fault = "stockout_gap"
            # Real historical signal for Agent 02 to detect this from, not just the
            # ground-truth flag (Round 4 R5) — a stock reading of 0 for that month.
            session.add(StockPosition(item_id=item.id, depot_id=depot.id, date=month, on_hand=0.0))
        elif idx == wrong_entry_idx:
            qty = qty * random.choice([0.1, 4.0])
            injected_fault = "wrong_entry"

        qty_rows.append(qty)
        session.add(Issue(item_id=item.id, depot_id=depot.id, date=month, qty=round(qty, 1), injected_fault=injected_fault))
        if random.random() < 0.3:
            session.add(Receipt(item_id=item.id, depot_id=depot.id, date=month, qty=round(qty * 1.1, 1)))

    return qty_rows
