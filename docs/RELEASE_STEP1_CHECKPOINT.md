# STEP 1 release checkpoint — INCOMPLETE

Recorded 2026-12-02 JST. Documentation-only checkpoint branch; NOT an integration candidate and NOT for merge. The authoritative development branch and PR #29 are unchanged by this record.

- main baseline: `61ac0f640d9e99a6d6f93aa49f95048070b76fc5`.
- Development audit target: `ee85e2a835804fff4d8f3ae017eb4fba889ce32a` (PR #29 draft / DO NOT MERGE; 351 ahead, 0 behind main at initial read).
- PR #26: `3c5f5ce974b24650cb84a46be906c3030dcc487b` open, unmerged, not mergeable; #27: `aa61af30d0a50697e24be85f035ae2ac47f65126` draft, unmerged, not mergeable.
- PR #28: merged, head `c0ab448b065bead1dd6d14d15ed7055e07584eb3`, merge `255b75c433efd6be752f90df3b8807fab47f7262`.
- PR #30: `5dde767f3903a818043b664fd033f34ab3dda5c3` draft, validation only; all 11 retrieved workflows passed but not applicable to the current candidate.
- Repo API reports pull/push/admin permissions. Main protection/reviews and deployed SHA not yet verified.
- Public site https://void-1732.github.io/CONGLOMERATE-game/ could not be retrieved from the current web/runtime; direct git and HTTP fail DNS in execution environment. Not evidence of a site outage.

## Source reconciliation
- Original confirmed specification register retrieved: 174 rows, 174 unique IDs; design v1.0 final proposal retrieved under alternate Markdown name: 174 rows, 174 unique IDs. v0.1 design retrieved. The legacy design function references below describe the baseline, not verified current function mappings.
- City-candidate JSON retrieved and parsed: 40 markets, 155 city candidates, unique market IDs 40. Candidate values are not approved historical data. Figma file key/URL not established. Performance thresholds for month close, map, save/reload, memory and save bytes were AUDIT_PENDING in design v1.0; no later approved numeric limits established.
- Spec 168: new world game does not require old-save automatic migration. Preserve old assets and separately verify the existing game save/factory corrections required by PR #27 and the current release instruction. Real-save file located in user library; not uploaded or executed. The approved real-save comparison conditions and version must be reconciled.
- Acceptance JSON contains 174 IDs, 6 ACCEPTED at previous SHAs, 117 CANDIDATE_EVIDENCE, 51 OPEN_SCOPE; zero ACCEPTED at the audit SHA. None reclassified.

## Retrieved Actions results
- Main BOM Factory Production Hotfix: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152698
- STEP 9 Vehicle Research HR Integration: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152388
- v0.32 Supply Foundation Verification: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152564
- v0.31 Demand Allocation Regression: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152560
- Review four operational fixes (not merged): completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152389
- v0.34 Inventory Forecast Regression: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152634
- STEP 9 1200-month Long Run: in_progress / not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321
- World Economy Expansion / Development CI: completed / failure — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152581
- Specialist factory real-world scenario regression: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152338
- STEP 9 Real IndexedDB Long Save: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152337
- v0.34-dev.3 reload and factory production regressions: completed / success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152372

- Failure job 143425362213: https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152581/job/143425362213
- Reproduce: `python -B tests/audit_world_freight_coverage.py` (calls `tests/test_world_phase4_markets.py`, test_australia, line 138). Assertion migration=False; remaining nine flags true. Migration combines AU/NO market availability, history event coverage/uniqueness, exact companies registry, RNG and check(restored). Root cause is not yet isolated. Do not weaken the assertion.
- Latest long-run jobs observed: 143425361544 (world + international cargo), 143425361670 (2020 specialists), 143425361849 (1900 specialists), 143425361961 (2020 baseline), 143425362036 (1900 baseline). Recheck actual statuses on resume.

## Resume at STEP 1 (not STEP 2)
- Re-fetch remote refs and PR #26–30; re-fetch all required workflow runs and logs; verify deployed main SHA and HTML via Pages and real browser. Resolve access to the Figma design if applicable; validate the city candidate dataset against current code and evidence. Obtain approved quantitative performance thresholds. Complete all current-code mappings below and check explicit save/version scope before accepting STEP 1.
- In a network-enabled checkout: `git fetch origin main codex/world-economy-full`; `git rev-parse origin/main origin/codex/world-economy-full`; `gh run view 46871152581 --log-failed`; `gh run view 46871152321`; `python -B tests/audit_world_freight_coverage.py` after establishing the target checkout. No main or draft PR modifications are authorized before the release gates.

## 174-ID evidence crosswalk (preliminary, not acceptance)
Old design references and candidate test paths are pointers only. Source specifications and private saves are not copied. All current-SHA implementation/operation/result validation remains open.

| ID | Original ID present | Design v1.0 row present | Existing ledger status | Candidate test pointers | Current-SHA final acceptance |
|---|---|---|---|---|---|
| 001 | yes | yes | ACCEPTED | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 002 | yes | yes | ACCEPTED | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 003 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 004 | yes | yes | OPEN_SCOPE | `tests/test_world_phase2l_services.py`, `tests/test_world_phase2_property_services.py` | NOT REVIEWED |
| 005 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 006 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 007 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 008 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 009 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 010 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 011 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_services.py` | NOT REVIEWED |
| 012 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 013 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 014 | yes | yes | OPEN_SCOPE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 015 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 016 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_power_contracts.py` | NOT REVIEWED |
| 017 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 018 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py`, `tests/test_world_phase2_property_services.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 019 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py`, `tests/test_world_phase6_labor.py` | NOT REVIEWED |
| 020 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 021 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_bank.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 022 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_step9_1200_months.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 023 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 024 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 025 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 026 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 027 | yes | yes | OPEN_SCOPE | `tests/test_world_catalog_integrity.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 028 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 029 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 030 | yes | yes | ACCEPTED | `tests/test_world_foundation.py` | NOT REVIEWED |
| 031 | yes | yes | OPEN_SCOPE | `tests/test_v031_demand_allocation.py`, `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 032 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py`, `tests/test_world_phase6_power_contracts.py` | NOT REVIEWED |
| 033 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 034 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 035 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_services.py`, `tests/test_world_phase5_map.py` | NOT REVIEWED |
| 036 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 037 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 038 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 039 | yes | yes | OPEN_SCOPE |  | NOT REVIEWED |
| 040 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py`, `tests/test_step13_120_months.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 041 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 042 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_services.py` | NOT REVIEWED |
| 043 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 044 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_bank.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 045 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 046 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 047 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2d.py`, `tests/test_world_phase2l_products.py`, `tests/test_world_phase6_power_contracts.py` | NOT REVIEWED |
| 048 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 049 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 050 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_step9_1200_months.py`, `tests/test_step13_120_months.py` | NOT REVIEWED |
| 051 | yes | yes | OPEN_SCOPE | `tests/test_step10_37_pages.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 052 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 053 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 054 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_bank.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 055 | yes | yes | OPEN_SCOPE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 056 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 057 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 058 | yes | yes | OPEN_SCOPE | `tests/test_world_catalog_integrity.py` | NOT REVIEWED |
| 059 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 060 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 061 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 062 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 063 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 064 | yes | yes | OPEN_SCOPE |  | NOT REVIEWED |
| 065 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 066 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_labor.py` | NOT REVIEWED |
| 067 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 068 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 069 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 070 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 071 | yes | yes | OPEN_SCOPE |  | NOT REVIEWED |
| 072 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 073 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_services.py`, `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 074 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 075 | yes | yes | OPEN_SCOPE | `tests/test_world_phase9_replay.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 076 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 077 | yes | yes | OPEN_SCOPE |  | NOT REVIEWED |
| 078 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_power_contracts.py` | NOT REVIEWED |
| 079 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_catalog_integrity.py` | NOT REVIEWED |
| 080 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 081 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 082 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 083 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 084 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 085 | yes | yes | OPEN_SCOPE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 086 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_bank.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 087 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 088 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 089 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 090 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 091 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_bank.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 092 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_services.py` | NOT REVIEWED |
| 093 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 094 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py`, `tests/test_world_phase6_power_contracts.py` | NOT REVIEWED |
| 095 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 096 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 097 | yes | yes | OPEN_SCOPE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 098 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 099 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 100 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 101 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 102 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 103 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 104 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 105 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_step9_1200_months.py`, `tests/test_step13_120_months.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 106 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 107 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 108 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 109 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 110 | yes | yes | OPEN_SCOPE | `tests/test_step9_1200_months.py` | NOT REVIEWED |
| 111 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 112 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py`, `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 113 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 114 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 115 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 116 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 117 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 118 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 119 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 120 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 121 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 122 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 123 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 124 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 125 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 126 | yes | yes | ACCEPTED | `tests/test_world_phase7_control.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 127 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 128 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 129 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 130 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 131 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 132 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 133 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 134 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 135 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 136 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py`, `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 137 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 138 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 139 | yes | yes | OPEN_SCOPE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 140 | yes | yes | OPEN_SCOPE | `tests/test_world_phase7_control.py` | NOT REVIEWED |
| 141 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 142 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 143 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 144 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 145 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 146 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py`, `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 147 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py` | NOT REVIEWED |
| 148 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_catalog_integrity.py` | NOT REVIEWED |
| 149 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 150 | yes | yes | OPEN_SCOPE | `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 151 | yes | yes | OPEN_SCOPE | `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 152 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_market_b2b.py` | NOT REVIEWED |
| 153 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 154 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py`, `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 155 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_catalog_integrity.py` | NOT REVIEWED |
| 156 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase3_demand.py` | NOT REVIEWED |
| 157 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_catalog_integrity.py` | NOT REVIEWED |
| 158 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 159 | yes | yes | OPEN_SCOPE | `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 160 | yes | yes | OPEN_SCOPE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 161 | yes | yes | OPEN_SCOPE | `tests/test_world_phase3_demand.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 162 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_construction.py` | NOT REVIEWED |
| 163 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase6_exploration.py` | NOT REVIEWED |
| 164 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase8_competitive_bids.py` | NOT REVIEWED |
| 165 | yes | yes | ACCEPTED | `tests/test_world_phase6_labor.py` | NOT REVIEWED |
| 166 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_foundation.py` | NOT REVIEWED |
| 167 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase5_map.py` | NOT REVIEWED |
| 168 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 169 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 170 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_step9_1200_months.py`, `tests/test_step13_120_months.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 171 | yes | yes | ACCEPTED | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |
| 172 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_phase2l_products.py`, `tests/test_world_phase2_property_services.py`, `tests/test_world_phase9_replay.py`, `tests/test_world_foundation.py` | NOT REVIEWED |
| 173 | yes | yes | CANDIDATE_EVIDENCE | `tests/audit_world_freight_coverage.py` | NOT REVIEWED |
| 174 | yes | yes | CANDIDATE_EVIDENCE | `tests/test_world_foundation.py`, `tests/test_world_phase9_replay.py` | NOT REVIEWED |


## STEP 1 continuation — source inventory and current evidence (2026-12-02 JST)

- Re-read prior checkpoint, PRs #26–30 and remote main/dev comparison. Main `61ac0f640d9e99a6d6f93aa49f95048070b76fc5`; PR #29 remains draft at `ee85e2a835804fff4d8f3ae017eb4fba889ce32a`. No game source change or merge.
- Retrieved full current `index.html` (23,817 lines, blob `1a5afca6d20224baba36c74952d433fe862f1e62`), 174-row v1.0 design and confirmed spec IDs. Found exact historical design symbol for 172 rows; manually mapped cross-cutting rows 168/170. All 174 rows now have *candidate* code and test pointers, not semantic acceptance. All 22 distinct ledger test files retrieved at this SHA, recorded with blob hashes in `docs/RELEASE_STEP1_SOURCE_CROSSWALK.md` (commit `3772cfbbd77d351cb4a122fb71ff32934a29a117`). No ledger status promoted. All 174 individual operation/result/coverage reviews still require completion.
- Current main index.html blob `7482a4c7746abd772b21949b61c35621d975c91a`; source title v0.34-dev.3. Deployment SHA and published HTML not established. Public URL, Pages API and deployments page access failed; direct curl DNS failure. This is an environment access limitation, not evidence of site outage.
- Existing tests record runtime, sampled JS heap, save bytes; long-run CI timeout 180 min and IndexedDB minimum fixture size 10 MB are NOT approved product performance limits. v1.0 explicitly leaves target scale/performance thresholds AUDIT_PENDING. Prior context search did not establish approved limits or Figma design URL. No threshold invented.
- Actual latest IndexedDB job 143425361964 logged PASS: 300 months, 62,662,983 save bytes, real IndexedDB, reload, previous-generation recovery, no state/CF issues. Applies to that tested scenario only.
- Latest commit adds 28 opening firms to world newGame, including the legacy-currency fixture. `test_australia` constructs a synthetic old registry by downgrading only market registry and world entries after newWorldGame; migration compares exact companies registry after upgrade. Hypothesis: new regional company identities and old registry fixture now differ on migration. Not reproduced/isolated at this session; do not weaken assertion; compare actual old-state fixtures and separately log each Boolean.
- Legacy save recovery source still has `parsePayload` L7289–7323 -> `ensureFirmGameplay(f)` L1507 -> `ensureNetwork(f)` L1513/L2264 -> `company(id,s=S)` L931 direct `s.firms`. This matches previously reported failure mechanism; current exact real-save reproduction not performed. Prior real-save report used headless JS with substituted rendering and IndexedDB, NOT real Chromium. Keep existing-game save restoration separate from SPEC-168 new-world fresh-start scope. Private save remains in library only.
- Live log request for in-progress long-run world job 143425361544 returned 404 BlobNotFound; job status re-read below. Do not interpret as failed or passed. The current execution environment cannot run the full repo checkout from direct network and cannot retrieve live logs of that job. No test was disabled or changed.

### Actions refresh
- Main BOM Factory Production Hotfix: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152698
- STEP 9 Vehicle Research HR Integration: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152388
- v0.32 Supply Foundation Verification: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152564
- v0.31 Demand Allocation Regression: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152560
- Review four operational fixes (not merged): completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152389
- v0.34 Inventory Forecast Regression: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152634
- STEP 9 1200-month Long Run: in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321
- World Economy Expansion / Development CI: completed/failure — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152581
- Specialist factory real-world scenario regression: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152338
- STEP 9 Real IndexedDB Long Save: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152337
- v0.34-dev.3 reload and factory production regressions: completed/success — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152372

### Long-run matrix
- 1200 closes (1900 / world and international cargo): in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361544
- 1200 closes (2020 / specialists): in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361670
- 1200 closes (1900 / specialists): in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361849
- 1200 closes (2020 / baseline): in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361961
- 1200 closes (1900 / baseline): in_progress/not concluded — https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425362036

### Resume conditions
STEP 1 INCOMPLETE. Recheck remote refs and Actions, verify Pages deployment and public HTML in network-enabled environment, resolve approved numerical performance limits (monthly close, initial map render, save/load, peak memory, save size under specified scenarios and hardware), identify Figma source if applicable, confirm existing-save regression/version scope, complete 174 requirement-level expected action/result/criteria and current implementation mapping. Use `python -B tests/audit_world_freight_coverage.py` in actual checkout to isolate migration failure; do not claim acceptance before exact test proof. Do not advance STEP 2 or change main/PR #29 status while STEP 1 gates remain incomplete.


## STEP 1 continuation — requirement criteria and checkout verification (2026-12-02 JST)

- Re-read checkpoint 62cce0c4e99aa0588b86cf1979191556d8c90c19 and remote state. Main remains 61ac0f640d9e99a6d6f93aa49f95048070b76fc5; PR #29 draft head ee85e2a835804fff4d8f3ae017eb4fba889ce32a. No implementation or release changes.
- Corrected the distinction between workflow head association and actual checkout: completed job logs show checkout of PR merge commit 183b1c5ec61ef884d7f1744c7aacde7b13aca6a6. GitHub compare from ee85e2a to 183b1c5: ahead 1, behind 0, changed files 0. This supports equal file content, but not exact-head SHA execution; final acceptance must record actual checked-out SHA. Running long-job checkout logs unavailable.
- Created docs/RELEASE_STEP1_REQUIREMENT_CRITERIA.md (commit 0481b87f25d67d6baafa4509e19a29235dc3a24f): all 174 IDs have a design scope/criterion, source pointers and candidate test paths with observed script-level evidence. Ten of 22 distinct referenced scripts completed successfully, one failed, one is running, ten unconfirmed. Row grouping prioritizes failed evidence, then passed, then running: 69 with passing candidate scripts, 19 linked to failed freight audit, 5 running/other unconfirmed, 81 no confirmed run. These are not per-spec pass counts. No acceptance status promoted.
- Re-reviewed six previously accepted requirements against current test assertions: SPEC-001 foundation lines 18–19,72–78 asserts 40 unique market IDs and registry count; SPEC-002 lines 43–48 asserts 155 unique cities, 3–5 per market and territory inclusion; SPEC-030 lines 218–241 asserts world difficulty selector absent, easy/hard normalized, altered difficulty rejected and separate legacy mode preserved; SPEC-171 lines 20–42 asserts regional counts and four named composites. Foundation log PASS at actual merge checkout; candidate evidence refreshed, not formal acceptance. SPEC-126 control lines 106–138 verifies paid share threshold boundaries 29.99/30/69.99/70/99.99/100 and ownership/control/consolidation, but current script run not confirmed. SPEC-165 labor lines 31–94 verifies constrained first-come real UI hiring, partial fulfillment, rejection, release, AI and save checks; current run not confirmed. Earlier six accepted statuses remain scoped to older SHA.
- Dedicated expanded-world 120-month and 37-page scripts not observed completing in retrieved current jobs. Existing AI/factory 120-month regressions passed; do not substitute them for the dedicated tests.
- Public site, Pages API, deployments page retrieval retried and failed; local curl and git DNS failure confirmed. Main branch protection API returned 403 Resource not accessible by integration, Pages endpoint unsupported by connector. No inference of outage or absence of protections. No main Actions runs returned by commit query. Do not infer deployment status from this.
- Searched historical approvals and design documents again. Numerical performance criteria remain AUDIT_PENDING; no later approved threshold or Figma URL found. For approval, propose same Chromium/runner specification, fixed scenarios and seed; report wall time, per-month median/P95, map initial render, save/restore median/P95, sampled JS heap and peak browser process memory, save bytes at 120/300/1200 months. Measure main/old candidate separately when feasible and new expanded-world scenarios separately; do not compare unlike loads as equivalent. Numerical limits require approval; 180-minute workflow timeout and >=10 MB save fixture are not product limits. Existing observed 300-month 62,662,983-byte save is a measurement only.
- All five in-progress long-run job log retrieval attempts returned 404 BlobNotFound; cannot see current completed month or confirm actual checkout; no restart/cancellation. Recheck on resume.

### Latest workflow status
- Main BOM Factory Production Hotfix: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152698
- STEP 9 Vehicle Research HR Integration: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152388
- v0.32 Supply Foundation Verification: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152564
- v0.31 Demand Allocation Regression: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152560
- Review four operational fixes (not merged): completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152389
- v0.34 Inventory Forecast Regression: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152634
- STEP 9 1200-month Long Run: in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321
- World Economy Expansion / Development CI: completed/failure https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152581
- Specialist factory real-world scenario regression: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152338
- STEP 9 Real IndexedDB Long Save: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152337
- v0.34-dev.3 reload and factory production regressions: completed/success https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152372

### Latest long-run job status
- 1200 closes (1900 / world and international cargo): in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361544
- 1200 closes (2020 / specialists): in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361670
- 1200 closes (1900 / specialists): in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361849
- 1200 closes (2020 / baseline): in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425361961
- 1200 closes (1900 / baseline): in_progress/not concluded https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321/job/143425362036

STEP 1 INCOMPLETE. Current criteria matrix is a planning/evidence reconciliation, not full semantic review. Resume at requirement-level audit and approved performance/compatibility gates, verify public deployment from network-enabled environment; recheck all current refs/jobs first. No STEP 2 or main merge until gate completion. Existing repro command: python -B tests/audit_world_freight_coverage.py. Do not weaken the failure condition or promote prior SHA results.


## STEP 1 continued audit — substantial new evidence (2026-12-02 JST)

**INCOMPLETE — no STEP 2 advance, no game code change, no merge.** Rechecked main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5 and PR #29 draft/open/unmerged head ee85e2a835804fff4d8f3ae017eb4fba889ce32a. Exact tree 4a467d50ea6aeb8095fbb50356e26bc324e28347 equals prior PR merge checkout tree. User wants sustained unattended work; independent read-only audit workflows on checkpoint branch allow actual runner execution without repeated chat clicks.

### Evidence deliverables
- Scope review of all 174 individual requirements: docs/RELEASE_STEP1_SCOPE_REVIEW.md, d2942007d807c32fa2fab65344941f3e6ba0b843. Specific gaps retained; not full acceptance.
- Updated criteria/test-link matrix: docs/RELEASE_STEP1_REQUIREMENT_CRITERIA.md, 2da08225121e58521b32dd0c9261d582f8dc0b8e. 151 rows with a passing linked script and no failed linked script, 19 with failed linked script, 4 without linked execution evidence. These are link classifications, not specification pass counts. All 22 distinct linked scripts now have observed outcomes (21 pass, one fails); earlier [W]/[D] used same-tree merge checkout, [A]/[L] exact candidate. Separate resource/grid failure affects electricity scope even where linked power-contract tests pass. Prior ledger unchanged: six historical ACCEPTED, 117 CANDIDATE_EVIDENCE, 51 OPEN_SCOPE; zero current-SHA formal acceptance promoted.
- Diagnostics docs/RELEASE_STEP1_DIAGNOSTICS.md and executable reproduction docs/release_step1_diagnostic.cjs. Reproduction in actual downloaded JS with substituted DOM/JSON clone, not browser acceptance. 85 extracted existing test blocks matched expected assertions in that diagnostic environment; no new formal acceptance.
- Existing original development CI 46871152581 remains failed. Independent audit https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46876713290 completed failure: 16 PASS, 3 FAIL of 19 jobs. Exact candidate pinned; no tests relaxed. PASS public HTML comparison, map, construction, exploration, power, control, replay, competitive bids, labor, known deposits, FX, 37 pages, autosave retention, 120-month world/1900/2020. FAIL freight-markets (143444727885), freight-audit (143444728358), resources-grid (143444728373).
- Actual 120-month world job 143444731438 PASS: 107.74 s, max 12-month batch 16.94 s, 60 firms/61 plants, 223689 journals, save 51976444 bytes. 1900 legacy job 143444731590 PASS: 52.05 s, max 12-month batch 8.37 s, save 41331315 bytes.
- All five 1200-month jobs in https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321 completed success with exact candidate checkout. Metrics (elapsed s, maximum 10-month batch s, maximum sampled JS heap bytes, final save bytes):
  - world+international freight 143425361544: 2500.9, 26.09, 1259787808, 106066039; final 40 markets, 65 firms/65 plants, 406004 journals, all three actual cargo orders delivered, CF reconciled, no state/consolidation issues or duplicate journal IDs.
  - 2020 specialists 143425361670: 1509.5, 16.4, 695619760, 106582367.
  - 1900 specialists 143425361849: 1537.9, 18.11, 1003284468, 112242422.
  - 2020 baseline 143425361961: 1395.0, 14.9, 694795340, 106479517.
  - 1900 baseline 143425362036: 1758.9, 20.75, 1154244508, 115604879.
  Total 6000 scenario-months. Sampled JS heap is not peak total device RAM. Do not substitute these functional/engine tests for approved performance thresholds or final fixed release SHA retest.
- Published HTML confirmed exact byte match to main (job 143444727474), SHA256 fadc8b314dd9b1223597de70fb56f581cf469aa59b3983bea12431a90b5c2d13, blob 7482a4c7746abd772b21949b61c35621d975c91a. Pages metadata job 143451664738 PASS: legacy build source main /, status built, latest build commit 61ac0f640d9e99a6d6f93aa49f95048070b76fc5, latest deployment id 7978611716 same SHA, updated_at 2026-11-22T12:21:50Z. Baseline SHA and published content verified. No deployment change.

### Three distinct blocking findings
1. Freight migration: pre-change synthetic coherent legacy fixture (30 firms) restores in parent and candidate with exact company identities; candidate 58-firm artificially downgraded fixture carries 27 null jurisdictions, upgraded to proper jurisdiction IDs. Only jurisdictionId differs for 27; all other compared flags true, check empty. Test fixture mismatch established; actual old-save migration policy still unresolved. Preserve exact equality check, test coherent historical fixture and malformed-state handling separately. No implementation fix yet.
2. Grid notification: actual grid JS test with substitute DOM reproduces shortage=false, 12 other flags true. Instrumentation at 1950 April dispatch: 52 prior events, shortage notice generated at zero-based index 53; runMonth L4712 events.slice(0,40) discards it. Correct important notification retention within bounded report; do not weaken assertion. Actual browser grid job failed.
3. Legacy save: synthetic cold reload with existing foreign agency fails candidate ensureFirmGameplay -> ensureNetwork -> company(null state), PR #27 succeeds. Additionally tested actual private version-1 1907-Feb save on exact public HTML downloaded via source bundle (SHA256 verified) using Chromium set_content, real DOM/JS parsePayload with S===null. Main fails null firms; previous and candidate reject version 1 ("unsupported save format"); PR #27 parses successfully, retains original date and 39 firms, check count zero, reserializes as version 1. Private original unchanged; private save not uploaded, no payload/hash or company identifiers included in public record. Local HTTP blocked by environment; PR #27 storage boot on originless page did not complete, so actual UI import/IndexedDB/reload/full economic regression not verified. SPEC-168 new-world fresh-start scope distinct from existing-game version-1 restoration. Need approved policy, preserve original, then private full browser-origin test at integration/final gates.

### Continued performance measurements
- Probe docs/release_step1_perf_probe.py (2177f0e1ab1dcfd026ac765c6e2c61c94cf3e1df), workflow .github/workflows/release-step1-performance-evidence.yml (8d9270accdd13002fd7ff1b89e0ae851cb22601e). Actual run https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46878701263: source-evidence success, interactive-performance job 143451665254 IN_PROGRESS at last check. Five cases x120 months normal UI and IndexedDB, timing, sampled memory, JSON and storage sizes; public-source artifact id 15600358511 contained only four public HTML sources, privately materialized. No private save on Actions.
- Provisional regression thresholds for user approval, NOT accepted: rounded guardrails from observed baseline maximum plus roughly 25% headroom. Legacy 1200-month elapsed <=45 min, max10-month batch <=30 s, sampled JS heap <=1.5 GB, save <=160 MB; world 1200-month elapsed <=55 min, max10-month batch <=35 s, sampled JS heap <=1.6 GB, save <=140 MB. World 120-month engine <=150 s, max12-month batch <=25 s, save <=70 MB. These are proposed runner-specific ceilings, not user-device performance promises. UI monthly P95, map rendering, true IDB save/load and browser RSS limits remain AUDIT_PENDING until benchmark and approval. No assumption that save-format rejection is approved.
- Next: re-read latest exact SHA and completed performance job/logs (do not duplicate while running); reconcile measured data with prior proposals; collect genuine remaining evidence and approval of performance and old save/version scope; Figma if applicable, full 174 semantic operation/negative-case review. No STEP 2 until all original STEP 1 requirements satisfied. No main/PR29 change, no forced push, no test bypass, no formal acceptance promotion based solely on linked PASS.


## STEP 1 continuation — 2026-12-02 21:25 JST onward

- Remote main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5; development ee85e2a835804fff4d8f3ae017eb4fba889ce32a; PR #29 open/draft/unmerged. Checkpoint before entry 94351ff8e147337204ad338cd3f3234a503bd301.
- Actions 46878701263 rechecked twice: source-evidence success; interactive-performance 143451665254 in_progress, actual 600-month UI/IndexedDB step running. Log retrieval 404 BlobNotFound at 12:25:39 UTC; only source artifact 15600358511 listed. No measured UI results available, no duplicate run.
- Independently parsed both criteria and scope documents: 174 unique IDs each, identical ordered IDs; recomputed 151 passing-linked, 19 failed-linked, 4 no candidate. Failed-linked IDs: 003,008,014,033,038,053,063,074,083,098,099,104,108,109,144,149,154,169,173. Unlinked: 039 city growth, 064 natural technology diffusion, 071 historical brand baseline, 077 city land value. None promoted.
- Reviewed benchmark probe source: real Chromium, five cases x120 UI closes, IndexedDB, month assertions, 12-month accounting checks, five map renders, ten encode/decode samples, five save/reload samples. Limitations: no explicit fixed seed; five samples make nearest-rank P95 the maximum; map is repeated dashboard-to-map rather than cold launch; summed sampled RSS can double-count shared pages; heap sampled every 12 months is not true peak; serialized payload bytes are not physical IndexedDB footprint; state.auto collected but not asserted every month. Preserve results and supplement these gaps; no threshold approval.
- Recorded prior actual long-run maxima versus proposed unapproved ceilings: legacy 1758.9 s / 20.75 s / 1154244508 B / 115604879 B vs 2700 s / 30 s / 1500000000 B / 160000000 B; world 2500.9 s / 26.09 s / 1259787808 B / 106066039 B vs 3300 s / 35 s / 1600000000 B / 140000000 B. World 120-month engine 107.74 s / 16.94 s / 51976444 B vs 150 s / 25 s / 70000000 B. Numerically below proposed ceilings, not formal pass.
- Scope review stale prose for SPEC-165 and 170 superseded by latest matrix labor PASS [A] and checkpoint five long runs complete, 37 pages and expanded-world 120-month PASS; script-level evidence only. Remaining performance, three blocking findings, private origin save/reload and full semantic acceptance remain open.
- STEP 1 INCOMPLETE. No production code change, main/PR change, private save transfer, test relaxation or STEP 2. Resume with actual performance logs/artifact and remaining original gates.

## STEP 1 manual continuation — 2026-12-02 after 21:34 JST
User requested direct execution rather than waiting for automatic continuation. Automation status lookup returned 404 Action not found; actual manual audit executed. Do not infer whether scheduler ran from API error.
- Main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5; PR #29 head ee85e2a835804fff4d8f3ae017eb4fba889ce32a, draft=true, merged=false. No game source changes.
- Actual UI/IndexedDB performance job 143451665254 completed success; five 120-month cases (600 months) with source hashes verified, artifact 15602873500. Detailed results, limitations and proposed runner-specific unapproved thresholds: docs/RELEASE_STEP1_PERFORMANCE_AND_GAP_EVIDENCE.md (commit 7deed50c5ef53110dadd0b25a6966261a1cf985b). World month P95 4811.72ms, save 3802.84ms, reload 4174.51ms, repeat map 58.1ms, serialized 51925828 bytes. Legacy 2020 sampled JS heap +66.97% vs main; controlled same-seed engine-only real Chromium diagnostic completed both 60m (+4.07% post-GC heap), candidate 90m (+2.87% vs main 90m checkpoint); main extension interrupted after 105m, not 120m. These are diagnostics, not evidence that full UI memory issue is resolved.
- Previously unlinked SPEC-039/064/071/077 now have actual offline Chromium diagnostic results. City metrics not found despite 100000 booked investment and national industrial increase; shares unchanged. Independent donor research completed, recipient did not acquire it in 12 months without R&D. Initial 58 firms across 31 jurisdictions all brand 35; 1950 new Japanese firm also 35. Static JP-TOK land factor and factory quote 512800 unchanged by investment. No acceptance promotion, bounded diagnostics only; dedicated formal tests and historical/calibration details remain needed.
- Private save full origin restoration attempt blocked by browser navigation policy; no bypass and no private upload. Previous PR27 parse success and candidate v1 rejection unchanged.
- STEP 1 remains INCOMPLETE: performance measurements now obtained, quantitative limits remain unapproved, four newly examined open specifications and other OPEN_SCOPE/semantic reviews remain; freight synthetic migration, outage report truncation, legacy cold restore/version compatibility remain unresolved. Original ledger 6 historical ACCEPTED / 117 candidate / 51 open, no current SHA acceptance. No STEP 2 advance, no merge, no relaxation. Resume at newest checkpoint and avoid repeating completed 600/6000 month jobs unless new candidate or specific independent retest requires them.

## STEP 1 continuation — 2026-12-02 after 21:45 JST — independent remote evidence reconciliation
- Re-read branch 97f1ea5c5990c04fe23145b708fb01f8ee387753 and main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5. PR #29 API directly confirms ee85e2a835804fff4d8f3ae017eb4fba889ce32a, draft=true, merged=false. No game source changes.
- Correct run/job distinction: run 46878701263 has two completed successful jobs (source-evidence 143451664738; interactive-performance 143451665254). Workflow head 8d9270accdd13002fd7ff1b89e0ae851cb22601e is the checkpoint workflow, not the pinned candidate. Raw performance log has exactly five PERF_RESULT and zero PERF_ERROR, 120 months each. Artifact metadata independently confirms 15602873500, 1395 B, SHA256 89a746e8d4411ee898744e5e9807f6a9ff83fb79244b7c9bac7845899662387a, expiry 2026-12-09T12:33:56Z. Source bundle 15600358511 expires 2026-12-03T12:12:11Z. Artifact bytes were not independently downloaded in this continuation.
- Source-evidence raw log records candidate HTML SHA256 c8aaf431917787d1f11fcf0105293f4bf672cdd72ed321a23f33f68c0c3dac50, main HTML fadc8b314dd9b1223597de70fb56f581cf469aa59b3983bea12431a90b5c2d13, PR27 HTML 23b647e4b3fdb71555c527707ea65a1085878463415a658614d79465c235bcbe. Pages API status built, main root source, last built commit 61ac0f6, latest deployment ID 7978611716 (2026-11-22T12:21:40Z). These are historical job observations, not a newly fetched public HTTP body.
- Independently recovered failure logs from exact candidate checkout in audit run 46876713290: freight-markets 143444727885 and freight-audit 143444728358 both stop at the SAME migration assertion (migration false; remaining nine flags true), not two independent defects; resources-grid 143444728373 reports 12/13 flags true, shortage false. The freight aggregate audit calls five phase4 test main functions before asserting the full jurisdiction/market/route receipt sets; early migration failure means the aggregate coverage assertions were not established by this job. Do not infer 53/53 live delivery from its partial output.
- Next executable regression sequence, without relaxing original assertions: (1) preserve genuine parent 30-firm save identity, add malformed 58-firm downgrade rejection/explicit policy separately; retain original strict test until fixture policy reviewed; (2) independently reproduce electricity shortage and report cap with an actual over-cap population, compare all underlying outage records to rendered/reported count; (3) test cold legacy import from S=null and fresh origin IndexedDB; thread explicit state through legacy helpers, compare checksums and all ledgers before/after. These are proposed test cases for existing blockers, not implemented or passed here. Do not claim that shared freight failure fixes full coverage or that engine-only retained-heap diagnostic resolves UI memory.
- Formal performance limits and old save scope remain unapproved; 0/174 current-SHA formal acceptances. Do not repeat completed long runs without a new candidate or necessary independent retest. STEP 1 incomplete; no STEP 2, main change, merge, or test relaxation.

## STEP 1 actual repair continuation — candidate 0f926733 (2026-12-02 JST)
- Resume predecessor ad9071c5a291ca6d6e0f40bf8b2cedcc78c7a302. Actual game source and tests now changed atomically on codex/world-economy-full, commit 0f926733fe14682e08ca525ddfc435cca0703ec8, parent ee85e2a835804fff4d8f3ae017eb4fba889ce32a. Main remains 61ac0f640d9e99a6d6f93aa49f95048070b76fc5; PR #29 draft=true, merged=false; no STEP 2.
- Actual source blob 412471be6423a13d349c0aebf0b93054d7f40a65. Explicit state parameter passed through ensureFirmGameplay/ensureNetwork for initialization, monthly cloned state, legacy parse, transfer, labor and factory jobs. Cold save parsing no longer consults unrelated global S for dealer recovery. Added defensive no-state guard. No save-format version change.
- Monthly report retains original first 40 events and every subsequent actual power shortage/fuel shortage event, in order, without synthesizing messages or changing generation/dispatch accounting. New focused assertion checks three late shortage classes after the 40-item cap.
- World validation rejects a firm referencing a nonexistent economic market before registry upgrade. Old registry migration test keeps original strict company registry equality, and adds malformed current 58-firm downgrade rejection. Uses real generated synthetic fixture from exact parent 06e844e1a5e3d6b7c0353225253aa5a4d528ec19, 30 firms, no missing markets, blob c446a20e720ce9b77d195577f26e2afae17a6df0, tests/fixtures/step1_registry1_06e844e1.json. This is not actual private user data. Original 58-firm synthetic downgrade had 27 missing markets.
- Actual isolated V8 execution of candidate source with stub DOM and JSON clone: 30-firm migration retained exact company registry and RNG, check/conso empty; malformed input explicitly rejected. Cold legacy US sales subsidiary created through actual existing action, removed dealerId fixture, S=null, parse success, dealer reference repaired, ledger equality, check/conso empty. Event filter 43/60 including all three late notices, first 40 unchanged.
- Executed actual grid test body with stub DOM/render/save and JSON clone: 13/13 true, including actual runMonth, conservation, priority, production, shortage, tamper, persistence, checks; previous 12/13 improved. Executed revised Australia freight test body in same isolated V8 with only the actual map DOM assertion excluded: 10/10 checked true (migration, malformedRejected, initiallyClosed, opened, identities, dispatch, prepaid, held, prematureRejected, settle); no claim for bondedMap. These are real engine diagnostics, not Chromium or full audit acceptance.
- Added actual Chromium same-origin IndexedDB cold restore test to existing freight-market test, creating real sales subsidiary and writing committed raw legacy generation with missing dealerId, clearing emergency copy, reload and compare ledger/IDB/check/conso. Original strict assertions retained, additional real UI tests not completed in this turn. Current private version-1 save still incompatible with candidate v2; no user save uploaded; preserve original and obtain compatibility scope before modifying format.
- New-head development CI push 46885578413, PR run 46885588912; 11 workflow runs observed (10 PR and 1 push, including 1200-month workflow 46885588776). Existing separate STEP 1 independent audit repinned to new candidate, exact checkout check retained, 19 jobs unchanged in scope, 3 previously failing jobs prioritized; audit workflow checkpoint commit 4230e1fd10ddc47d3afe33c412603f57a733b33d; run 46885734152. At checkpoint last observed job status: Evidence / published HTML comparison: completed success; Evidence / known-deposits: queued; Evidence / fx: queued; Evidence / 37-pages: queued; Evidence / power: queued; Evidence / freight-audit: in_progress; Evidence / control: queued; Evidence / resources-grid: completed success; Evidence / replay: queued; Evidence / freight-markets: in_progress; Evidence / construction: in_progress; Evidence / labor: queued; Evidence / competitive-bids: queued; Evidence / exploration: in_progress; Evidence / map: completed success; Evidence / autosave-retention: queued; Evidence / 120-month-world: queued; Evidence / 120-month-1900: queued; Evidence / 120-month-2020: queued. No completion claim.
- Formal 174 requirement acceptance remains 0/174 at current SHA; former evidence only scoped to old candidate until reevaluated. Performance thresholds, private v1 scope and actual origin restore, full freight receipt coverage, new-head regression/long runs, semantic requirement gaps still open. Continue with exact new SHA Actions logs and original gates; no main change, merge, STEP 2, or new phase.

## STEP 1 repair follow-up — latest candidate cf97c22b
- Candidate 0f926733 independent audit exact checkout: actual Chromium resources-grid job 143476277589 completed SUCCESS; raw log explicitly reports 14 mineral checks and 13 physical grid checks, real month, priority, outage, production cost and save. Added report-cap assertion and fuel cases also completed in the job. Map and published HTML comparison success. Freight-markets 143476277595 and freight-audit 143476277539 reached Ireland after earlier Australian strict migration and newly added cold legacy same-origin IndexedDB test, so those earlier assertions passed by control flow (no individual PASS log). Freight audit stopped at Ireland, no complete 53-route coverage. Development CI 46885588912 failed catalog integrity at same missing-market guard.
- New test-only commit 51a57e31bf0698dca8ea8634a0d04f43b59762ff: further old registry 16/20/21/17 fixtures now construct pre-expansion 30-firm baseline using temporarily disabled new opening seed plan, restored immediately in finally. No production code/test assertion weakened; old registry 1 pinned parent fixture remains. Kenya historical weight duty/old-registry scenario uses old opening roster; ordinary current-world cases still use current roster. Actual V8 diagnostics at that commit: catalog evaluate body 38/38, Ireland actual month close 11/11, Kenya tariff/delivery/refunds 13/13. Initial Kenya stub run failed because DOM capital minimum was not populated; rerun with source-derived UI min passed; this is engine diagnostic, not Chromium.
- Old candidate 0f926733 actual control and competitive-bids jobs 143476277587/143476277663 failed when current-registry Korea synthetic legal scenario had no market for F1. This was overbroad guard, not a new tax/competition defect. Actual source fix committed cf97c22be97621c5b4a82b28362ac50c9df59e7a, source blob f59c078149f7f554ddf3cc73d1160f1f1e0818b5, tree 76f18a93df07e07adf3e07ff7a0f6df58aa97820: scope missing-market rejection to old registry migration only; preserve prior current-registry behavior. At exact final source, actual V8 tests for Korean tax 10/10, Korean competition 10/10, malformed old registry rejection true; Luxembourg, Yugoslavia, Albania nine each (27/27) with actual monthly closes. DOM/save stubs; not formal acceptance. No taxes, competition formulas, freight economics or save format changed.
- New final independent audit workflow pin 4279bbc6bdbc1b7959e40c3804e0383495c60a4d, run 46886596842 (20 jobs, existing catalog integrity added to matrix, priority failed tests; no stage added). Latest observed all 20 queued. Final development CI push 46886561735 in progress, PR 46886572322 queued, 1200-month run 46886572160 queued, other existing PR checks queued/in progress; earlier candidates' results must not be assigned to final SHA. Intermediate audit 46886276726 pinned 51a57e31, not final. Avoid launching duplicate jobs while final checks run. 
- PR #29 verified final head cf97c22be97621c5b4a82b28362ac50c9df59e7a, draft=true, merged=false; main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5. 0/174 formal current-SHA acceptance; full actual freight audit, final-head regressions, long runs, performance limit and private v1 save policy remain pending. STEP 1 INCOMPLETE, no STEP 2, no merge, no main modification, no private upload. Next inspect latest exact SHA logs and address remaining actual failures before acceptance.

## STEP 1 continuation — baseline cf97c22b and staged explicit v1 import 775aceaa
- Baseline PR #29 head unchanged cf97c22be97621c5b4a82b28362ac50c9df59e7a, draft=true, merged=false; main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5. PR merge checkout 60a0881fd12d720ce986257c44174272caf9a80e; GitHub compare ahead 1, behind 0, files=[]; same tree. Nine of twelve baseline workflow runs completed SUCCESS: 46886572212 demand, 46886572538 specialist, 46886572503 four operational fixes, 46886572204 supply, 46886572682 BOM, 46886572300 reload/factory, 46886572149 real IndexedDB, 46886572451 integration, 46886572642 inventory. Raw logs of all nine obtained; PR merge checkout observed; raw 300-month result 62553513 B, realIndexedDB/reload/previousGenerationRecovery true, empty check/issues, CF true. Baseline push/PR world CI 46886561735/46886572322 running, five 1200-month jobs 46886572160 running. Push steps through phase7 control completed success; phase8 running; raw push job log inaccessible (404 while in progress). No claim of completed whole workflow.
- Exact baseline independent run 46886596842: published HTML comparison, catalog integrity 143479308147, grid 143479308093, freight markets 143479308183, freight audit 143479308082 completed success, all four relevant raw game test logs retrieved. Freight coverage reports marketCount=40, routeCount=53, engineJurisdictionCount=46. Monthly freight raw JSON independently parsed: 53 distinct route receipts with ok=true; actual runMonth dispatch/arrival/settlement and save checks; old migration, cold v2 IndexedDB and power report regression also pass. Remaining 15 independent jobs queued at last observation. 
- Actual new source change (not merely a proposal): staged commit 775aceaa19a9d2edc34610f57646d6d9467088c1, parent cf97c22b, branch codex/step1-legacy-import-candidate, tree 0ff99a6779a29504c088438e613dbc0941cf000d. New explicit-file-import normalization accepts v1 envelope only for non-world legacy schema 1, validates original payload checksum, does not change payload or checksum, preserves generic v2-only parsePayload and world v1 rejection, no old database opening/deletion or automatic migration. Adds actual published main synthetic 31-firm v1 fixture with missing US sales agency dealer reference and a real file-picker/IDB cold-reload/month-close regression in existing foundation test. Original v1 file remains unchanged; no private user data used or uploaded. Exact public main and PR27 synthetic v1 sources both passed isolated JS cold parse, date/company/ledger/journal/stock equality, agency recovery, check/conso, first month; malformed checksum and old world reject, v2 unchanged.
- Actual exact staged Chromium run 46888259557/job/143485063374 SUCCESS; raw checkout exact 775aceaa and PASS explicit legacy v1 JSON import, unchanged books and original file, v2 IndexedDB cold reload and real monthly close; existing full world foundation PASS. Workflow on existing checkpoint branch b14c58091c94e621a569c552cc14df926dc8478a, dedicated existing STEP 1 verification only, no new phase. Keep staged branch until baseline 1200-month and other exact tests finish; fast-forward PR branch only after rechecking refs and results, then retest affected candidate. This avoids cancellation/restart of existing long CI. Explicit legacy-only import was chosen as conservative policy; SPEC168 world new start/automatic migration unchanged; actual user v1 file still unverified and compatibility scope not final-approved.
- Full current 174-row evidence refresh saved docs/RELEASE_STEP1_CURRENT_EVIDENCE_cf97c22b.md (bc58a0af12908d0847d5050b229d2d6e9d38b49f). 122 all linked scripts passing (includes completed workflow step evidence), 17 mixed pass/pending, 31 without observed pass, 4 no linked test, zero linked confirmed failures in this snapshot. These are not acceptance counts. Four previously reviewed specs 001/002/030/171 direct semantic revalidation at staged exact SHA using full foundation browser PASS; 126/165 successful development steps, await exact raw proof. Canonical ledger unchanged; final current formal gate remains 0/174 until full final-source revalidation. 51 old OPEN_SCOPE, private old save/full policy, performance limits and semantic gaps unresolved. 
- STEP 1 INCOMPLETE. No main change, no merge, PR #29 Draft, no STEP2, no new phase. Resume all current run logs and staged integration decision; do not duplicate ongoing long-run jobs.

## STEP 1 continuation — 2026-12-03 JST — integrated legacy import, city activity candidate
- Predecessor checkpoint f8ce9c99dfcc203934dff1d9067fffcb5dd338d1. Baseline cf97c22be97621c5b4a82b28362ac50c9df59e7a all 12 workflows completed SUCCESS and independent 46886596842 20/20 SUCCESS. Raw development push/PR jobs 143479184447/143479220258 retrieved: exact push SHA cf97c22b; PR merge 60a0881fd12d720ce986257c44174272caf9a80e (previous compare zero changed files). All original tests incl. Phase 7/8, 37 screens, 120-month three scenarios passed. All 20 independent job raw logs retrieved/previously verified; exact game SHA cf97c22b, published HTML comparison pinned main. Prior nine regression run logs also obtained; no failed baseline workflow. SPEC-126 exact control raw 143479308649 and SPEC-165 exact labor raw 143479308197 PASS. Freight all 53 routes/40 markets/46 engine jurisdictions. 
- Exact baseline 1200-month run 46886572160 raw all 5 jobs verified: 143479219525 world1900 1200 months to 2000-01, max10-month batch 28.06s, sampled heap 1235315752 B, elapsed 2668.8s; 143479220326 legacy1900 baseline 1200, 26.60s, 1122171604 B, 2338.7s; 143479220305 legacy1900 specialists 1200, 17.94s, 1160386220 B, 1572.7s; 143479220261 legacy2020 baseline 1200 to 2120-01, 18.57s, 1018584908 B, 1714.6s; 143479220281 legacy2020 specialists 1200, 23.87s, 1104819920 B, 2157.7s. Total 6000/6000. These are functional duration/observed sampled heap, NOT approved performance ceilings. No baseline job restarted.
- User-authorized condition fulfilled: compared exact staged 775aceaa19a9d2edc34610f57646d6d9467088c1 against baseline (one fast-forward commit, 3 files; explicit legacy import and fixture/test only), checked staged branch and PR state, verified staged exact Chromium raw PASS run 46888259557 job 143485063374, fast-forwarded codex/world-economy-full with expected old SHA and force=false. PR #29 now head 775aceaa19a9d2edc34610f57646d6d9467088c1, draft=true merged=false. Main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5 unchanged. No main merge or STEP2. Actual V8 on exact integrated source also tested existing active world state: corrupted v1 checksum and v1-disguised world save both rejected atomically, valid explicit legacy restore maintains original firms/ledgers/journals/stocks/owners, check/conso empty. DOM/save stubs, not browser.
- New integrated-head existing CI started automatically: push 46957293312, PR 46957308281, five 1200-month jobs 46957308495; latest snapshot 9/12 workflows SUCCESS, three running. Push through Phase6 resources-grid PASS, construction in progress. No duplicate long-run invocation. Final integrated SHA acceptance must not inherit full baseline raw execution as exact-SHA evidence.
- Original user confirmed register retrieved directly from library, 174 rows and 174 distinct IDs matched ledger and prior criteria/scope. New SHA-scoped 174-row individual acceptance snapshot docs/RELEASE_STEP1_ACCEPTANCE_775aceaa.json commit 9d886d4c3ad1075789a5efbb2f42d4c691712c0c: 7 ACCEPTED (001/002/018/030/168/171/172) against actual exact SHA 775aceaa foundation Chromium raw PASS and direct original requirement/source/test review; 116 PENDING_FINAL_REVIEW, 51 OPEN_SCOPE. Original canonical development ledger not edited while long CI runs (would change candidate SHA). This is a formal individual review record, not whole STEP1 acceptance. Previous baseline all 170 linked rows have passing linked scripts (4 unlinked); not semantic acceptance. 126/165 prior exact baseline proof reviewed; current HEAD raw proof pending. 
- Actual new SPEC-039 partial repair staged on codex/step1-city-activity-candidate: 2d6e78e3dd29fb54869003454cc0928c90b08599 (source+map/freight test), 2e66593bef791bb88350597955310737c217b9ef (construction and domestic tests), latest aca30e7f69da3f4f03206359644083438364bb9d (corrected domestic test only; source blob 6c7e3731e25bd026d6fb1915b72cc7a8d345b540). Adds read-only city activity from actual registered plant locations, operating/building/inactive counts, bounded fixed production staffing, paid infrastructure completion receipts, delivered domestic/international cargo and last committed-month receipts. Shows existing game observations on city detail; no new saved-state format, no new growth/land price coefficient, no fabricated city GDP/population, no changes to fixed demand shares or accounting. Unmapped site receipts intentionally not assigned to another city. Scope SPEC-039 remains OPEN: city economic growth mechanism, full employment and travel/traffic series, missing location mappings and quantitative validation not complete. SPEC-077 dynamic price and 064/071 remain open; no unapproved coefficients invented.
- Actual isolated V8 diagnostics of city candidate: Ireland full 12/12 incl. real monthly cargo/credit/receipt and restored city record, Nagoya paid factory construction/2 actual month closes/fixed staffing/location isolation/save/no mutation 7/7, domestic actual receipt/refund/mapped clone delivery 20/20 excluding original DOM display check, construction 4 actual months + paid completion/failed project city record 12/12. Initial test incorrectly treated UK-HOL and JP-YOK as mapped cities; diagnostic caught both, UK-HOL test fixed before commit, JP-YOK test fixed after CI launch. First domestic browser job 143741550279 failed exact 2e66593 due to undefined city; corrected candidate uses actual alternate delivery to mapped Nagoya in cloned scenario, retains original refund and excludes unregistered Yokohama, no loosened prior checks. Corrected exact candidate Chromium 46959420518/job/143742870516 SUCCESS raw. Earlier source-identical 2e66593 actual Chromium map job 143741551147 and freight-market 143741551225 SUCCESS raw; latest candidate differs solely tests/test_world_phase2g.py (compare verified). Original full construction job 143741551164 still in_progress; new exact candidate targeted run only domestic to avoid duplicate unchanged tests. No candidate branch integration yet while current 775aceaa long-run CI runs.
- STEP 1 INCOMPLETE. Next inspect current 775aceaa all CI and five long-run original logs, city candidate construction raw, integrate candidate only after gates and compare refs, then revalidate new SHA. Continue requirement-level 167 remaining, private actual v1 save remains unverified (no upload), approved historical coefficients and performance criteria missing; preserve original user requirements. No main modification, PR #29 Draft, no new phase or STEP2.

## STEP 1 continuation — 2026-12-03 JST — city construction regression completed, additional V8 validation
- Predecessor checkpoint 6c7fa0a95b49c3e50b0ee3a7f7091724d56363c1. PR #29 checked at start and end: head 775aceaa19a9d2edc34610f57646d6d9467088c1, base main 61ac0f640d9e99a6d6f93aa49f95048070b76fc5, draft=true, merged=false. No ref changes to development/main or city candidate.
- Integrated HEAD nine completed regression workflow raw logs retrieved this turn: jobs 143735138856,143735137456,143735137887,143735137666,143735142889,143735137604,143735137667,143735137190,143735137056. All checkout merge 17f8aa59ae3bf603d3e0fee800e4af89aba9c521, compare against 775aceaa returns zero changed files, no explicit error markers. Last IndexedDB test 300 months, 62553513 bytes, realIndexedDB/reload/previous generation recovery true, checks/issues empty, CF true.
- Current integrated push 46957293312/job143735083228 and PR 46957308281/job143735138753 both through Phase7 steps success, still in_progress at latest query. Long run 46957308495 five jobs 143735138224,143735138834,143735138898,143735139027,143735139113 all in_progress. Attempted to retrieve original logs for all seven pending jobs; GitHub returned 404 BlobNotFound for each. No completed-month totals inferred. No duplicate/restart. Overall 9/12 workflow success, 3 in_progress, zero observed failed workflows. Prior baseline 6000 months not transferred to this SHA.
- City candidate aca30e7f69da3f4f03206359644083438364bb9d is ahead 3/behind 0 of integrated HEAD. Original remaining construction job 143741551164 raw log now retrieved, final PASS Phase 6 construction: 11 checks, UI, real monthly work, completion, failed contract, fixed upkeep, accounting and restore; extensive funded construction and PG checks also PASS. Raw exact domestic job 143742870516/run46959420518 success; map 143741551147 and freight 143741551225 raw PASS. Construction/map/freight tested at 2e66593bef791bb88350597955310737c217b9ef; comparison to aca30e7f shows only tests/test_world_phase2g.py changed. Source blob 6c7e3731e25bd026d6fb1915b72cc7a8d345b540. Candidate targeted regression original evidence all available; integration still blocked by integrated HEAD unfinished CI.
- Actual additional isolated V8 execution of candidate worldCityEconomicActivity function from fetched exact source with fixture dependencies: 12/12 PASS (bounded cross-city fixed staffing, active/building/paused, valid matching paid complete receipt, domestic vs international, last committed month, unmapped freight exclusion, closed market, no mutation, JSON clone agreement). Separate actual entire game script executed from exact candidate source, JSON catalogs loaded, boot/render/toast/autosave/DOM stubbed and structuredClone implemented via JSON for this serializable state. Initial attempts failed due to missing host console/structuredClone, corrected harness only. New 1900 JP world, real runMonth 3 consecutive closes 22799->22802, 155 city observations before/after, 106 connected at both samples, all values nonnegative safe integers, read-only, JSON savePayload/parsePayload restored all city outputs exactly, check(restored) empty. At start consolidated CF combined predicate false (not counted pass; pre-close), after 3 closes consolidated errors empty and CF reconciled true. No engine source edits, no Chromium/IndexedDB claim or long-run extrapolation from V8. SPEC039 remains partial/open; do not invent GDP or growth coefficients.
- Original confirmed register located again in user's Library; existing exact 775aceaa acceptance snapshot checked (7 accepted,116 pending review,51 open). No new formal acceptance promoted based solely on regression or V8 diagnostics. Remaining 167 unchanged. Next retrieve pending exact CI original logs and five long-run results; only if all conditions pass fast-forward city candidate with lease and compare, then retest new head, continue actual remaining requirements. Private original v1 user save and approved historical coefficients/performance limits still unresolved.
- STEP 1 INCOMPLETE; no main change, no merge, Draft preserved, no STEP2 or new phase. This commit updates checkpoint documentation only, not the development or candidate source.

## STEP 1 additional executable city audit — 2026-12-03 JST
- Concurrent checkpoint advance was detected and preserved; no overwrite of another continuation. Additional executable diagnostic saved only to existing checkpoint branch as docs/step1_city_activity_diagnostic.cjs in commit 67b5eefa1fc2494246f1b272e5b7156a39990bd0 (blob 0773b91102c6d8209789752d367ccb6a70f1638e). It was actually run in isolated V8 using exact integrated 775aceaa index.html blob beab3a190b7b46aa00c2c7b4d3e952f57006cb42 and candidate aca30e7f index.html blob 6c7e3731e25bd026d6fb1915b72cc7a8d345b540; boot/DOM/render/toast/autosave stubbed, JSON clone for serializable state, no browser/IndexedDB claim. No changes to live economic source, candidate, development or main.
- Candidate 1900 JP actual engine: 12/12 real runMonth closes (monthCommitted 22800–22811), each check and consolidated errors empty, CF reconciled. All 155 cities at opening and each close unique, nonnegative safe integer indicators, location connectivity match, no state mutation, mapped active-corporate facility totals 42, staffing bounded by 1782 through close 6 and 1912 through close 12. Fixed staffing in this default scenario is zero; positive assignment separately covered by previous targeted map browser test. At months 3/6/9/12 exact city outputs after actual savePayload/parsePayload match, accounting empty (4/4). Independent differential test from byte-identical initial state runs old and candidate engines 3 months each; candidate calls all 155 city observations before each monthly close, 3/3 full serialized game states byte-identical. The saved combined diagnostic itself executed PASS. This is real functional additional verification, not performance, growth model, or 6000-month acceptance.
- Raw construction PASS (job 143741551164) and exact domestic PASS (run 46959420518/job 143742870516) rechecked. Current HEAD nine completed CI raw logs retrieved; both development CI jobs and five long runs still in progress at last query; pending logs 404 BlobNotFound. No duplicate long CI restart. 7/174 individual acceptance at 775aceaa remains unchanged (116 pending review,51 open); no acceptance promoted based solely on isolated test. Gate blocks candidate fast-forward and subsequent requirement implementation on development until all existing conditions pass. PR #29 Draft/open/unmerged, base main unchanged, no STEP2 or new phase.
