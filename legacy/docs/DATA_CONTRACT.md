# Data contract — CSV import for real CRIS data

`python -m sanchay import --dir <folder>` reads one CSV per table below from
`<folder>`, validates every row, writes `<folder>/import_report.json` (rows
ok / rejected and why, per table), then loads the valid rows. Files that
don't exist in `<folder>` are skipped — you don't need all ten to import a
partial dataset (e.g. just `items.csv` + `depots.csv` to seed the catalog).

Tables reference each other by **natural key** (`pl_number`, `depot_code`,
`vendor_name`), not internal database IDs — a real CRIS export wouldn't know
Sanchay's auto-increment IDs. `items.csv`, `depots.csv`, and `vendors.csv`
are imported first (in that order) so later tables can resolve their rows
against them; a row referencing an unknown PL number, depot code, or vendor
name is rejected, not silently dropped.

**PL number format**: `PL-NNNNN` — the literal prefix `PL-` followed by
exactly 5 digits (8 characters total, matching every PL number in this
project's own synthetic catalog). A row with any other format is rejected.

**Import is insert-only**, not a sync — running `import --dir` twice on the
same folder inserts every row twice. This is a one-time data-load tool for
standing up a fresh `DATA_MODE=cris` instance, not an incremental refresh
pipeline; see `docs/DECISIONS.md`.

---

## items.csv

| Column | Type | Notes |
|---|---|---|
| `pl_number` | string | `PL-NNNNN`, unique, required |
| `description` | string | |
| `category` | string | e.g. `Brake gear`, `Wheel sets` |
| `criticality` | string | one of `vital` \| `essential` \| `desirable` |
| `unit` | string | optional, defaults to `nos` |
| `lot_size` | integer | optional, defaults to `1` — recoupment quantities round to this many units |
| `unit_price` | float | required — unit cost, used for ABC classification by annual issue value |

```csv
pl_number,description,category,criticality,unit,lot_size,unit_price
PL-00231,Composition brake block,Brake gear,vital,nos,100,850.0
```

## depots.csv

| Column | Type | Notes |
|---|---|---|
| `code` | string | unique, required |
| `name` | string | |
| `zone` | string | railway zone |
| `type` | string | optional, defaults to `wagon depot` |
| `lat` | float | optional, defaults to `0.0` |
| `lng` | float | optional, defaults to `0.0` |

```csv
code,name,zone,type,lat,lng
DPO-WAG-01,Wagon Depot 1,Central,wagon depot,23.2,77.4
```

## vendors.csv

| Column | Type | Notes |
|---|---|---|
| `name` | string | unique, required |
| `assumed_lead_time_days` | integer | optional, defaults to `45` |

```csv
name,assumed_lead_time_days
Vendor A (Slow Casting Works),65
```

## stock_positions.csv

| Column | Type | Notes |
|---|---|---|
| `pl_number` | string | must exist in `items.csv` |
| `depot_code` | string | must exist in `depots.csv` |
| `date` | date | ISO `YYYY-MM-DD` |
| `on_hand` | float | |
| `source_ref` | string | optional, defaults to `iMMS` |

```csv
pl_number,depot_code,date,on_hand,source_ref
PL-00231,DPO-WAG-01,2026-12-01,1837,iMMS
```

## issues.csv

| Column | Type | Notes |
|---|---|---|
| `pl_number` | string | must exist in `items.csv` |
| `depot_code` | string | must exist in `depots.csv` |
| `date` | date | ISO `YYYY-MM-DD`, one row per item-depot-month |
| `qty` | float | |
| `source_ref` | string | optional, defaults to `UDM` |

```csv
pl_number,depot_code,date,qty,source_ref
PL-00231,DPO-WAG-01,2026-11-01,1453.0,UDM
```

## receipts.csv

| Column | Type | Notes |
|---|---|---|
| `pl_number` | string | must exist in `items.csv` |
| `depot_code` | string | must exist in `depots.csv` |
| `date` | date | ISO `YYYY-MM-DD` |
| `qty` | float | |
| `source_ref` | string | optional, defaults to `iMMS` |

```csv
pl_number,depot_code,date,qty,source_ref
PL-00231,DPO-WAG-01,2026-11-01,1500.0,iMMS
```

## purchase_orders.csv

| Column | Type | Notes |
|---|---|---|
| `po_no` | string | unique, required |
| `pl_number` | string | must exist in `items.csv` |
| `depot_code` | string | must exist in `depots.csv` |
| `vendor_name` | string | must exist in `vendors.csv` |
| `qty` | float | |
| `due_date` | date | ISO `YYYY-MM-DD` |
| `status` | string | optional, defaults to `open` — one of `open` \| `late` \| `received` |

```csv
po_no,pl_number,depot_code,vendor_name,qty,due_date,status
PO-GOLD-001,PL-00231,DPO-WAG-01,Vendor A (Slow Casting Works),3000,2026-12-07,late
```

## lead_time_observations.csv

| Column | Type | Notes |
|---|---|---|
| `vendor_name` | string | must exist in `vendors.csv` |
| `pl_number` | string | must exist in `items.csv` |
| `ordered` | date | ISO `YYYY-MM-DD` |
| `received` | date | ISO `YYYY-MM-DD`, must be on/after `ordered` |

```csv
vendor_name,pl_number,ordered,received
Vendor A (Slow Casting Works),PL-00231,2025-10-01,2025-12-03
```

## fleet_plans.csv

| Column | Type | Notes |
|---|---|---|
| `depot_code` | string | must exist in `depots.csv` |
| `month` | date | ISO `YYYY-MM-DD`, first of the month |
| `holdings` | integer | fleet units held |
| `overhauls` | integer | overhauls scheduled that month |

```csv
depot_code,month,holdings,overhauls
DPO-WAG-01,2026-12-01,150,3
```

## aac_records.csv

| Column | Type | Notes |
|---|---|---|
| `pl_number` | string | must exist in `items.csv` |
| `depot_code` | string | must exist in `depots.csv` |
| `year` | integer | fiscal/calendar year this AAC was recorded for |
| `on_record_qty` | float | the AAC/EAR currently on record in iMMS |

```csv
pl_number,depot_code,year,on_record_qty
PL-00231,DPO-WAG-01,2025,14400.0
```

---

## After importing

Run the pipeline against the imported data the same way as the synthetic
seed:

```bash
python -m sanchay run --weekly
```

Set `DATA_MODE=cris` in `backend/.env` so `GET /data-status` and the
frontend's data-mode banner (Round 4 F5) correctly label the running
instance as real data rather than the synthetic demo.
