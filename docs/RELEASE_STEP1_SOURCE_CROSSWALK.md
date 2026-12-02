# STEP 1 — static source crosswalk (NOT acceptance)

Target: ee85e2a835804fff4d8f3ae017eb4fba889ce32a; index.html blob 1a5afca6d20224baba36c74952d433fe862f1e62; 23817 lines.
174 confirmed IDs and 174 v1.0 design rows recovered. 172 rows have an exact baseline design identifier found in current source declarations. 22 distinct candidate test paths in the existing ledger.

Method: textual declaration-name matching only, not semantic implementation review or test execution. The last three matching declaration lines are shown for overloaded/redefined identifiers; declaration presence does not imply the function is the active runtime entry. Original private specification/criteria text is not duplicated on GitHub. No statuses promoted.

| ID | Ledger status | Baseline design symbols found in current index.html | Candidate test paths (not yet verified by this table) |
|---|---|---|---|
| 001 | ACCEPTED | COUNTRIES:L768 | tests/test_world_foundation.py; tests/test_world_phase9_replay.py |
| 002 | ACCEPTED | SITE_CATALOG:L1643 | tests/test_world_foundation.py; tests/test_world_phase9_replay.py |
| 003 | CANDIDATE_EVIDENCE | transportNetworkPage:L12359 | tests/audit_world_freight_coverage.py |
| 004 | OPEN_SCOPE | initFirm:L2063 | tests/test_world_phase2l_services.py; tests/test_world_phase2_property_services.py |
| 005 | CANDIDATE_EVIDENCE | sellMonthly:L4034 | tests/test_world_phase3_demand.py |
| 006 | OPEN_SCOPE | maybeWar:L3681 | tests/test_world_foundation.py |
| 007 | OPEN_SCOPE | updateWorld:L3690 | tests/test_world_phase8_competitive_bids.py; tests/test_world_phase9_replay.py |
| 008 | CANDIDATE_EVIDENCE | v21Freight:L11493 | tests/audit_world_freight_coverage.py |
| 009 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_construction.py |
| 010 | CANDIDATE_EVIDENCE | supplierPriceBase:L2259 | tests/test_world_phase3_demand.py |
| 011 | CANDIDATE_EVIDENCE | logisticsHubsPage:L12364 | tests/test_world_phase2l_services.py |
| 012 | CANDIDATE_EVIDENCE | worldInfrastructurePage:L13243 | tests/test_world_phase6_construction.py |
| 013 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase2l_products.py |
| 014 | OPEN_SCOPE | exportShipment:L2504 | tests/audit_world_freight_coverage.py |
| 015 | OPEN_SCOPE | planAI:L3772 | tests/test_world_phase8_competitive_bids.py |
| 016 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_power_contracts.py |
| 017 | CANDIDATE_EVIDENCE | placePartOrder:L6824 | tests/test_world_phase3_market_b2b.py |
| 018 | CANDIDATE_EVIDENCE | SUPPLY_TYPES:L2089 | tests/test_world_phase2l_products.py; tests/test_world_phase2_property_services.py; tests/test_world_phase9_replay.py |
| 019 | CANDIDATE_EVIDENCE | blankWorld:L2081 | tests/test_world_phase3_demand.py; tests/test_world_phase6_labor.py |
| 020 | OPEN_SCOPE | updateWorld:L3690 | tests/test_world_phase8_competitive_bids.py |
| 021 | CANDIDATE_EVIDENCE | borrow:L7478 | tests/test_world_phase2l_bank.py; tests/test_world_phase7_control.py |
| 022 | CANDIDATE_EVIDENCE | TECH_NODES:L1137 | tests/test_step9_1200_months.py; tests/test_world_phase9_replay.py |
| 023 | OPEN_SCOPE | maybeWar:L3681 | tests/test_world_foundation.py |
| 024 | CANDIDATE_EVIDENCE | borrow:L7478 | tests/test_world_phase6_construction.py |
| 025 | OPEN_SCOPE | rivalMonthlyStrategy:L1747 | tests/test_world_phase8_competitive_bids.py |
| 026 | CANDIDATE_EVIDENCE | processBankruptcyLiquidations:L4262 | tests/test_world_phase7_control.py |
| 027 | OPEN_SCOPE | updateWorld:L3690 | tests/test_world_catalog_integrity.py; tests/test_world_phase9_replay.py |
| 028 | CANDIDATE_EVIDENCE | consume:L3828 | tests/test_world_phase2l_products.py |
| 029 | CANDIDATE_EVIDENCE | manageFactoryV21:L11505 | tests/test_world_phase2l_products.py |
| 030 | ACCEPTED | newGame:L2703 | tests/test_world_foundation.py |
| 031 | OPEN_SCOPE | distributeSegmentV031:L3939 | tests/test_v031_demand_allocation.py; tests/test_world_phase3_market_b2b.py |
| 032 | CANDIDATE_EVIDENCE | factoryCapacity:L1535 | tests/test_world_phase2l_products.py; tests/test_world_phase6_power_contracts.py |
| 033 | CANDIDATE_EVIDENCE | autoShipModulesV21:L11849 | tests/audit_world_freight_coverage.py |
| 034 | CANDIDATE_EVIDENCE | createSub:L7509 | tests/test_world_phase6_construction.py; tests/test_world_phase7_control.py |
| 035 | CANDIDATE_EVIDENCE | ensureNetwork:L2264 | tests/test_world_phase2l_services.py; tests/test_world_phase5_map.py |
| 036 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_exploration.py |
| 037 | CANDIDATE_EVIDENCE | factoryBuild:L1805 | tests/test_world_phase6_construction.py |
| 038 | CANDIDATE_EVIDENCE | autoShipModulesV21:L11849 | tests/audit_world_freight_coverage.py |
| 039 | OPEN_SCOPE | updateWorld:L3690 | unavailable |
| 040 | CANDIDATE_EVIDENCE | consolidate:L7832 | tests/test_world_phase7_control.py; tests/test_step13_120_months.py; tests/test_world_phase9_replay.py |
| 041 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_exploration.py |
| 042 | CANDIDATE_EVIDENCE | issueModuleShipmentV21:L11828 | tests/test_world_phase2l_services.py |
| 043 | CANDIDATE_EVIDENCE | marketDemandSnapshotV031:L3901 | tests/test_world_phase3_demand.py |
| 044 | CANDIDATE_EVIDENCE | financials:L935 | tests/test_world_phase2l_bank.py; tests/test_world_phase7_control.py |
| 045 | CANDIDATE_EVIDENCE | reviewLineInvestment:L5993 | tests/test_world_phase6_construction.py |
| 046 | CANDIDATE_EVIDENCE | initFirm:L2063 | tests/test_world_phase6_exploration.py |
| 047 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase2d.py; tests/test_world_phase2l_products.py; tests/test_world_phase6_power_contracts.py |
| 048 | CANDIDATE_EVIDENCE | v21Freight:L11493 | tests/test_world_phase6_construction.py |
| 049 | CANDIDATE_EVIDENCE | cancelPartOrder:L6881 | tests/test_world_phase6_construction.py |
| 050 | CANDIDATE_EVIDENCE | check:L3674 | tests/test_step9_1200_months.py; tests/test_step13_120_months.py |
| 051 | OPEN_SCOPE | createSub:L7509 | tests/test_step10_37_pages.py; tests/test_world_phase7_control.py |
| 052 | CANDIDATE_EVIDENCE | productCostQuote:L2281 | tests/test_world_phase3_market_b2b.py |
| 053 | CANDIDATE_EVIDENCE | exportShipment:L2504 | tests/audit_world_freight_coverage.py |
| 054 | CANDIDATE_EVIDENCE | financials:L935 | tests/test_world_phase2l_bank.py; tests/test_world_phase7_control.py |
| 055 | OPEN_SCOPE | techBaseYear:L1084 | tests/test_world_phase3_demand.py |
| 056 | CANDIDATE_EVIDENCE | maOwnership:L8738 | tests/test_world_phase7_control.py |
| 057 | CANDIDATE_EVIDENCE | salesRoomV031:L3925 | tests/test_world_phase3_market_b2b.py |
| 058 | OPEN_SCOPE | maybeWar:L3681 | tests/test_world_catalog_integrity.py |
| 059 | CANDIDATE_EVIDENCE | factoryBuild:L1805 | tests/test_world_phase6_construction.py |
| 060 | CANDIDATE_EVIDENCE | competitorEvolution:L2593 | tests/test_world_phase7_control.py |
| 061 | CANDIDATE_EVIDENCE | deliverMaterials:L2297 | tests/test_world_phase3_market_b2b.py |
| 062 | CANDIDATE_EVIDENCE | worldPolicyPage:L13235 | tests/test_world_phase6_construction.py |
| 063 | CANDIDATE_EVIDENCE | v21Freight:L11493 | tests/audit_world_freight_coverage.py |
| 064 | OPEN_SCOPE | researchUnlocked:L1803 | unavailable |
| 065 | CANDIDATE_EVIDENCE | registerMarketSale:L1818 | tests/test_world_phase3_demand.py |
| 066 | CANDIDATE_EVIDENCE | sitePayrollFactor:L1697 | tests/test_world_phase6_labor.py |
| 067 | CANDIDATE_EVIDENCE | materialRequirement:L2278 | tests/test_world_phase2l_products.py |
| 068 | CANDIDATE_EVIDENCE | procureNetwork:L2317 | tests/test_world_phase3_market_b2b.py |
| 069 | CANDIDATE_EVIDENCE | settleNpcMarketV033:L2204 | tests/test_world_phase6_construction.py |
| 070 | OPEN_SCOPE | worldPolicyPage:L13235 | tests/test_world_foundation.py; tests/test_world_phase9_replay.py; tests/test_world_phase8_competitive_bids.py |
| 071 | OPEN_SCOPE | initFirm:L2063 | unavailable |
| 072 | CANDIDATE_EVIDENCE | processWarrantyMonth:L1451 | tests/test_world_phase2l_products.py |
| 073 | CANDIDATE_EVIDENCE | logisticsHubsPage:L12364 | tests/test_world_phase2l_services.py; tests/test_world_phase6_construction.py |
| 074 | CANDIDATE_EVIDENCE | placePartOrder:L6824 | tests/audit_world_freight_coverage.py |
| 075 | OPEN_SCOPE | updateWorld:L3690 | tests/test_world_phase9_replay.py; tests/test_world_phase8_competitive_bids.py |
| 076 | CANDIDATE_EVIDENCE | initFirm:L2063 | tests/test_world_phase6_exploration.py |
| 077 | OPEN_SCOPE | siteInvestmentQuote:L1696 | unavailable |
| 078 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_power_contracts.py |
| 079 | CANDIDATE_EVIDENCE | exportShipment:L2504 | tests/test_world_catalog_integrity.py |
| 080 | CANDIDATE_EVIDENCE | capitalPage:L11351 | tests/test_world_phase7_control.py |
| 081 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_exploration.py |
| 082 | OPEN_SCOPE | financeMonthly:L4533 | tests/test_world_phase7_control.py |
| 083 | CANDIDATE_EVIDENCE | dispatchPartOrder:L6870 | tests/audit_world_freight_coverage.py |
| 084 | CANDIDATE_EVIDENCE | executeCapitalIssuance:L11098 | tests/test_world_phase7_control.py |
| 085 | OPEN_SCOPE | marketDemandSnapshotV031:L3901 | tests/test_world_phase3_demand.py |
| 086 | CANDIDATE_EVIDENCE | financeMonthly:L4533 | tests/test_world_phase2l_bank.py; tests/test_world_phase7_control.py |
| 087 | CANDIDATE_EVIDENCE | distributeSegmentV031:L3939 | tests/test_world_phase2l_products.py |
| 088 | CANDIDATE_EVIDENCE | factoryBuild:L1805 | tests/test_world_phase6_construction.py |
| 089 | CANDIDATE_EVIDENCE | rivalMonthlyStrategy:L1747 | tests/test_world_phase3_market_b2b.py |
| 090 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_construction.py |
| 091 | CANDIDATE_EVIDENCE | borrow:L7478 | tests/test_world_phase2l_bank.py; tests/test_world_phase7_control.py |
| 092 | CANDIDATE_EVIDENCE | placePartOrder:L6824 | tests/test_world_phase2l_services.py |
| 093 | CANDIDATE_EVIDENCE | ensureSupplyNetwork:L2235 | tests/test_world_phase6_construction.py |
| 094 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase2l_products.py; tests/test_world_phase6_power_contracts.py |
| 095 | OPEN_SCOPE | planAILegacy:L3779 | tests/test_world_phase8_competitive_bids.py |
| 096 | CANDIDATE_EVIDENCE | procureNetwork:L2317 | tests/test_world_phase3_market_b2b.py |
| 097 | OPEN_SCOPE | blankWorld:L2081 | tests/test_world_phase3_demand.py |
| 098 | CANDIDATE_EVIDENCE | autoShipModulesV21:L11849 | tests/audit_world_freight_coverage.py |
| 099 | CANDIDATE_EVIDENCE | deliverMaterials:L2297 | tests/audit_world_freight_coverage.py |
| 100 | CANDIDATE_EVIDENCE | groupLoan:L7545 | tests/test_world_phase7_control.py |
| 101 | CANDIDATE_EVIDENCE | resourceOrderPointV034:L11626 | tests/test_world_phase3_market_b2b.py |
| 102 | CANDIDATE_EVIDENCE | marketDemandSnapshotV031:L3901 | tests/test_world_phase3_demand.py |
| 103 | CANDIDATE_EVIDENCE | procureNetwork:L2317 | tests/test_world_phase3_market_b2b.py |
| 104 | CANDIDATE_EVIDENCE | placePartOrder:L6824 | tests/audit_world_freight_coverage.py |
| 105 | CANDIDATE_EVIDENCE | runMonth:L4650 | tests/test_step9_1200_months.py; tests/test_step13_120_months.py; tests/test_world_phase9_replay.py |
| 106 | CANDIDATE_EVIDENCE | techPenalty:L1169 | tests/test_world_phase2l_products.py |
| 107 | CANDIDATE_EVIDENCE | placePartOrder:L6824 | tests/test_world_phase3_market_b2b.py |
| 108 | CANDIDATE_EVIDENCE | dispatchPartOrder:L6870 | tests/audit_world_freight_coverage.py |
| 109 | CANDIDATE_EVIDENCE | ym:L926 | tests/audit_world_freight_coverage.py |
| 110 | OPEN_SCOPE | competitorEvolution:L2593 | tests/test_step9_1200_months.py |
| 111 | OPEN_SCOPE | processMAMonth:L10757 | tests/test_world_phase8_competitive_bids.py |
| 112 | OPEN_SCOPE | corporateShareQuote:L9250 | tests/test_world_phase8_competitive_bids.py; tests/test_world_phase7_control.py |
| 113 | OPEN_SCOPE | executeShareBuybackV0271:L11177 | tests/test_world_phase7_control.py |
| 114 | OPEN_SCOPE | processMAMonth:L10757 | tests/test_world_phase8_competitive_bids.py |
| 115 | OPEN_SCOPE | corporateShareQuote:L9250 | tests/test_world_phase8_competitive_bids.py |
| 116 | OPEN_SCOPE | maValuation:L8743 | tests/test_world_phase8_competitive_bids.py |
| 117 | CANDIDATE_EVIDENCE | executeMADeal:L9191 | tests/test_world_phase7_control.py |
| 118 | OPEN_SCOPE | siblingMergerEligibility:L3193 | tests/test_world_phase8_competitive_bids.py |
| 119 | OPEN_SCOPE | mergeWhollyOwnedSubsidiaries:L3253 | tests/test_world_phase8_competitive_bids.py |
| 120 | CANDIDATE_EVIDENCE | processMAMonth:L10757 | tests/test_world_phase7_control.py; tests/test_world_phase8_competitive_bids.py |
| 121 | CANDIDATE_EVIDENCE | controlSet:L2889 | tests/test_world_phase7_control.py; tests/test_world_phase8_competitive_bids.py |
| 122 | CANDIDATE_EVIDENCE | maQuote:L8891 | tests/test_world_phase8_competitive_bids.py |
| 123 | OPEN_SCOPE | mergeWhollyOwnedSubsidiaries:L3253 | tests/test_world_phase8_competitive_bids.py |
| 124 | OPEN_SCOPE | competitorEvolution:L2593 | tests/test_world_phase8_competitive_bids.py |
| 125 | OPEN_SCOPE | corporateShareQuote:L9250 | tests/test_world_phase8_competitive_bids.py |
| 126 | ACCEPTED | controlSet:L2889 | tests/test_world_phase7_control.py; tests/test_world_phase8_competitive_bids.py |
| 127 | CANDIDATE_EVIDENCE | maQuote:L8891 | tests/test_world_phase7_control.py |
| 128 | CANDIDATE_EVIDENCE | reserveFunds:L3678 | tests/test_world_phase7_control.py |
| 129 | OPEN_SCOPE | siblingMergerEligibility:L3193 | tests/test_world_phase8_competitive_bids.py |
| 130 | CANDIDATE_EVIDENCE | executeCorporateShareTransfer:L9281 | tests/test_world_phase7_control.py |
| 131 | OPEN_SCOPE | mergerHeldShares:L3110 | tests/test_world_phase8_competitive_bids.py |
| 132 | OPEN_SCOPE | ownedGroup:L7717 | tests/test_world_phase7_control.py |
| 133 | CANDIDATE_EVIDENCE | company:L931 | tests/test_world_phase8_competitive_bids.py |
| 134 | CANDIDATE_EVIDENCE | consolidateExternalShareClasses:L8697 | tests/test_world_phase7_control.py |
| 135 | OPEN_SCOPE | maValuation:L8743 | tests/test_world_phase8_competitive_bids.py |
| 136 | OPEN_SCOPE | siblingMergerEligibility:L3193 | tests/test_world_phase7_control.py; tests/test_world_phase8_competitive_bids.py |
| 137 | OPEN_SCOPE | siblingMergerEligibility:L3193 | tests/test_world_phase7_control.py |
| 138 | OPEN_SCOPE | mergeWhollyOwnedSubsidiaries:L3253 | tests/test_world_phase8_competitive_bids.py |
| 139 | OPEN_SCOPE | mergeWhollyOwnedSubsidiaries:L3253 | tests/test_world_phase8_competitive_bids.py |
| 140 | OPEN_SCOPE | buyNegotiatedStake:L1953 | tests/test_world_phase7_control.py |
| 141 | OPEN_SCOPE | SITE_CATALOG:L1643 | tests/test_world_foundation.py |
| 142 | CANDIDATE_EVIDENCE | INDUSTRIAL_SITES:L1635 | tests/test_world_foundation.py |
| 143 | CANDIDATE_EVIDENCE | bomPartRecipe:L6315 | tests/test_world_phase2l_products.py |
| 144 | CANDIDATE_EVIDENCE | transportNetworkPage:L12359 | tests/audit_world_freight_coverage.py |
| 145 | CANDIDATE_EVIDENCE | npcDemandV033:L2155 | tests/test_world_phase3_demand.py |
| 146 | OPEN_SCOPE | POPULATION_ANCHORS:L688 | tests/test_world_foundation.py; tests/test_world_phase3_demand.py |
| 147 | CANDIDATE_EVIDENCE | SUPPLY_TYPES:L2089 | tests/test_world_phase2l_products.py |
| 148 | CANDIDATE_EVIDENCE | v21Freight:L11493 | tests/test_world_catalog_integrity.py |
| 149 | CANDIDATE_EVIDENCE | autoShipModulesV21:L11849 | tests/audit_world_freight_coverage.py |
| 150 | OPEN_SCOPE | newGame:L2703 | tests/test_world_phase9_replay.py |
| 151 | OPEN_SCOPE | initFirm:L2063 | tests/test_world_phase9_replay.py |
| 152 | CANDIDATE_EVIDENCE | supplierPriceBase:L2259 | tests/test_world_phase3_market_b2b.py |
| 153 | CANDIDATE_EVIDENCE | initFirm:L2063 | tests/test_world_phase6_exploration.py |
| 154 | CANDIDATE_EVIDENCE | transportNetworkPage:L12359 | tests/audit_world_freight_coverage.py; tests/test_world_phase6_construction.py |
| 155 | CANDIDATE_EVIDENCE | COUNTRIES:L768 | tests/test_world_catalog_integrity.py |
| 156 | CANDIDATE_EVIDENCE | blankWorld:L2081 | tests/test_world_phase3_demand.py |
| 157 | CANDIDATE_EVIDENCE | v21Freight:L11493 | tests/test_world_catalog_integrity.py |
| 158 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_exploration.py |
| 159 | OPEN_SCOPE | updateWorld:L3690 | tests/test_world_phase9_replay.py |
| 160 | OPEN_SCOPE | ensurePlantLocation:L1694 | tests/test_world_foundation.py |
| 161 | OPEN_SCOPE | marketDemandSnapshotV031:L3901 | tests/test_world_phase3_demand.py; tests/test_world_phase9_replay.py |
| 162 | CANDIDATE_EVIDENCE | reviewLineInvestment:L5993 | tests/test_world_phase6_construction.py |
| 163 | CANDIDATE_EVIDENCE | laborAndPlant:L3837 | tests/test_world_phase6_exploration.py |
| 164 | CANDIDATE_EVIDENCE | recordExportDelivery:L2453 | tests/test_world_phase8_competitive_bids.py |
| 165 | ACCEPTED | hireStaff:L7469 | tests/test_world_phase6_labor.py |
| 166 | CANDIDATE_EVIDENCE | blankWorld:L2081 | tests/test_world_foundation.py |
| 167 | CANDIDATE_EVIDENCE | worldMapPage:L13220 | tests/test_world_phase5_map.py |
| 168 | CANDIDATE_EVIDENCE | newWorldGame:L15480; newGame:L2703; savePayload:L7258; parsePayload:L7289; restore:L7405; boot:L7444 (manual mapping) | tests/test_world_foundation.py; tests/test_world_phase9_replay.py |
| 169 | CANDIDATE_EVIDENCE | recordExportDelivery:L2453 | tests/audit_world_freight_coverage.py |
| 170 | CANDIDATE_EVIDENCE | runMonth:L4650; check:L3674; consolidate:L7832; validateWorldExpansion:L15610; saveAuto:L7378 (manual mapping, cross-cutting audit) | tests/test_step9_1200_months.py; tests/test_step13_120_months.py; tests/test_world_phase9_replay.py |
| 171 | ACCEPTED | COUNTRIES:L768 | tests/test_world_foundation.py; tests/test_world_phase9_replay.py |
| 172 | CANDIDATE_EVIDENCE | SUPPLY_TYPES:L2089 | tests/test_world_phase2l_products.py; tests/test_world_phase2_property_services.py; tests/test_world_phase9_replay.py; tests/test_world_foundation.py |
| 173 | CANDIDATE_EVIDENCE | accruePartClaim:L6893 | tests/audit_world_freight_coverage.py |
| 174 | CANDIDATE_EVIDENCE | newGame:L2703 | tests/test_world_foundation.py; tests/test_world_phase9_replay.py |

Remaining: semantic operation/result/coverage review of every requirement; exact final-SHA tests; confirmed quantitative performance criteria; published HTML/deployment SHA; approved old-save/version scope and Figma if applicable. STEP 1 remains incomplete.

## Verified test file inventory

All 22 distinct ledger test paths were retrieved at the audit SHA. File existence is not a test pass or proof of full requirement coverage. The two unmatched original design rows 168/170 now have manually identified current source pointers. 174/174 rows have source pointers, but semantic review and exact coverage remain pending.

| Path | Blob SHA | Source lines |
|---|---|---:|
| tests/test_world_foundation.py | ca699882fef2bd805df046bf8fb405762fa4c28c | 276 |
| tests/test_world_phase9_replay.py | ac2e62966699e73f27dafac8339712266f240426 | 136 |
| tests/audit_world_freight_coverage.py | 27826828cf5aa80ca195b467de0a8e3801f9fec9 | 176 |
| tests/test_world_phase2l_services.py | 5e226cfc4a7de600966a7e6605f1ab63a88ec147 | 195 |
| tests/test_world_phase2_property_services.py | 0d7e64da535247382e0b8c8122fddda6640bd8e3 | 117 |
| tests/test_world_phase3_demand.py | a653bf8df9f5bb2cd489f0aa33b85d2b4bf49251 | 112 |
| tests/test_world_phase8_competitive_bids.py | bc981f0362382354b9fa88e6de85b4df3b3ab5fd | 2408 |
| tests/test_world_phase6_construction.py | 9abc7b1efa3cb5a253945c93d4f991c91e552e65 | 6288 |
| tests/test_world_phase2l_products.py | bc1d77911c835f0a532a07f36b1f5924ec4032cf | 119 |
| tests/test_world_phase6_power_contracts.py | 1d62f8ff6335b49b49b2392c33c1c9442352ca04 | 183 |
| tests/test_world_phase3_market_b2b.py | aaf7f0936b1fdfabe07a4b57ef476cfdba33c6e6 | 102 |
| tests/test_world_phase6_labor.py | cf7bb1bf5f5d49b76efbb913a688bd369c44cbc4 | 99 |
| tests/test_world_phase2l_bank.py | f1f28177f0c966ae05e1319e708ba19a724366ae | 226 |
| tests/test_world_phase7_control.py | 268a2168a31670494df06eabbd28df5f48c05b6f | 1587 |
| tests/test_step9_1200_months.py | 2dbe58b44df121739a264280ad5b835a764ad27b | 361 |
| tests/test_world_catalog_integrity.py | 5987e3560d78ec012426dc67c5ab8e4f04dc4c40 | 284 |
| tests/test_v031_demand_allocation.py | 385d11e14b4f3a568a80f215ec50ecd68e896a1a | 118 |
| tests/test_world_phase5_map.py | 005aa0c14fb42295b9bf33f05d4d3fe3bbe003aa | 385 |
| tests/test_world_phase6_exploration.py | d769a5880acc47280529480f3db25c0f7d99ac83 | 103 |
| tests/test_step13_120_months.py | b396a6571d7831f4df3d68ff6ab536c7353bac71 | 135 |
| tests/test_world_phase2d.py | 8404d73b3be89280d05ca276c3e97c43f5ccd35f | 126 |
| tests/test_step10_37_pages.py | 300a299e0edc98c1aa9ae06f0358958ea89da075 | 226 |
