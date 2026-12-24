# Analytics API samples (B8)

Captured with `curl` against the restarted backend on port 8020, over the
full 2,840-pair dataset (`var/sanchay.db` after a real weekly run plus 3
manually-decided proposals from B2's own verification). One real response
per page, lists truncated for length (the full shape and every field are in
`DESIGN.md`).

## GET /sanchay/analytics/inventory

```
curl "localhost:8020/sanchay/analytics/inventory?data_dir=data/sanchay"
```

```json
{
  "stock_value": 63339507769.105,
  "stock_turns": 1.9985389488940155,
  "surplus_value": 25380867739.335575,
  "non_moving_value": 1752290785.7446406,
  "stock_value_by_month": [
    {"month": "2025-12-01", "value": 57285515725.29},
    {"month": "2026-11-01", "value": 61392153359.76}
  ],
  "stock_value_by_depot": [
    {"depot_code": "WD-A", "criticality": "desirable", "value": 319176317.63}
  ],
  "bands": {"healthy": 580, "at_risk": 345, "surplus": 1768, "non_moving": 147},
  "top_surplus": {
    "total": 1915, "page": 1, "page_size": 2,
    "rows": [
      {"pl_number": "3015 0039", "description": "Side bearer pad", "depot_code": "WD-K",
       "surplus_qty": 14905.999999999998, "value": 680462328.38, "needy_depot": "WD-I"}
    ]
  },
  "non_moving": {"total": 433, "page": 1, "page_size": 2, "rows": ["... months_since_last_issue, value, action"]}
}
```

## GET /sanchay/analytics/abc-ved

```
curl "localhost:8020/sanchay/analytics/abc-ved?data_dir=data/sanchay"
```

```json
{
  "matrix": [
    {"abc": "A", "ved": "E", "count": 13, "value": 15808450300.57},
    {"abc": "A", "ved": "V", "count": 27, "value": 66681618496.04},
    {"abc": "C", "ved": "V", "count": 69, "value": 5388046014.84}
  ],
  "stat_cards": {
    "a_items": {"count": 40, "value": 82490068796.61},
    "v_items": {"count": 113, "value": 80551710983.525},
    "av_items": {"count": 27, "value": 66681618496.04},
    "cd_items": {"count": 46, "value": 3202412409.57}
  },
  "control_guide": {"AV": "weekly, tight", "CD": "monthly, loose"},
  "table": {"total": 260, "page": 1, "page_size": 2, "rows": ["... pl_number, abc_class, ved_class, annual_value, service_level, review_period, stock_value"]}
}
```

## GET /sanchay/analytics/consumption

```
curl "localhost:8020/sanchay/analytics/consumption?data_dir=data/sanchay"
```

```json
{
  "issues_value_12mo": 117856662247.585,
  "growth_pct": 0.016855386263861738,
  "pattern_counts": {"Seasonal": 615, "Lumpy": 530, "Steady": 1567, "New": 128},
  "by_family_month": [
    {"family": "Bearings", "month": "2025-12-01", "qty": 115273.0},
    {"family": "Brake gear", "month": "2025-12-01", "qty": 87307.0}
  ],
  "seasonality": ["... family, calendar_month, index"],
  "issues_per_100_wagons": [{"depot_code": "WD-A", "value": 10731.42}],
  "movers": {"total": 1306, "page": 1, "page_size": 2, "rows": ["... pl_number, depot_code, last_6mo, prior_6mo, change_pct"]},
  "level_shifts": {"total": 1486, "page": 1, "page_size": 2, "rows": ["... pl_number, depot_code, shift_pct, note"]}
}
```

## GET /sanchay/analytics/vendors

```
curl "localhost:8020/sanchay/analytics/vendors?data_dir=data/sanchay"
```

```json
{
  "on_time_pct": 0.004195011337868481,
  "avg_delay_days": 12.327437641723357,
  "avg_real_lead_time_days": 83.22755102040816,
  "unreliable_share": 0.1485743908761016,
  "scorecard": {
    "total": 139, "page": 1, "page_size": 2,
    "rows": [
      {"vendor_name": "Vendor 1125", "vendor_group": "VG5", "orders_count": 173, "value": 19935447914.33,
       "on_time_pct": 0.0, "avg_delay_days": 20.04, "real_lt_vs_promised": 20.04, "band": "Poor", "trend_pct": 0.0},
      {"vendor_name": "Vendor 1134", "vendor_group": "VG2", "orders_count": 171, "value": 6440061402.32,
       "on_time_pct": 0.0, "avg_delay_days": 11.54, "band": "Watch", "trend_pct": 0.0}
    ]
  },
  "promised_vs_actual": [{"promised_days": 82.0, "actual_days": 87.0}, "... (one point per delivered order)"],
  "on_time_by_quarter": [{"quarter": "2023-Q4", "on_time_pct": 0.0}],
  "single_source": {"total": 261, "page": 1, "page_size": 2, "rows": ["... pl_number, vendor_group, vendor_name"]}
}
```

`on_time_pct` is near-zero for every vendor by construction (see
CONTRACT-GAPS.md's vendor entry) - the scorecard's `band` is computed from
`avg_delay_days` instead, which the sample above shows differentiating
Poor (20.0 days) from Watch (11.5 days).

## GET /sanchay/analytics/orders

```
curl "localhost:8020/sanchay/analytics/orders?data_dir=data/sanchay"
```

```json
{
  "open_orders": {"count": 825, "value": 26529962853.19},
  "overdue": {"count": 302, "value": 11367435599.42},
  "lands_after_stockout_count": 70,
  "ageing": [
    {"bucket": "0-30", "count": 259, "value": 10200851363.29},
    {"bucket": "31-60", "count": 43, "value": 1166584236.13},
    {"bucket": "61-90", "count": 0, "value": 0.0},
    {"bucket": "90+", "count": 0, "value": 0.0}
  ],
  "value_due_by_month": [
    {"month": "2026-12", "value": 7808180916.39},
    {"month": "2027-05", "value": 0.0}
  ],
  "at_risk": {
    "total": 372, "page": 1, "page_size": 2,
    "rows": [
      {"po_no": "PO-07739", "pl_number": "3012 5850", "description": "Coil spring, outer", "depot_code": "WD-J",
       "vendor_name": "Vendor 1071", "due_on": "2026-11-02", "days_late": 35, "days_of_cover": 5.855,
       "gap_days": -40.855, "proposal_id": 79}
    ]
  },
  "funnel": {"drafted": 345, "approved": 2, "demand_raised": 0}
}
```

## GET /sanchay/analytics/impact

```
curl "localhost:8020/sanchay/analytics/impact?data_dir=data/sanchay"
```

```json
{
  "decided_count": 3,
  "approval_rate": 0.6666666666666666,
  "median_decide_hours": 428.72021492194443,
  "moved_out_of_30d_count": 0,
  "by_week": [{"week": "2026-W52", "approved": 2, "changed": 0, "rejected": 1}],
  "reject_reasons": [{"reason": "not needed this cycle", "count": 1}],
  "accuracy_by_pattern": [
    {"pattern": "Lumpy", "sanchay_accuracy_pct": -31.108, "aac_accuracy_pct": -41.46},
    {"pattern": "Steady", "sanchay_accuracy_pct": 78.561, "aac_accuracy_pct": 78.717}
  ],
  "aac_change_value": {"buy_more": 18097309726.18, "buy_less": -10150127746.11},
  "by_depot": {"total": 3, "page": 1, "page_size": 2, "rows": ["... depot_code, proposals, approval_pct, median_decide_hours, value_approved"]}
}
```

`decided_count` is 3 because this copy only has the 3 proposals manually
decided during B2's verification - a real deployment accumulates these as
officers work the exception queue.

## CSV export

```
curl "localhost:8020/sanchay/analytics/inventory/export?data_dir=data/sanchay&table=top_surplus"
```

```csv
pl_number,description,depot_code,surplus_qty,value,needy_depot
3015 0039,Side bearer pad,WD-K,14905.999999999998,680462328.38,WD-I
...
```
1,915 data rows - exactly `top_surplus.total` from the API response above.
