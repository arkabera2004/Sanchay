# D3: button audit

1382 controls audited across 31 routes. 2 failing.

| page | control | outcome | ok |
|---|---|---|---|
| Home | a: Home | link to the current page - no visible change is correct | true |
| Home | a: Exceptions 345 | URL changed (http://localhost:3020/ -> http://localhost:3020/exceptions) | true |
| Home | a: Weekly run Mon | URL changed (http://localhost:3020/ -> http://localhost:3020/run) | true |
| Home | a: Items 2,840 | URL changed (http://localhost:3020/ -> http://localhost:3020/items) | true |
| Home | a: Depots 12 | URL changed (http://localhost:3020/ -> http://localhost:3020/depots) | true |
| Home | a: Proposals 345 | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals) | true |
| Home | a: Forecast accuracy | URL changed (http://localhost:3020/ -> http://localhost:3020/accuracy) | true |
| Home | a: Stock policy | URL changed (http://localhost:3020/ -> http://localhost:3020/policy) | true |
| Home | a: Inventory health | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/inventory) | true |
| Home | a: ABC-VED analysis | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/abc-ved) | true |
| Home | a: Consumption trends | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/consumption) | true |
| Home | a: Vendor performance | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/vendors) | true |
| Home | a: Orders and dues | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/orders) | true |
| Home | a: Decisions and impact | URL changed (http://localhost:3020/ -> http://localhost:3020/analytics/impact) | true |
| Home | a: Data sources | URL changed (http://localhost:3020/ -> http://localhost:3020/sources) | true |
| Home | a: Audit log | URL changed (http://localhost:3020/ -> http://localhost:3020/audit) | true |
| Home | select: Viewing as | visible state changed | true |
| Home | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Home | a: Ask Bodham | URL changed (http://localhost:3020/ -> http://localhost:3020/items) | true |
| Home | button: Run now | visible state changed | true |
| Home | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/29) | true |
| Home | button: Review proposal | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/29) | true |
| Home | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/54) | true |
| Home | button: Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/54) | true |
| Home | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/56) | true |
| Home | button: Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/56) | true |
| Home | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/66) | true |
| Home | button: Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/66) | true |
| Home | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/98) | true |
| Home | button: Review | URL changed (http://localhost:3020/ -> http://localhost:3020/proposals/98) | true |
| Home | a: Open the exception queue | URL changed (http://localhost:3020/ -> http://localhost:3020/exceptions) | true |
| Exceptions | a: Home | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/) | true |
| Exceptions | a: Exceptions 345 | link to the current page - no visible change is correct | true |
| Exceptions | a: Weekly run Mon | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/run) | true |
| Exceptions | a: Items 2,840 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/items) | true |
| Exceptions | a: Depots 12 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/depots) | true |
| Exceptions | a: Proposals 345 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals) | true |
| Exceptions | a: Forecast accuracy | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/accuracy) | true |
| Exceptions | a: Stock policy | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/policy) | true |
| Exceptions | a: Inventory health | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/inventory) | true |
| Exceptions | a: ABC-VED analysis | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/abc-ved) | true |
| Exceptions | a: Consumption trends | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/consumption) | true |
| Exceptions | a: Vendor performance | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/vendors) | true |
| Exceptions | a: Orders and dues | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/orders) | true |
| Exceptions | a: Decisions and impact | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/analytics/impact) | true |
| Exceptions | a: Data sources | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/sources) | true |
| Exceptions | a: Audit log | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/audit) | true |
| Exceptions | select: Viewing as | visible state changed | true |
| Exceptions | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Exceptions | a: Ask Bodham | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/items) | true |
| Exceptions | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Exceptions | a: All 345 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?tab=all) | true |
| Exceptions | a: Safety 191 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?tab=safety) | true |
| Exceptions | a: Transfer possible 344 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?tab=transfer_possible) | true |
| Exceptions | a: Waiting on order 16 | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?tab=waiting_on_order) | true |
| Exceptions | select: Depot: All | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?depot=WD-A) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/29) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/43) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/54) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/56) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/58) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/66) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/98) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/105) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/111) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/117) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/159) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/168) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/178) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/180) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/183) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/185) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/191) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/196) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/197) | true |
| Exceptions | a: Review | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/proposals/206) | true |
| Exceptions | a: Next | URL changed (http://localhost:3020/exceptions -> http://localhost:3020/exceptions?tab=all&page=2) | true |
| Items | a: Home | URL changed (http://localhost:3020/items -> http://localhost:3020/) | true |
| Items | a: Exceptions 345 | URL changed (http://localhost:3020/items -> http://localhost:3020/exceptions) | true |
| Items | a: Weekly run Mon | URL changed (http://localhost:3020/items -> http://localhost:3020/run) | true |
| Items | a: Items 2,840 | link to the current page - no visible change is correct | true |
| Items | a: Depots 12 | URL changed (http://localhost:3020/items -> http://localhost:3020/depots) | true |
| Items | a: Proposals 345 | URL changed (http://localhost:3020/items -> http://localhost:3020/proposals) | true |
| Items | a: Forecast accuracy | URL changed (http://localhost:3020/items -> http://localhost:3020/accuracy) | true |
| Items | a: Stock policy | URL changed (http://localhost:3020/items -> http://localhost:3020/policy) | true |
| Items | a: Inventory health | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/inventory) | true |
| Items | a: ABC-VED analysis | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/abc-ved) | true |
| Items | a: Consumption trends | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/consumption) | true |
| Items | a: Vendor performance | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/vendors) | true |
| Items | a: Orders and dues | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/orders) | true |
| Items | a: Decisions and impact | URL changed (http://localhost:3020/items -> http://localhost:3020/analytics/impact) | true |
| Items | a: Data sources | URL changed (http://localhost:3020/items -> http://localhost:3020/sources) | true |
| Items | a: Audit log | URL changed (http://localhost:3020/items -> http://localhost:3020/audit) | true |
| Items | select: Viewing as | visible state changed | true |
| Items | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Items | a: Ask Bodham | link to the current page - no visible change is correct | true |
| Items | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Items | select: Depot: All | URL changed (http://localhost:3020/items -> http://localhost:3020/items?depot=WD-A) | true |
| Items | select: Pattern: All | URL changed (http://localhost:3020/items -> http://localhost:3020/items?pattern=Steady) | true |
| Items | select: Criticality: All | URL changed (http://localhost:3020/items -> http://localhost:3020/items?criticality=safety) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-A) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-B) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-C) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-D) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-E) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-F) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-G) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-H) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-I) | true |
| Items | a: Brake beam | URL changed (http://localhost:3020/items -> http://localhost:3020/items/3010%200132/WD-J) | true |
| Items | a: Next | URL changed (http://localhost:3020/items -> http://localhost:3020/items?page=2) | true |
| Item detail (hero) | a: Home | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/) | true |
| Item detail (hero) | a: Exceptions 345 | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/exceptions) | true |
| Item detail (hero) | a: Weekly run Mon | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/run) | true |
| Item detail (hero) | a: Items 2,840 | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items) | true |
| Item detail (hero) | a: Depots 12 | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/depots) | true |
| Item detail (hero) | a: Proposals 345 | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/proposals) | true |
| Item detail (hero) | a: Forecast accuracy | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/accuracy) | true |
| Item detail (hero) | a: Stock policy | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/policy) | true |
| Item detail (hero) | a: Inventory health | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/inventory) | true |
| Item detail (hero) | a: ABC-VED analysis | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/abc-ved) | true |
| Item detail (hero) | a: Consumption trends | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/consumption) | true |
| Item detail (hero) | a: Vendor performance | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/vendors) | true |
| Item detail (hero) | a: Orders and dues | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/orders) | true |
| Item detail (hero) | a: Decisions and impact | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/analytics/impact) | true |
| Item detail (hero) | a: Data sources | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/sources) | true |
| Item detail (hero) | a: Audit log | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/audit) | true |
| Item detail (hero) | select: Viewing as | visible state changed | true |
| Item detail (hero) | a: Items | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items) | true |
| Item detail (hero) | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Item detail (hero) | a: Ask Bodham | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items) | true |
| Item detail (hero) | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Item detail (hero) | a: Items | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items) | true |
| Item detail (hero) | button: Ask Bodham about this item | dialog opened | true |
