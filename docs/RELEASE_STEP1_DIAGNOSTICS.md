# STEP 1 — reproduced migration and cold-reload diagnostics
Audit HEAD ee85e2a835804fff4d8f3ae017eb4fba889ce32a; parent 06e844e1a5e3d6b7c0353225253aa5a4d528ec19; PR #27 aa61af30d0a50697e24be85f035ae2ac47f65126.

Actual repository JS was executed inside an isolated V8 runtime. Only boot/DOM rendering, browser storage and structuredClone were substituted; no real Chromium, IndexedDB, or private user save was used. The companion Node script reproduces the exact diagnostic logic; it has not itself been run via Node in a checkout. Do not count the diagnostic as formal acceptance or a fix.

## A. World freight CI failure
CI test_world_phase4_markets.py: test_australia constructs a legacy-registry fixture from newWorldGame(config,true), overwrites worldExpansion with registry 1, removes newly introduced engine markets, applies 1906 history, and compares company registries before/after restore.
- Parent source creates 30 firms. Parent fixture restored in parent and in current HEAD: AU/NO, both events, event count, uniqueness, companies, RNG, check all pass.
- Current source creates 58 firms. Downgraded synthetic registry fixture has 27 companies with null jurisdiction IDs because new opening firms remain even after their engine markets are removed. Restoration fills 27 valid jurisdiction IDs, changing only that field. All other subconditions pass; check(restored) empty.
- Root cause of observed failure: fixture inconsistency introduced by new opening firms. This does not establish all migration behavior is correct. Use actual pre-change synthetic fixture and check preservation of full coherent company identity; separately test malformed/downgraded newer-state behavior and strict validation. Do not relax the original equality assertion or exclude real old saves.
- No source/test modifications at this gate.

## B. Legacy cold reload with regional sales subsidiary
Actual establishment action creates US subsidiary; both HEAD and PR #27 pass accounting/consolidation before save. Remove old fixture dealerId, save, restore with active S: both pass and recover dealer link. Reset S to null, call parsePayload:
- HEAD FAIL: TypeError Cannot read properties of null (reading 'firms'), company -> ensureNetwork -> ensureFirmGameplay -> parsePayload.
- PR #27 PASS: dealer link restored, check and consolidated errors empty.
- Existing regression tests restore while S is already loaded and may not exercise this independent cold-start condition. Add actual fresh Chromium context with foreign sales subsidiary, correct state parameter threading and verify JSON/IndexedDB restore at integration stage. Preserve real 1907-02 user save and test separately with local copy; never upload.
- No PR merge or game source changes. STEP 1 remains incomplete.
