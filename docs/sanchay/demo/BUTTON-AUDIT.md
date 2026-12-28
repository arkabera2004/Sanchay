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
| Item detail (hero) | a: Forecast | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items/3010%202217/WD-A?tab=forecast) | true |
| Item detail (hero) | a: Stock policy | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items/3010%202217/WD-A?tab=stock_policy) | true |
| Item detail (hero) | a: History | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items/3010%202217/WD-A?tab=history) | true |
| Item detail (hero) | a: Sources | URL changed (http://localhost:3020/items/3010%202217/WD-A -> http://localhost:3020/items/3010%202217/WD-A?tab=sources) | true |
| Proposal PR-0341 | a: Home | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/) | true |
| Proposal PR-0341 | a: Exceptions 345 | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/exceptions) | true |
| Proposal PR-0341 | a: Weekly run Mon | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/run) | true |
| Proposal PR-0341 | a: Items 2,840 | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items) | true |
| Proposal PR-0341 | a: Depots 12 | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/depots) | true |
| Proposal PR-0341 | a: Proposals 345 | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/proposals) | true |
| Proposal PR-0341 | a: Forecast accuracy | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/accuracy) | true |
| Proposal PR-0341 | a: Stock policy | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/policy) | true |
| Proposal PR-0341 | a: Inventory health | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/inventory) | true |
| Proposal PR-0341 | a: ABC-VED analysis | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/abc-ved) | true |
| Proposal PR-0341 | a: Consumption trends | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/consumption) | true |
| Proposal PR-0341 | a: Vendor performance | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/vendors) | true |
| Proposal PR-0341 | a: Orders and dues | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/orders) | true |
| Proposal PR-0341 | a: Decisions and impact | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/analytics/impact) | true |
| Proposal PR-0341 | a: Data sources | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/sources) | true |
| Proposal PR-0341 | a: Audit log | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/audit) | true |
| Proposal PR-0341 | select: Viewing as | visible state changed | true |
| Proposal PR-0341 | a: Proposals | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/proposals) | true |
| Proposal PR-0341 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Proposal PR-0341 | a: Ask Bodham | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items) | true |
| Proposal PR-0341 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Proposal PR-0341 | a: Proposals | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/proposals) | true |
| Proposal PR-0341 | a: Open item | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items/3070%202044/WD-A) | true |
| Proposal PR-0341 | a: Open record | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items/3070%202044/WD-A?tab=sources) | true |
| Proposal PR-0341 | a: Open record | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items/3070%202044/WD-A?tab=sources) | true |
| Proposal PR-0341 | a: Open record | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items/3070%202044/WD-A?tab=sources) | true |
| Proposal PR-0341 | a: Open record | URL changed (http://localhost:3020/proposals/341 -> http://localhost:3020/items/3070%202044/WD-A?tab=sources) | true |
| Proposal PR-0341 | button: Approve | dialog opened | true |
| Proposal PR-0341 | button: Change and approve | toast shown | true |
| Proposal PR-0341 | button: Comment | intentionally disabled (D3 rule #2) | true |
| Proposal PR-0341 | Proposal PR-0341 control #30 | control no longer present on reload | false |
| Depots | a: Home | URL changed (http://localhost:3020/depots -> http://localhost:3020/) | true |
| Depots | a: Exceptions 345 | URL changed (http://localhost:3020/depots -> http://localhost:3020/exceptions) | true |
| Depots | a: Weekly run Mon | URL changed (http://localhost:3020/depots -> http://localhost:3020/run) | true |
| Depots | a: Items 2,840 | URL changed (http://localhost:3020/depots -> http://localhost:3020/items) | true |
| Depots | a: Depots 12 | link to the current page - no visible change is correct | true |
| Depots | a: Proposals 344 | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals) | true |
| Depots | a: Forecast accuracy | URL changed (http://localhost:3020/depots -> http://localhost:3020/accuracy) | true |
| Depots | a: Stock policy | URL changed (http://localhost:3020/depots -> http://localhost:3020/policy) | true |
| Depots | a: Inventory health | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/inventory) | true |
| Depots | a: ABC-VED analysis | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/abc-ved) | true |
| Depots | a: Consumption trends | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/consumption) | true |
| Depots | a: Vendor performance | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/vendors) | true |
| Depots | a: Orders and dues | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/orders) | true |
| Depots | a: Decisions and impact | URL changed (http://localhost:3020/depots -> http://localhost:3020/analytics/impact) | true |
| Depots | a: Data sources | URL changed (http://localhost:3020/depots -> http://localhost:3020/sources) | true |
| Depots | a: Audit log | URL changed (http://localhost:3020/depots -> http://localhost:3020/audit) | true |
| Depots | select: Viewing as | visible state changed | true |
| Depots | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Depots | a: Ask Bodham | URL changed (http://localhost:3020/depots -> http://localhost:3020/items) | true |
| Depots | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/1) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/2) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/3) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/4) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/5) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/6) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/7) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/8) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/9) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/10) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/11) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/12) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/13) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/14) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/16) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/17) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/18) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/19) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/20) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/22) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/23) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/24) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/25) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/26) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/27) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/28) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/29) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/30) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/31) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/32) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/33) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/34) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/35) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/36) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/37) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/38) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/39) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/40) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/41) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/42) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/43) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/44) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/45) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/46) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/47) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/48) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/49) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/50) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/51) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/52) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/53) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/54) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/55) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/56) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/57) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/58) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/59) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/60) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/61) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/62) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/63) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/64) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/65) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/66) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/67) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/68) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/69) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/70) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/71) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/72) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/73) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/74) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/75) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/76) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/77) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/78) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/79) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/80) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/81) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/82) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/83) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/84) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/85) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/86) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/87) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/88) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/89) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/90) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/91) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/92) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/93) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/94) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/95) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/96) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/97) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/98) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/99) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/100) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/101) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/102) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/103) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/104) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/105) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/106) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/107) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/108) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/109) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/111) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/112) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/113) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/114) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/115) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/116) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/117) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/118) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/119) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/120) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/121) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/122) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/123) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/124) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/125) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/126) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/127) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/128) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/129) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/130) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/131) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/133) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/134) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/135) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/136) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/137) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/138) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/139) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/140) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/141) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/143) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/144) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/145) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/147) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/148) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/149) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/150) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/151) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/152) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/153) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/154) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/155) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/156) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/157) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/159) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/160) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/161) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/162) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/163) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/164) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/165) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/166) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/167) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/169) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/170) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/171) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/172) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/173) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/174) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/175) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/176) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/177) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/178) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/179) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/180) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/181) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/182) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/183) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/184) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/185) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/186) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/188) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/189) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/190) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/191) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/192) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/193) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/194) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/195) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/196) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/197) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/198) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/199) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/200) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/201) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/202) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/203) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/204) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/205) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/206) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/207) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/208) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/209) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/210) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/211) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/212) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/213) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/214) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/215) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/216) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/217) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/218) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/219) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/220) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/221) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/222) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/223) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/224) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/225) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/226) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/227) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/228) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/229) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/230) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/231) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/232) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/233) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/234) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/235) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/236) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/237) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/239) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/240) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/241) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/242) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/243) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/244) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/245) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/246) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/247) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/248) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/249) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/250) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/251) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/252) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/253) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/254) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/255) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/256) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/257) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/258) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/259) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/260) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/261) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/262) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/263) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/264) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/265) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/266) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/267) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/268) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/269) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/270) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/271) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/272) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/273) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/274) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/275) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/276) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/277) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/278) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/279) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/280) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/281) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/282) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/283) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/284) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/285) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/286) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/287) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/288) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/289) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/290) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/291) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/292) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/293) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/294) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/296) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/297) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/298) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/299) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/300) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/301) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/302) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/303) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/304) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/305) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/307) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/308) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/310) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/311) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/312) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/313) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/314) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/315) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/316) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/317) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/318) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/319) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/320) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/321) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/322) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/323) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/324) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/325) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/326) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/327) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/328) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/329) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/330) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/331) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/332) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/333) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/334) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/335) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/336) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/337) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/338) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/339) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/340) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/342) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/343) | true |
| Depots | a: Open proposal | URL changed (http://localhost:3020/depots -> http://localhost:3020/proposals/344) | true |
| Weekly run | a: Home | URL changed (http://localhost:3020/run -> http://localhost:3020/) | true |
| Weekly run | a: Exceptions 345 | URL changed (http://localhost:3020/run -> http://localhost:3020/exceptions) | true |
| Weekly run | a: Weekly run Mon | link to the current page - no visible change is correct | true |
| Weekly run | a: Items 2,840 | URL changed (http://localhost:3020/run -> http://localhost:3020/items) | true |
| Weekly run | a: Depots 12 | URL changed (http://localhost:3020/run -> http://localhost:3020/depots) | true |
| Weekly run | a: Proposals 344 | URL changed (http://localhost:3020/run -> http://localhost:3020/proposals) | true |
| Weekly run | a: Forecast accuracy | URL changed (http://localhost:3020/run -> http://localhost:3020/accuracy) | true |
| Weekly run | a: Stock policy | URL changed (http://localhost:3020/run -> http://localhost:3020/policy) | true |
| Weekly run | a: Inventory health | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/inventory) | true |
| Weekly run | a: ABC-VED analysis | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/abc-ved) | true |
| Weekly run | a: Consumption trends | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/consumption) | true |
| Weekly run | a: Vendor performance | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/vendors) | true |
| Weekly run | a: Orders and dues | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/orders) | true |
| Weekly run | a: Decisions and impact | URL changed (http://localhost:3020/run -> http://localhost:3020/analytics/impact) | true |
| Weekly run | a: Data sources | URL changed (http://localhost:3020/run -> http://localhost:3020/sources) | true |
| Weekly run | a: Audit log | URL changed (http://localhost:3020/run -> http://localhost:3020/audit) | true |
| Weekly run | select: Viewing as | visible state changed | true |
| Weekly run | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Weekly run | a: Ask Bodham | URL changed (http://localhost:3020/run -> http://localhost:3020/items) | true |
| Weekly run | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Weekly run | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Forecast accuracy | a: Home | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/) | true |
| Forecast accuracy | a: Exceptions 345 | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/exceptions) | true |
| Forecast accuracy | a: Weekly run Mon | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/run) | true |
| Forecast accuracy | a: Items 2,840 | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items) | true |
| Forecast accuracy | a: Depots 12 | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/depots) | true |
| Forecast accuracy | a: Proposals 344 | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/proposals) | true |
| Forecast accuracy | a: Forecast accuracy | link to the current page - no visible change is correct | true |
| Forecast accuracy | a: Stock policy | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/policy) | true |
| Forecast accuracy | a: Inventory health | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/inventory) | true |
| Forecast accuracy | a: ABC-VED analysis | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/abc-ved) | true |
| Forecast accuracy | a: Consumption trends | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/consumption) | true |
| Forecast accuracy | a: Vendor performance | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/vendors) | true |
| Forecast accuracy | a: Orders and dues | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/orders) | true |
| Forecast accuracy | a: Decisions and impact | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/analytics/impact) | true |
| Forecast accuracy | a: Data sources | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/sources) | true |
| Forecast accuracy | a: Audit log | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/audit) | true |
| Forecast accuracy | select: Viewing as | visible state changed | true |
| Forecast accuracy | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Forecast accuracy | a: Ask Bodham | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items) | true |
| Forecast accuracy | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Forecast accuracy | select: Last 12 weeks | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/accuracy?weeks=4) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3010%205793/WD-G) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3019%203787/WD-G) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3021%208370/WD-L) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3018%205615/WD-I) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3010%206752/WD-F) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3018%205535/WD-H) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3015%207239/WD-C) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3013%201489/WD-K) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3018%205289/WD-F) | true |
| Forecast accuracy | a: Open | URL changed (http://localhost:3020/accuracy -> http://localhost:3020/items/3020%206016/WD-D) | true |
| Stock policy | a: Home | URL changed (http://localhost:3020/policy -> http://localhost:3020/) | true |
| Stock policy | a: Exceptions 345 | URL changed (http://localhost:3020/policy -> http://localhost:3020/exceptions) | true |
| Stock policy | a: Weekly run Mon | URL changed (http://localhost:3020/policy -> http://localhost:3020/run) | true |
| Stock policy | a: Items 2,840 | URL changed (http://localhost:3020/policy -> http://localhost:3020/items) | true |
| Stock policy | a: Depots 12 | URL changed (http://localhost:3020/policy -> http://localhost:3020/depots) | true |
| Stock policy | a: Proposals 344 | URL changed (http://localhost:3020/policy -> http://localhost:3020/proposals) | true |
| Stock policy | a: Forecast accuracy | URL changed (http://localhost:3020/policy -> http://localhost:3020/accuracy) | true |
| Stock policy | a: Stock policy | link to the current page - no visible change is correct | true |
| Stock policy | a: Inventory health | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/inventory) | true |
| Stock policy | a: ABC-VED analysis | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/abc-ved) | true |
| Stock policy | a: Consumption trends | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/consumption) | true |
| Stock policy | a: Vendor performance | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/vendors) | true |
| Stock policy | a: Orders and dues | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/orders) | true |
| Stock policy | a: Decisions and impact | URL changed (http://localhost:3020/policy -> http://localhost:3020/analytics/impact) | true |
| Stock policy | a: Data sources | URL changed (http://localhost:3020/policy -> http://localhost:3020/sources) | true |
| Stock policy | a: Audit log | URL changed (http://localhost:3020/policy -> http://localhost:3020/audit) | true |
| Stock policy | select: Viewing as | visible state changed | true |
| Stock policy | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Stock policy | a: Ask Bodham | URL changed (http://localhost:3020/policy -> http://localhost:3020/items) | true |
| Stock policy | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Stock policy | button: Save as draft | visible state changed | true |
| Stock policy | button: Send for approval | visible state changed | true |
| Data sources | a: Home | URL changed (http://localhost:3020/sources -> http://localhost:3020/) | true |
| Data sources | a: Exceptions 345 | URL changed (http://localhost:3020/sources -> http://localhost:3020/exceptions) | true |
| Data sources | a: Weekly run Mon | URL changed (http://localhost:3020/sources -> http://localhost:3020/run) | true |
| Data sources | a: Items 2,840 | URL changed (http://localhost:3020/sources -> http://localhost:3020/items) | true |
| Data sources | a: Depots 12 | URL changed (http://localhost:3020/sources -> http://localhost:3020/depots) | true |
| Data sources | a: Proposals 344 | URL changed (http://localhost:3020/sources -> http://localhost:3020/proposals) | true |
| Data sources | a: Forecast accuracy | URL changed (http://localhost:3020/sources -> http://localhost:3020/accuracy) | true |
| Data sources | a: Stock policy | URL changed (http://localhost:3020/sources -> http://localhost:3020/policy) | true |
| Data sources | a: Inventory health | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/inventory) | true |
| Data sources | a: ABC-VED analysis | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/abc-ved) | true |
| Data sources | a: Consumption trends | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/consumption) | true |
| Data sources | a: Vendor performance | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/vendors) | true |
| Data sources | a: Orders and dues | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/orders) | true |
| Data sources | a: Decisions and impact | URL changed (http://localhost:3020/sources -> http://localhost:3020/analytics/impact) | true |
| Data sources | a: Data sources | link to the current page - no visible change is correct | true |
| Data sources | a: Audit log | URL changed (http://localhost:3020/sources -> http://localhost:3020/audit) | true |
| Data sources | select: Viewing as | visible state changed | true |
| Data sources | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Data sources | a: Ask Bodham | URL changed (http://localhost:3020/sources -> http://localhost:3020/items) | true |
| Data sources | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Data sources | button: Run extract now | visible state changed | true |
| Data sources | button: Test connection | visible state changed | true |
| Data sources | button: Test connection | visible state changed | true |
| Data sources | button: Test connection | visible state changed | true |
| Proposals list | a: Home | URL changed (http://localhost:3020/proposals -> http://localhost:3020/) | true |
| Proposals list | a: Exceptions 345 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/exceptions) | true |
| Proposals list | a: Weekly run Mon | URL changed (http://localhost:3020/proposals -> http://localhost:3020/run) | true |
| Proposals list | a: Items 2,840 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/items) | true |
| Proposals list | a: Depots 12 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/depots) | true |
| Proposals list | a: Proposals 344 | link to the current page - no visible change is correct | true |
| Proposals list | a: Forecast accuracy | URL changed (http://localhost:3020/proposals -> http://localhost:3020/accuracy) | true |
| Proposals list | a: Stock policy | URL changed (http://localhost:3020/proposals -> http://localhost:3020/policy) | true |
| Proposals list | a: Inventory health | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/inventory) | true |
| Proposals list | a: ABC-VED analysis | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/abc-ved) | true |
| Proposals list | a: Consumption trends | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/consumption) | true |
| Proposals list | a: Vendor performance | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/vendors) | true |
| Proposals list | a: Orders and dues | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/orders) | true |
| Proposals list | a: Decisions and impact | URL changed (http://localhost:3020/proposals -> http://localhost:3020/analytics/impact) | true |
| Proposals list | a: Data sources | URL changed (http://localhost:3020/proposals -> http://localhost:3020/sources) | true |
| Proposals list | a: Audit log | URL changed (http://localhost:3020/proposals -> http://localhost:3020/audit) | true |
| Proposals list | select: Viewing as | visible state changed | true |
| Proposals list | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Proposals list | a: Ask Bodham | URL changed (http://localhost:3020/proposals -> http://localhost:3020/items) | true |
| Proposals list | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Proposals list | select: Filter by depot | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals?depot=WD-A) | true |
| Proposals list | a: All 345 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals?status=all) | true |
| Proposals list | a: Pending 344 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals?status=pending) | true |
| Proposals list | a: Approved 1 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals?status=approved) | true |
| Proposals list | a: Rejected 0 | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals?status=rejected) | true |
| Proposals list | a: Brake beam | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/345) | true |
| Proposals list | a: Brake beam | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/344) | true |
| Proposals list | a: Centre pivot liner | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/343) | true |
| Proposals list | a: Centre pivot liner | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/342) | true |
| Proposals list | a: Centre pivot liner | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/341) | true |
| Proposals list | a: Air brake hose | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/340) | true |
| Proposals list | a: Air brake hose | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/339) | true |
| Proposals list | a: Side bearer pad | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/338) | true |
| Proposals list | a: Elastomeric pad | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/337) | true |
| Proposals list | a: Elastomeric pad | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/336) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/335) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/334) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/333) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/332) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/331) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/330) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/329) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/328) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/327) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/326) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/325) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/324) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/323) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/322) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/321) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/320) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/319) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/318) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/317) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/316) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/315) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/314) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/313) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/312) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/311) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/310) | true |
| Proposals list | a: Axle generator brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/309) | true |
| Proposals list | a: Axle generator brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/308) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/307) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/306) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/305) | true |
| Proposals list | a: Earth brush | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/304) | true |
| Proposals list | a: Marker light lamp | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/303) | true |
| Proposals list | a: Split pin set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/302) | true |
| Proposals list | a: Split pin set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/301) | true |
| Proposals list | a: High tensile bolt set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/300) | true |
| Proposals list | a: High tensile bolt set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/299) | true |
| Proposals list | a: High tensile bolt set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/298) | true |
| Proposals list | a: High tensile bolt set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/297) | true |
| Proposals list | a: Cotter pin set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/296) | true |
| Proposals list | a: Cotter pin set | URL changed (http://localhost:3020/proposals -> http://localhost:3020/proposals/295) | true |
| Audit log | a: Home | URL changed (http://localhost:3020/audit -> http://localhost:3020/) | true |
| Audit log | a: Exceptions 345 | URL changed (http://localhost:3020/audit -> http://localhost:3020/exceptions) | true |
| Audit log | a: Weekly run Mon | URL changed (http://localhost:3020/audit -> http://localhost:3020/run) | true |
| Audit log | a: Items 2,840 | URL changed (http://localhost:3020/audit -> http://localhost:3020/items) | true |
| Audit log | a: Depots 12 | URL changed (http://localhost:3020/audit -> http://localhost:3020/depots) | true |
| Audit log | a: Proposals 344 | URL changed (http://localhost:3020/audit -> http://localhost:3020/proposals) | true |
| Audit log | a: Forecast accuracy | URL changed (http://localhost:3020/audit -> http://localhost:3020/accuracy) | true |
| Audit log | a: Stock policy | URL changed (http://localhost:3020/audit -> http://localhost:3020/policy) | true |
| Audit log | a: Inventory health | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/inventory) | true |
| Audit log | a: ABC-VED analysis | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/abc-ved) | true |
| Audit log | a: Consumption trends | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/consumption) | true |
| Audit log | a: Vendor performance | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/vendors) | true |
| Audit log | a: Orders and dues | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/orders) | true |
| Audit log | a: Decisions and impact | URL changed (http://localhost:3020/audit -> http://localhost:3020/analytics/impact) | true |
| Audit log | a: Data sources | URL changed (http://localhost:3020/audit -> http://localhost:3020/sources) | true |
| Audit log | a: Audit log | link to the current page - no visible change is correct | true |
| Audit log | select: Viewing as | visible state changed | true |
| Audit log | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Audit log | a: Ask Bodham | URL changed (http://localhost:3020/audit -> http://localhost:3020/items) | true |
| Audit log | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Inventory health | a: Home | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/) | true |
| Analytics: Inventory health | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/exceptions) | true |
| Analytics: Inventory health | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/run) | true |
| Analytics: Inventory health | a: Items 2,840 | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items) | true |
| Analytics: Inventory health | a: Depots 12 | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/depots) | true |
| Analytics: Inventory health | a: Proposals 344 | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/accuracy) | true |
| Analytics: Inventory health | a: Stock policy | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/policy) | true |
| Analytics: Inventory health | a: Inventory health | link to the current page - no visible change is correct | true |
| Analytics: Inventory health | a: ABC-VED analysis | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/abc-ved) | true |
| Analytics: Inventory health | a: Consumption trends | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/consumption) | true |
| Analytics: Inventory health | a: Vendor performance | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/vendors) | true |
| Analytics: Inventory health | a: Orders and dues | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/orders) | true |
| Analytics: Inventory health | a: Decisions and impact | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/impact) | true |
| Analytics: Inventory health | a: Data sources | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/sources) | true |
| Analytics: Inventory health | a: Audit log | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/audit) | true |
| Analytics: Inventory health | select: Viewing as | visible state changed | true |
| Analytics: Inventory health | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: Inventory health | a: Ask Bodham | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items) | true |
| Analytics: Inventory health | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Inventory health | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/inventory/export?table=top_surplus) - not clicked | true |
| Analytics: Inventory health | select: Filter by depot | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?depot=WD-A) | true |
| Analytics: Inventory health | select: Filter by item family | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?family=Bearings) | true |
| Analytics: Inventory health | select: Filter by criticality | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?criticality=safety) | true |
| Analytics: Inventory health | select: Filter by period | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?months=12) | true |
| Analytics: Inventory health | button: Stock value | visible state changed | true |
| Analytics: Inventory health | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/inventory/export?table=top_surplus) - not clicked | true |
| Analytics: Inventory health | button: Item | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?sort=description&dir=desc) | true |
| Analytics: Inventory health | button: Depot | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?sort=depot_code&dir=desc) | true |
| Analytics: Inventory health | button: Surplus qty | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?sort=surplus_qty&dir=desc) | true |
| Analytics: Inventory health | button: Value | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?sort=value&dir=desc) | true |
| Analytics: Inventory health | button: Needy depot | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?sort=needy_depot&dir=desc) | true |
| Analytics: Inventory health | a: Marker light lamp | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3021%200266/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: High tensile bolt set | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3020%208651/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Bearing adapter | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3011%203132/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Vacuum hose | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3014%201490/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Cotter pin set | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3020%208433/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Liner wear plate | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3016%209800/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Guide wear plate | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3016%201184/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Draft gear rubber | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3013%208231/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Liner wear plate | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3016%203829/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Suspension spring | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3012%209943/WD-A) | true |
| Analytics: Inventory health | a: Open transfer | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/proposals) | true |
| Analytics: Inventory health | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/inventory/export?table=non_moving) - not clicked | true |
| Analytics: Inventory health | button: Item | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?non_moving_sort=description&non_moving_dir=desc) | true |
| Analytics: Inventory health | button: Depot | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?non_moving_sort=depot_code&non_moving_dir=desc) | true |
| Analytics: Inventory health | button: Months since issue | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?non_moving_sort=months_since_last_issue&non_moving_dir=desc) | true |
| Analytics: Inventory health | button: Value | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?non_moving_sort=value&non_moving_dir=desc) | true |
| Analytics: Inventory health | button: Suggested action | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?non_moving_sort=action&non_moving_dir=desc) | true |
| Analytics: Inventory health | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3014%205460/WD-A) | true |
| Analytics: Inventory health | a: Wear plate | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3016%202828/WD-A) | true |
| Analytics: Inventory health | a: Composition brake block | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3010%209580/WD-A) | true |
| Analytics: Inventory health | a: Bearing adapter | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3011%204568/WD-A) | true |
| Analytics: Inventory health | a: Draft gear coupler | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3017%207373/WD-A) | true |
| Analytics: Inventory health | a: Composition brake block | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3010%200323/WD-A) | true |
| Analytics: Inventory health | a: Suspension spring | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3012%200051/WD-A) | true |
| Analytics: Inventory health | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3014%205759/WD-A) | true |
| Analytics: Inventory health | a: Bolster liner | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3015%206200/WD-A) | true |
| Analytics: Inventory health | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/items/3014%202742/WD-A) | true |
| Analytics: Inventory health | a: Next | URL changed (http://localhost:3020/analytics/inventory -> http://localhost:3020/analytics/inventory?page=2) | true |
| Analytics: ABC-VED | a: Home | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/) | true |
| Analytics: ABC-VED | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/exceptions) | true |
| Analytics: ABC-VED | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/run) | true |
| Analytics: ABC-VED | a: Items 2,840 | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items) | true |
| Analytics: ABC-VED | a: Depots 12 | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/depots) | true |
| Analytics: ABC-VED | a: Proposals 344 | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/proposals) | true |
| Analytics: ABC-VED | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/accuracy) | true |
| Analytics: ABC-VED | a: Stock policy | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/policy) | true |
| Analytics: ABC-VED | a: Inventory health | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/inventory) | true |
| Analytics: ABC-VED | a: ABC-VED analysis | link to the current page - no visible change is correct | true |
| Analytics: ABC-VED | a: Consumption trends | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/consumption) | true |
| Analytics: ABC-VED | a: Vendor performance | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/vendors) | true |
| Analytics: ABC-VED | a: Orders and dues | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/orders) | true |
| Analytics: ABC-VED | a: Decisions and impact | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/impact) | true |
| Analytics: ABC-VED | a: Data sources | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/sources) | true |
| Analytics: ABC-VED | a: Audit log | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/audit) | true |
| Analytics: ABC-VED | select: Viewing as | visible state changed | true |
| Analytics: ABC-VED | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: ABC-VED | a: Ask Bodham | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items) | true |
| Analytics: ABC-VED | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: ABC-VED | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/abc-ved/export?table=table) - not clicked | true |
| Analytics: ABC-VED | select: Filter by depot | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?depot=WD-A) | true |
| Analytics: ABC-VED | select: Filter by item family | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?family=Bearings) | true |
| Analytics: ABC-VED | select: Filter by criticality | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?criticality=safety) | true |
| Analytics: ABC-VED | select: Filter by period | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?months=12) | true |
| Analytics: ABC-VED | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/abc-ved/export?table=table) - not clicked | true |
| Analytics: ABC-VED | button: Item | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=description&dir=desc) | true |
| Analytics: ABC-VED | button: Family | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=family&dir=desc) | true |
| Analytics: ABC-VED | button: ABC | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=abc_class&dir=desc) | true |
| Analytics: ABC-VED | button: VED | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=ved_class&dir=desc) | true |
| Analytics: ABC-VED | button: Annual value | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=annual_value&dir=desc) | true |
| Analytics: ABC-VED | button: Service level | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=service_level&dir=desc) | true |
| Analytics: ABC-VED | button: Review cadence | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=review_period&dir=desc) | true |
| Analytics: ABC-VED | button: Stock value | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?sort=stock_value&dir=desc) | true |
| Analytics: ABC-VED | a: Side bearer pad | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3015+0039) | true |
| Analytics: ABC-VED | a: Marker light lamp | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3021+0266) | true |
| Analytics: ABC-VED | a: Draft gear rubber | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3013+1508) | true |
| Analytics: ABC-VED | a: Axle box bearing | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3011+1970) | true |
| Analytics: ABC-VED | a: Coupler knuckle | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3017+8052) | true |
| Analytics: ABC-VED | a: Bogie frame side member | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3019+3518) | true |
| Analytics: ABC-VED | a: Composition brake block | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3010+9580) | true |
| Analytics: ABC-VED | a: Draft gear coupler | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3017+5751) | true |
| Analytics: ABC-VED | a: Split pin set | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3020+1337) | true |
| Analytics: ABC-VED | a: Leaf spring | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/items?q=3012+1582) | true |
| Analytics: ABC-VED | a: Next | URL changed (http://localhost:3020/analytics/abc-ved -> http://localhost:3020/analytics/abc-ved?page=2) | true |
| Analytics: Consumption trends | a: Home | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/) | true |
| Analytics: Consumption trends | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/exceptions) | true |
| Analytics: Consumption trends | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/run) | true |
| Analytics: Consumption trends | a: Items 2,840 | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items) | true |
| Analytics: Consumption trends | a: Depots 12 | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/depots) | true |
| Analytics: Consumption trends | a: Proposals 344 | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/proposals) | true |
| Analytics: Consumption trends | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/accuracy) | true |
| Analytics: Consumption trends | a: Stock policy | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/policy) | true |
| Analytics: Consumption trends | a: Inventory health | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/inventory) | true |
| Analytics: Consumption trends | a: ABC-VED analysis | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/abc-ved) | true |
| Analytics: Consumption trends | a: Consumption trends | link to the current page - no visible change is correct | true |
| Analytics: Consumption trends | a: Vendor performance | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/vendors) | true |
| Analytics: Consumption trends | a: Orders and dues | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/orders) | true |
| Analytics: Consumption trends | a: Decisions and impact | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/impact) | true |
| Analytics: Consumption trends | a: Data sources | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/sources) | true |
| Analytics: Consumption trends | a: Audit log | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/audit) | true |
| Analytics: Consumption trends | select: Viewing as | visible state changed | true |
| Analytics: Consumption trends | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: Consumption trends | a: Ask Bodham | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items) | true |
| Analytics: Consumption trends | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Consumption trends | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/consumption/export?table=movers) - not clicked | true |
| Analytics: Consumption trends | select: Filter by depot | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?depot=WD-A) | true |
| Analytics: Consumption trends | select: Filter by item family | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?family=Bearings) | true |
| Analytics: Consumption trends | select: Filter by criticality | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?criticality=safety) | true |
| Analytics: Consumption trends | select: Filter by period | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?months=12) | true |
| Analytics: Consumption trends | button: Bearings | visible state changed | true |
| Analytics: Consumption trends | button: Bogie frames | visible state changed | true |
| Analytics: Consumption trends | button: Brake gear | visible state changed | true |
| Analytics: Consumption trends | button: Couplers | visible state changed | true |
| Analytics: Consumption trends | button: Elastomeric parts | visible state changed | true |
| Analytics: Consumption trends | button: Electrical parts | visible state changed | true |
| Analytics: Consumption trends | button: Fasteners | visible state changed | true |
| Analytics: Consumption trends | button: Hoses and pipes | visible state changed | true |
| Analytics: Consumption trends | button: Pivot and liner parts | visible state changed | true |
| Analytics: Consumption trends | button: Springs | visible state changed | true |
| Analytics: Consumption trends | button: Underframe parts | visible state changed | true |
| Analytics: Consumption trends | button: Wear parts | visible state changed | true |
| Analytics: Consumption trends | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/consumption/export?table=movers) - not clicked | true |
| Analytics: Consumption trends | button: Item | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?sort=description&dir=desc) | true |
| Analytics: Consumption trends | button: Depot | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?sort=depot_code&dir=desc) | true |
| Analytics: Consumption trends | button: Last 6 months | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?sort=last_6mo&dir=desc) | true |
| Analytics: Consumption trends | button: Prior 6 months | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?sort=prior_6mo&dir=desc) | true |
| Analytics: Consumption trends | button: Change | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?sort=change_pct&dir=desc) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%200248/WD-A) | true |
| Analytics: Consumption trends | a: Earth brush | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3021%208042/WD-A) | true |
| Analytics: Consumption trends | a: Suspension spring | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3012%201292/WD-A) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%200323/WD-A) | true |
| Analytics: Consumption trends | a: Liner wear plate | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3016%204737/WD-A) | true |
| Analytics: Consumption trends | a: Earth brush | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3021%208370/WD-A) | true |
| Analytics: Consumption trends | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3014%205759/WD-A) | true |
| Analytics: Consumption trends | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3014%200047/WD-A) | true |
| Analytics: Consumption trends | a: Bogie bolster | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3019%208520/WD-A) | true |
| Analytics: Consumption trends | a: Centre pivot liner | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3015%201810/WD-A) | true |
| Analytics: Consumption trends | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/consumption/export?table=level_shifts) - not clicked | true |
| Analytics: Consumption trends | a: Brake beam | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%200132/WD-A) | true |
| Analytics: Consumption trends | a: Brake cylinder piston | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%200262/WD-A) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%200323/WD-A) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%202217/WD-A) | true |
| Analytics: Consumption trends | a: Brake shoe key | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%203654/WD-A) | true |
| Analytics: Consumption trends | a: Brake shoe key | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%205793/WD-A) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%207098/WD-A) | true |
| Analytics: Consumption trends | a: Brake cylinder piston | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%209275/WD-A) | true |
| Analytics: Consumption trends | a: Composition brake block | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3010%209580/WD-A) | true |
| Analytics: Consumption trends | a: Roller bearing, cartridge type | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/items/3011%201693/WD-A) | true |
| Analytics: Consumption trends | a: Next | URL changed (http://localhost:3020/analytics/consumption -> http://localhost:3020/analytics/consumption?page=2) | true |
| Analytics: Vendor performance | a: Home | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/) | true |
| Analytics: Vendor performance | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/exceptions) | true |
| Analytics: Vendor performance | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/run) | true |
| Analytics: Vendor performance | a: Items 2,840 | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items) | true |
| Analytics: Vendor performance | a: Depots 12 | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/depots) | true |
| Analytics: Vendor performance | a: Proposals 344 | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/proposals) | true |
| Analytics: Vendor performance | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/accuracy) | true |
| Analytics: Vendor performance | a: Stock policy | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/policy) | true |
| Analytics: Vendor performance | a: Inventory health | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/inventory) | true |
| Analytics: Vendor performance | a: ABC-VED analysis | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/abc-ved) | true |
| Analytics: Vendor performance | a: Consumption trends | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/consumption) | true |
| Analytics: Vendor performance | a: Vendor performance | link to the current page - no visible change is correct | true |
| Analytics: Vendor performance | a: Orders and dues | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/orders) | true |
| Analytics: Vendor performance | a: Decisions and impact | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/impact) | true |
| Analytics: Vendor performance | a: Data sources | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/sources) | true |
| Analytics: Vendor performance | a: Audit log | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/audit) | true |
| Analytics: Vendor performance | select: Viewing as | visible state changed | true |
| Analytics: Vendor performance | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: Vendor performance | a: Ask Bodham | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items) | true |
| Analytics: Vendor performance | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Vendor performance | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/vendors/export?table=scorecard) - not clicked | true |
| Analytics: Vendor performance | select: Filter by depot | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?depot=WD-A) | true |
| Analytics: Vendor performance | select: Filter by item family | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?family=Bearings) | true |
| Analytics: Vendor performance | select: Filter by criticality | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?criticality=safety) | true |
| Analytics: Vendor performance | select: Filter by period | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?months=12) | true |
| Analytics: Vendor performance | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/vendors/export?table=scorecard) - not clicked | true |
| Analytics: Vendor performance | button: Vendor | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=vendor_name&dir=desc) | true |
| Analytics: Vendor performance | button: Group | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=vendor_group&dir=desc) | true |
| Analytics: Vendor performance | button: Orders | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=orders_count&dir=desc) | true |
| Analytics: Vendor performance | button: Value | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=value&dir=desc) | true |
| Analytics: Vendor performance | button: Delivered within 15d | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=delivered_within_window_pct&dir=desc) | true |
| Analytics: Vendor performance | button: Avg delay | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=avg_delay_days&dir=desc) | true |
| Analytics: Vendor performance | button: Band | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=band&dir=desc) | true |
| Analytics: Vendor performance | button: Trend | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?sort=trend_pct&dir=desc) | true |
| Analytics: Vendor performance | button: Delivered within 15d | visible state changed | true |
| Analytics: Vendor performance | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/vendors/export?table=single_source) - not clicked | true |
| Analytics: Vendor performance | a: Bogie bolster | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3019+3739) | true |
| Analytics: Vendor performance | a: Draft gear rubber | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3013+9562) | true |
| Analytics: Vendor performance | a: Bearing adapter | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3011+3132) | true |
| Analytics: Vendor performance | a: Elastomeric pad | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3013+9455) | true |
| Analytics: Vendor performance | a: Bolster liner | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3015+1335) | true |
| Analytics: Vendor performance | a: Underframe bracket | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3018+7432) | true |
| Analytics: Vendor performance | a: Rubber buffer pad | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3013+7049) | true |
| Analytics: Vendor performance | a: Brake pipe coupling | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3014+5460) | true |
| Analytics: Vendor performance | a: Coupler knuckle | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3017+2856) | true |
| Analytics: Vendor performance | a: Split pin set | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/items?q=3020+1337) | true |
| Analytics: Vendor performance | a: Next | URL changed (http://localhost:3020/analytics/vendors -> http://localhost:3020/analytics/vendors?page=2) | true |
| Analytics: Orders and dues | a: Home | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/) | true |
| Analytics: Orders and dues | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/exceptions) | true |
| Analytics: Orders and dues | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/run) | true |
| Analytics: Orders and dues | a: Items 2,840 | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items) | true |
| Analytics: Orders and dues | a: Depots 12 | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/depots) | true |
| Analytics: Orders and dues | a: Proposals 344 | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals) | true |
| Analytics: Orders and dues | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/accuracy) | true |
| Analytics: Orders and dues | a: Stock policy | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/policy) | true |
| Analytics: Orders and dues | a: Inventory health | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/inventory) | true |
| Analytics: Orders and dues | a: ABC-VED analysis | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/abc-ved) | true |
| Analytics: Orders and dues | a: Consumption trends | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/consumption) | true |
| Analytics: Orders and dues | a: Vendor performance | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/vendors) | true |
| Analytics: Orders and dues | a: Orders and dues | link to the current page - no visible change is correct | true |
| Analytics: Orders and dues | a: Decisions and impact | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/impact) | true |
| Analytics: Orders and dues | a: Data sources | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/sources) | true |
| Analytics: Orders and dues | a: Audit log | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/audit) | true |
| Analytics: Orders and dues | select: Viewing as | visible state changed | true |
| Analytics: Orders and dues | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: Orders and dues | a: Ask Bodham | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items) | true |
| Analytics: Orders and dues | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Orders and dues | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/orders/export?table=at_risk) - not clicked | true |
| Analytics: Orders and dues | select: Filter by depot | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?depot=WD-A) | true |
| Analytics: Orders and dues | select: Filter by item family | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?family=Bearings) | true |
| Analytics: Orders and dues | select: Filter by criticality | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?criticality=safety) | true |
| Analytics: Orders and dues | select: Filter by period | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?months=12) | true |
| Analytics: Orders and dues | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/orders/export?table=at_risk) - not clicked | true |
| Analytics: Orders and dues | button: PO | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=po_no&dir=desc) | true |
| Analytics: Orders and dues | button: Item | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=description&dir=desc) | true |
| Analytics: Orders and dues | button: Depot | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=depot_code&dir=desc) | true |
| Analytics: Orders and dues | button: Vendor | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=vendor_name&dir=desc) | true |
| Analytics: Orders and dues | button: Due | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=due_on&dir=desc) | true |
| Analytics: Orders and dues | button: Days late | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=days_late&dir=desc) | true |
| Analytics: Orders and dues | button: Cover left | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=days_of_cover&dir=desc) | true |
| Analytics: Orders and dues | button: Gap days | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?sort=gap_days&dir=desc) | true |
| Analytics: Orders and dues | a: Coil spring, outer | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3012%205850/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/78) | true |
| Analytics: Orders and dues | a: Draft gear rubber | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3013%209562/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/111) | true |
| Analytics: Orders and dues | a: Marker light lamp | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3021%207727/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/328) | true |
| Analytics: Orders and dues | a: Composition brake block | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3010%207343/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/23) | true |
| Analytics: Orders and dues | a: Draft gear coupler | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3017%200064/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/191) | true |
| Analytics: Orders and dues | a: Liner wear plate | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3016%208010/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/183) | true |
| Analytics: Orders and dues | a: Bogie bolster | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3019%208520/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/269) | true |
| Analytics: Orders and dues | a: Bogie frame side member | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3019%203716/WD-A) | true |
| Analytics: Orders and dues | a: Roller bearing, cartridge type | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3011%200352/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/31) | true |
| Analytics: Orders and dues | a: Elastomeric pad | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/items/3013%201522/WD-A) | true |
| Analytics: Orders and dues | a: Open | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/proposals/90) | true |
| Analytics: Orders and dues | a: Next | URL changed (http://localhost:3020/analytics/orders -> http://localhost:3020/analytics/orders?page=2) | true |
| Analytics: Decisions and impact | a: Home | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/) | true |
| Analytics: Decisions and impact | a: Exceptions 345 | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/exceptions) | true |
| Analytics: Decisions and impact | a: Weekly run Mon | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/run) | true |
| Analytics: Decisions and impact | a: Items 2,840 | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/items) | true |
| Analytics: Decisions and impact | a: Depots 12 | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/depots) | true |
| Analytics: Decisions and impact | a: Proposals 344 | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/proposals) | true |
| Analytics: Decisions and impact | a: Forecast accuracy | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/accuracy) | true |
| Analytics: Decisions and impact | a: Stock policy | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/policy) | true |
| Analytics: Decisions and impact | a: Inventory health | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/inventory) | true |
| Analytics: Decisions and impact | a: ABC-VED analysis | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/abc-ved) | true |
| Analytics: Decisions and impact | a: Consumption trends | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/consumption) | true |
| Analytics: Decisions and impact | a: Vendor performance | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/vendors) | true |
| Analytics: Decisions and impact | a: Orders and dues | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/orders) | true |
| Analytics: Decisions and impact | a: Decisions and impact | link to the current page - no visible change is correct | true |
| Analytics: Decisions and impact | a: Data sources | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/sources) | true |
| Analytics: Decisions and impact | a: Audit log | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/audit) | true |
| Analytics: Decisions and impact | select: Viewing as | visible state changed | true |
| Analytics: Decisions and impact | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| Analytics: Decisions and impact | a: Ask Bodham | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/items) | true |
| Analytics: Decisions and impact | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| Analytics: Decisions and impact | a: Export CSV | external link (http://127.0.0.1:8020/sanchay/analytics/impact/export?table=by_depot) - not clicked | true |
| Analytics: Decisions and impact | select: Filter by depot | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/impact?depot=WD-A) | true |
| Analytics: Decisions and impact | select: Filter by item family | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/impact?family=Bearings) | true |
| Analytics: Decisions and impact | select: Filter by criticality | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/impact?criticality=safety) | true |
| Analytics: Decisions and impact | select: Filter by period | URL changed (http://localhost:3020/analytics/impact -> http://localhost:3020/analytics/impact?months=12) | true |
| Analytics: Decisions and impact | a: Clear filters | link to the current page - no visible change is correct | true |
| State S01 | a: Home | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/) | true |
| State S01 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/exceptions) | true |
| State S01 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/run) | true |
| State S01 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/items) | true |
| State S01 | a: Depots 12 | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/depots) | true |
| State S01 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/proposals) | true |
| State S01 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/accuracy) | true |
| State S01 | a: Stock policy | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/policy) | true |
| State S01 | a: Inventory health | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/inventory) | true |
| State S01 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/abc-ved) | true |
| State S01 | a: Consumption trends | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/consumption) | true |
| State S01 | a: Vendor performance | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/vendors) | true |
| State S01 | a: Orders and dues | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/orders) | true |
| State S01 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/analytics/impact) | true |
| State S01 | a: Data sources | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/sources) | true |
| State S01 | a: Audit log | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/audit) | true |
| State S01 | select: Viewing as | visible state changed | true |
| State S01 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S01 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/items) | true |
| State S01 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S01 | a: Connect a source | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/sources) | true |
| State S01 | a: Read the setup note | URL changed (http://localhost:3020/?state=s01 -> http://localhost:3020/sources) | true |
| State S02 | a: Home | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/) | true |
| State S02 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/exceptions) | true |
| State S02 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/run) | true |
| State S02 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/items) | true |
| State S02 | a: Depots 12 | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/depots) | true |
| State S02 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/proposals) | true |
| State S02 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/accuracy) | true |
| State S02 | a: Stock policy | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/policy) | true |
| State S02 | a: Inventory health | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/inventory) | true |
| State S02 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/abc-ved) | true |
| State S02 | a: Consumption trends | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/consumption) | true |
| State S02 | a: Vendor performance | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/vendors) | true |
| State S02 | a: Orders and dues | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/orders) | true |
| State S02 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/analytics/impact) | true |
| State S02 | a: Data sources | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/sources) | true |
| State S02 | a: Audit log | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/audit) | true |
| State S02 | select: Viewing as | visible state changed | true |
| State S02 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S02 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s02 -> http://localhost:3020/items) | true |
| State S02 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S03 | a: Home | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/) | true |
| State S03 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/exceptions) | true |
| State S03 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/run) | true |
| State S03 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/items) | true |
| State S03 | a: Depots 12 | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/depots) | true |
| State S03 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/proposals) | true |
| State S03 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/accuracy) | true |
| State S03 | a: Stock policy | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/policy) | true |
| State S03 | a: Inventory health | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/inventory) | true |
| State S03 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/abc-ved) | true |
| State S03 | a: Consumption trends | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/consumption) | true |
| State S03 | a: Vendor performance | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/vendors) | true |
| State S03 | a: Orders and dues | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/orders) | true |
| State S03 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/analytics/impact) | true |
| State S03 | a: Data sources | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/sources) | true |
| State S03 | a: Audit log | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/audit) | true |
| State S03 | select: Viewing as | visible state changed | true |
| State S03 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S03 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s03 -> http://localhost:3020/items) | true |
| State S03 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S04 | a: Home | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/) | true |
| State S04 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/exceptions) | true |
| State S04 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/run) | true |
| State S04 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/items) | true |
| State S04 | a: Depots 12 | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/depots) | true |
| State S04 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals) | true |
| State S04 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/accuracy) | true |
| State S04 | a: Stock policy | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/policy) | true |
| State S04 | a: Inventory health | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/inventory) | true |
| State S04 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/abc-ved) | true |
| State S04 | a: Consumption trends | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/consumption) | true |
| State S04 | a: Vendor performance | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/vendors) | true |
| State S04 | a: Orders and dues | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/orders) | true |
| State S04 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/analytics/impact) | true |
| State S04 | a: Data sources | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/sources) | true |
| State S04 | a: Audit log | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/audit) | true |
| State S04 | select: Viewing as | visible state changed | true |
| State S04 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S04 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/items) | true |
| State S04 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S04 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/29) | true |
| State S04 | button: Review proposal | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/29) | true |
| State S04 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/54) | true |
| State S04 | button: Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/54) | true |
| State S04 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/56) | true |
| State S04 | button: Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/56) | true |
| State S04 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/66) | true |
| State S04 | button: Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/66) | true |
| State S04 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/98) | true |
| State S04 | button: Review | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/proposals/98) | true |
| State S04 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s04 -> http://localhost:3020/exceptions) | true |
| State S05 | a: Home | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/) | true |
| State S05 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/exceptions) | true |
| State S05 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/run) | true |
| State S05 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/items) | true |
| State S05 | a: Depots 12 | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/depots) | true |
| State S05 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals) | true |
| State S05 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/accuracy) | true |
| State S05 | a: Stock policy | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/policy) | true |
| State S05 | a: Inventory health | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/inventory) | true |
| State S05 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/abc-ved) | true |
| State S05 | a: Consumption trends | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/consumption) | true |
| State S05 | a: Vendor performance | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/vendors) | true |
| State S05 | a: Orders and dues | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/orders) | true |
| State S05 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/analytics/impact) | true |
| State S05 | a: Data sources | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/sources) | true |
| State S05 | a: Audit log | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/audit) | true |
| State S05 | select: Viewing as | visible state changed | true |
| State S05 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S05 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/items) | true |
| State S05 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S05 | button: Run extract now | nothing visibly happened | false |
| State S05 | a: See details | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/sources) | true |
| State S05 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/29) | true |
| State S05 | button: Review proposal | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/29) | true |
| State S05 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/54) | true |
| State S05 | button: Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/54) | true |
| State S05 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/56) | true |
| State S05 | button: Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/56) | true |
| State S05 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/66) | true |
| State S05 | button: Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/66) | true |
| State S05 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/98) | true |
| State S05 | button: Review | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/proposals/98) | true |
| State S05 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s05 -> http://localhost:3020/exceptions) | true |
| State S06 | a: Home | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/) | true |
| State S06 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/exceptions) | true |
| State S06 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/run) | true |
| State S06 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/items) | true |
| State S06 | a: Depots 12 | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/depots) | true |
| State S06 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals) | true |
| State S06 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/accuracy) | true |
| State S06 | a: Stock policy | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/policy) | true |
| State S06 | a: Inventory health | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/inventory) | true |
| State S06 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/abc-ved) | true |
| State S06 | a: Consumption trends | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/consumption) | true |
| State S06 | a: Vendor performance | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/vendors) | true |
| State S06 | a: Orders and dues | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/orders) | true |
| State S06 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/analytics/impact) | true |
| State S06 | a: Data sources | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/sources) | true |
| State S06 | a: Audit log | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/audit) | true |
| State S06 | select: Viewing as | visible state changed | true |
| State S06 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S06 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/items) | true |
| State S06 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S06 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/29) | true |
| State S06 | button: Review proposal | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/29) | true |
| State S06 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/54) | true |
| State S06 | button: Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/54) | true |
| State S06 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/56) | true |
| State S06 | button: Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/56) | true |
| State S06 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/66) | true |
| State S06 | button: Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/66) | true |
| State S06 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/98) | true |
| State S06 | button: Review | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/proposals/98) | true |
| State S06 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s06 -> http://localhost:3020/exceptions) | true |
| State S07 | a: Home | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/) | true |
| State S07 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/exceptions) | true |
| State S07 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/run) | true |
| State S07 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/items) | true |
| State S07 | a: Depots 12 | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/depots) | true |
| State S07 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals) | true |
| State S07 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/accuracy) | true |
| State S07 | a: Stock policy | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/policy) | true |
| State S07 | a: Inventory health | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/inventory) | true |
| State S07 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/abc-ved) | true |
| State S07 | a: Consumption trends | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/consumption) | true |
| State S07 | a: Vendor performance | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/vendors) | true |
| State S07 | a: Orders and dues | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/orders) | true |
| State S07 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/analytics/impact) | true |
| State S07 | a: Data sources | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/sources) | true |
| State S07 | a: Audit log | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/audit) | true |
| State S07 | select: Viewing as | visible state changed | true |
| State S07 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S07 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/items) | true |
| State S07 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S07 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/29) | true |
| State S07 | button: Review proposal | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/29) | true |
| State S07 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/54) | true |
| State S07 | button: Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/54) | true |
| State S07 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/56) | true |
| State S07 | button: Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/56) | true |
| State S07 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/66) | true |
| State S07 | button: Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/66) | true |
| State S07 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/98) | true |
| State S07 | button: Review | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/proposals/98) | true |
| State S07 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s07 -> http://localhost:3020/exceptions) | true |
| State S08 | a: Home | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/) | true |
| State S08 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/exceptions) | true |
| State S08 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/run) | true |
| State S08 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/items) | true |
| State S08 | a: Depots 12 | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/depots) | true |
| State S08 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals) | true |
| State S08 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/accuracy) | true |
| State S08 | a: Stock policy | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/policy) | true |
| State S08 | a: Inventory health | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/inventory) | true |
| State S08 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/abc-ved) | true |
| State S08 | a: Consumption trends | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/consumption) | true |
| State S08 | a: Vendor performance | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/vendors) | true |
| State S08 | a: Orders and dues | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/orders) | true |
| State S08 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/analytics/impact) | true |
| State S08 | a: Data sources | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/sources) | true |
| State S08 | a: Audit log | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/audit) | true |
| State S08 | select: Viewing as | visible state changed | true |
| State S08 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S08 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/items) | true |
| State S08 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S08 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/29) | true |
| State S08 | button: Review proposal | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/29) | true |
| State S08 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/54) | true |
| State S08 | button: Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/54) | true |
| State S08 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/56) | true |
| State S08 | button: Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/56) | true |
| State S08 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/66) | true |
| State S08 | button: Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/66) | true |
| State S08 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/98) | true |
| State S08 | button: Review | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/proposals/98) | true |
| State S08 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s08 -> http://localhost:3020/exceptions) | true |
| State S09 | a: Home | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/) | true |
| State S09 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/exceptions) | true |
| State S09 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/run) | true |
| State S09 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/items) | true |
| State S09 | a: Depots 12 | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/depots) | true |
| State S09 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals) | true |
| State S09 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/accuracy) | true |
| State S09 | a: Stock policy | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/policy) | true |
| State S09 | a: Inventory health | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/inventory) | true |
| State S09 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/abc-ved) | true |
| State S09 | a: Consumption trends | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/consumption) | true |
| State S09 | a: Vendor performance | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/vendors) | true |
| State S09 | a: Orders and dues | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/orders) | true |
| State S09 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/analytics/impact) | true |
| State S09 | a: Data sources | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/sources) | true |
| State S09 | a: Audit log | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/audit) | true |
| State S09 | select: Viewing as | visible state changed | true |
| State S09 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S09 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/items) | true |
| State S09 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S09 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/29) | true |
| State S09 | button: Review proposal | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/29) | true |
| State S09 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/54) | true |
| State S09 | button: Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/54) | true |
| State S09 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/56) | true |
| State S09 | button: Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/56) | true |
| State S09 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/66) | true |
| State S09 | button: Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/66) | true |
| State S09 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/98) | true |
| State S09 | button: Review | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/proposals/98) | true |
| State S09 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s09 -> http://localhost:3020/exceptions) | true |
| State S10 | a: Home | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/) | true |
| State S10 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/exceptions) | true |
| State S10 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/run) | true |
| State S10 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/items) | true |
| State S10 | a: Depots 12 | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/depots) | true |
| State S10 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals) | true |
| State S10 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/accuracy) | true |
| State S10 | a: Stock policy | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/policy) | true |
| State S10 | a: Inventory health | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/inventory) | true |
| State S10 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/abc-ved) | true |
| State S10 | a: Consumption trends | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/consumption) | true |
| State S10 | a: Vendor performance | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/vendors) | true |
| State S10 | a: Orders and dues | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/orders) | true |
| State S10 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/analytics/impact) | true |
| State S10 | a: Data sources | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/sources) | true |
| State S10 | a: Audit log | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/audit) | true |
| State S10 | select: Viewing as | visible state changed | true |
| State S10 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S10 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/items) | true |
| State S10 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S10 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/29) | true |
| State S10 | button: Review proposal | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/29) | true |
| State S10 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/54) | true |
| State S10 | button: Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/54) | true |
| State S10 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/56) | true |
| State S10 | button: Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/56) | true |
| State S10 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/66) | true |
| State S10 | button: Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/66) | true |
| State S10 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/98) | true |
| State S10 | button: Review | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/proposals/98) | true |
| State S10 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s10 -> http://localhost:3020/exceptions) | true |
| State S11 | a: Home | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/) | true |
| State S11 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/exceptions) | true |
| State S11 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/run) | true |
| State S11 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/items) | true |
| State S11 | a: Depots 12 | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/depots) | true |
| State S11 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals) | true |
| State S11 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/accuracy) | true |
| State S11 | a: Stock policy | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/policy) | true |
| State S11 | a: Inventory health | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/inventory) | true |
| State S11 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/abc-ved) | true |
| State S11 | a: Consumption trends | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/consumption) | true |
| State S11 | a: Vendor performance | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/vendors) | true |
| State S11 | a: Orders and dues | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/orders) | true |
| State S11 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/analytics/impact) | true |
| State S11 | a: Data sources | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/sources) | true |
| State S11 | a: Audit log | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/audit) | true |
| State S11 | select: Viewing as | visible state changed | true |
| State S11 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S11 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/items) | true |
| State S11 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S11 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/29) | true |
| State S11 | button: Review proposal | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/29) | true |
| State S11 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/54) | true |
| State S11 | button: Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/54) | true |
| State S11 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/56) | true |
| State S11 | button: Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/56) | true |
| State S11 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/66) | true |
| State S11 | button: Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/66) | true |
| State S11 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/98) | true |
| State S11 | button: Review | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/proposals/98) | true |
| State S11 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s11 -> http://localhost:3020/exceptions) | true |
| State S12 | a: Home | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/) | true |
| State S12 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/exceptions) | true |
| State S12 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/run) | true |
| State S12 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/items) | true |
| State S12 | a: Depots 12 | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/depots) | true |
| State S12 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals) | true |
| State S12 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/accuracy) | true |
| State S12 | a: Stock policy | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/policy) | true |
| State S12 | a: Inventory health | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/inventory) | true |
| State S12 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/abc-ved) | true |
| State S12 | a: Consumption trends | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/consumption) | true |
| State S12 | a: Vendor performance | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/vendors) | true |
| State S12 | a: Orders and dues | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/orders) | true |
| State S12 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/analytics/impact) | true |
| State S12 | a: Data sources | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/sources) | true |
| State S12 | a: Audit log | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/audit) | true |
| State S12 | select: Viewing as | visible state changed | true |
| State S12 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S12 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/items) | true |
| State S12 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
| State S12 | a: 0 DAYS Composition brake block PL 3010 9580 Safety item Revi | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/29) | true |
| State S12 | button: Review proposal | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/29) | true |
| State S12 | a: 0 DAYS Roller bearing, cartridge type PL 3011 8616 Safety it | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/54) | true |
| State S12 | button: Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/54) | true |
| State S12 | a: 0 DAYS Bearing adapter PL 3011 8658 Safety item Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/56) | true |
| State S12 | button: Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/56) | true |
| State S12 | a: 0 DAYS Suspension spring PL 3012 1292 Safety item Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/66) | true |
| State S12 | button: Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/66) | true |
| State S12 | a: 0 DAYS Rubber buffer pad PL 3013 4210 Safety item Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/98) | true |
| State S12 | button: Review | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/proposals/98) | true |
| State S12 | a: Open the exception queue | URL changed (http://localhost:3020/?state=s12 -> http://localhost:3020/exceptions) | true |
| State S13 | a: Home | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/) | true |
| State S13 | a: Exceptions 345 | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/exceptions) | true |
| State S13 | a: Weekly run Mon | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/run) | true |
| State S13 | a: Items 2,840 | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/items) | true |
| State S13 | a: Depots 12 | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/depots) | true |
| State S13 | a: Proposals 344 | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/proposals) | true |
| State S13 | a: Forecast accuracy | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/accuracy) | true |
| State S13 | a: Stock policy | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/policy) | true |
| State S13 | a: Inventory health | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/inventory) | true |
| State S13 | a: ABC-VED analysis | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/abc-ved) | true |
| State S13 | a: Consumption trends | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/consumption) | true |
| State S13 | a: Vendor performance | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/vendors) | true |
| State S13 | a: Orders and dues | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/orders) | true |
| State S13 | a: Decisions and impact | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/analytics/impact) | true |
| State S13 | a: Data sources | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/sources) | true |
| State S13 | a: Audit log | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/audit) | true |
| State S13 | select: Viewing as | visible state changed | true |
| State S13 | button: Notifications (Not available in this phase) | intentionally disabled (D3 rule #2) | true |
| State S13 | a: Ask Bodham | URL changed (http://localhost:3020/?state=s13 -> http://localhost:3020/items) | true |
| State S13 | button: Run now | already exercised for real from an earlier route (AppShell chrome, not route-specific) | true |
