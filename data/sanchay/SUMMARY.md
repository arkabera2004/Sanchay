# Generator run summary

## Row counts

- depots: 12
- vendors: 180
- items: 260
- item_depot pairs: 2,840
- fleet_holdings: 576
- overhaul_schedule: 576
- ireps_orders: 9,645
- imms_receipts: 20,289
- groundtruth_events: 2,769
- imms_issues: 1,203,038
- udm_ledger: 641,955

## Self-checks

- [PASS] 12 depots
- [PASS] 180 vendors
- [PASS] 260 items
- [PASS] 2,840 item-depot pairs - got 2840
- [PASS] stock never negative - 0 negative values
- [PASS] receipts <= 105% of ordered - 0 POs over-received
- [PASS] hero on hand = 820 - 820
- [PASS] hero AAC on record = 14,400 - 14400
- [PASS] hero UDM issues up 20-24% over the last six weeks, deseasonalized - ratio 1.221
- [PASS] hero has an open PO from Vendor 1042 for 4,000 - [Order(po_no='PO-HERO-30102217', pl_number='3010 2217', depot_code='WD-A', vendor_name='Vendor 1042', qty=4000, ordered_on=datetime.date(2026, 11, 20), promised_on=datetime.date(2026, 12, 18), due_on=datetime.date(2027, 1, 12), received_on=None, received_qty=0.0, status='open')]
- [PASS] Depot D holds a real surplus of the hero item - 5369
- [PASS] named item 3010 2217 exists at WD-A
- [PASS] named item 3010 2308 exists at WD-C
- [PASS] named item 3020 4411 exists at WD-A
- [PASS] named item 3040 1120 exists at WD-F
- [PASS] named item 3050 0932 exists at WD-B
- [PASS] named item 3060 7715 exists at WD-H
- [PASS] named item 3060 7702 exists at WD-H
- [PASS] named item 3070 2044 exists at WD-E
- [PASS] named item 3080 5513 exists at WD-G
- [PASS] named item 3090 8821 exists at WD-J
- [PASS] donor pair 3010 2217 exists at WD-D
- [PASS] donor pair 3020 4411 exists at WD-H
- [PASS] donor pair 3050 0932 exists at WD-K
- [PASS] groundtruth events are a minority of pair-months - 0.027
- [PASS] exactly 14 true-parameter exceptions - got 14, breakdown {'under 30 days': 3, 'safety': 5, 'transfer possible': 4, 'low confidence': 2}
- [PASS] true-exception breakdown is 3 under 30 / 5 safety / 4 transfer / 2 low confidence - {'under 30 days': 3, 'safety': 5, 'transfer possible': 4, 'low confidence': 2}
