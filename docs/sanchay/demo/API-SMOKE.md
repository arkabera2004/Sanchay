# D2: API smoke test

Against `http://127.0.0.1:8020`.

| endpoint | method | valid | 404 | 422 | rights | p95_ms | ok |
|---|---|---|---|---|---|---|---|
| /health | GET | ok |  |  |  | 0.6 | True |
| /sanchay/home | GET | ok |  |  |  | 167.0 | True |
| /sanchay/snapshot | GET | ok |  |  |  | 1.3 | True |
| /sanchay/exceptions | GET | ok |  | ok | ok | 12.6 | True |
| /sanchay/items | GET | ok |  | ok | ok | 20.8 | True |
| /sanchay/proposals | GET | ok |  |  | ok | 2.0 | True |
| /sanchay/depots | GET | ok |  |  |  | 11.5 | True |
| /sanchay/accuracy | GET | ok |  | ok |  | 161.7 | True |
| /sanchay/policy | GET | ok |  |  |  | 1.1 | True |
| /sanchay/sources | GET | ok |  |  |  | 1.1 | True |
| /runs | GET | ok |  |  |  | 1.0 | True |
| /audit | GET | ok |  |  |  | 1.2 | True |
| /audit/verify | GET | ok |  |  |  | 1.2 | True |
| /sanchay/analytics/inventory | GET | ok |  | ok | ok | 84.1 | True |
| /sanchay/analytics/abc-ved | GET | ok |  | ok | ok | 5.3 | True |
| /sanchay/analytics/consumption | GET | ok |  | ok | ok | 139.9 | True |
| /sanchay/analytics/vendors | GET | ok |  | ok | ok | 67.9 | True |
| /sanchay/analytics/orders | GET | ok |  | ok | ok | 7.9 | True |
| /sanchay/analytics/impact | GET | ok |  | ok | ok | 159.0 | True |
| /sanchay/items/{pl}/{depot} | GET | ok | ok |  |  | 2.1 | True |
| /sanchay/proposals/{proposal_id} | GET | ok | ok |  |  | 1.4 | True |
| /runs/{run_id} | GET | ok | ok |  |  |  | True |
| /sanchay/analytics/{page}/export | GET | ok | ok |  |  |  | True |
| /sanchay/sources/{name}/test | POST |  |  |  | ok |  | True |
| /sanchay/items/3010 0132/WD-A/reviewed | POST | ok |  | ok | ok |  | True |
| /sanchay/proposals/345/comments | POST | ok |  | ok | ok |  | True |
| /sanchay/ask | POST | ok |  | ok | ok |  | True |
| /sanchay/sources/imms/test | POST | ok |  |  | ok |  | True |
| /sanchay/sources/{name}/test | POST |  | ok |  |  |  | True |
| /sanchay/policy/draft | PUT | ok |  | ok |  |  | True |
| /sanchay/policy/draft/preview | POST | ok |  |  |  |  | True |
| /sanchay/policy/draft/send | POST | ok |  |  |  |  | True |
| /sanchay/proposals/{proposal_id}/decide | POST | ok |  | ok |  |  | True |
| /sanchay/proposals/{proposal_id}/undo | POST | ok |  |  | ok |  | True |
| /sanchay/sources/extract | POST | ok |  | ok |  |  | True |
| /sanchay/analytics/refresh | POST | ok |  |  | ok |  | True |
