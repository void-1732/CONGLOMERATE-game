# STEP 1 — 174 requirement-level candidate acceptance matrix

Audit development SHA: ee85e2a835804fff4d8f3ae017eb4fba889ce32a; actual PR-merge checkout SHA: 183b1c5ec61ef884d7f1744c7aacde7b13aca6a6. GitHub compare returned zero changed files (head to merge), ahead 1/behind 0. This is file-content comparison, not an exact same-SHA run.
Source: confirmed register IDs, v1.0 design summary/acceptance column, current source crosswalk and existing acceptance ledger. This records test planning and test-file-level execution evidence, **not** individual requirement acceptance. No new specification or approved numerical threshold is introduced. All 174 rows remain pending full semantic review.
[W]: https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152581/job/143425362213 (commands prior to failed freight audit completed; audit itself failed).
[D]: https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152560/job/143425361101 (demand-allocation PASS).
[L]: https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46871152321 (all five jobs still running, logs returned 404).
PASS means the named script completed on observed checkout; it does not mean all requirements linked to it passed. NOT CONFIRMED means no matching completed command/result in retrieved current logs, not proof of failure. A separate 120-month AI/factory regression passed but is not the dedicated expanded-world 120-month script. Prior ledger ACCEPTED entries refer to older SHAs; retained only as history.

| SPEC | Requirement scope / operation to inspect | Expected outcome / design criterion | Current source candidate | Candidate test and observed script result | Existing ledger (not promoted) |
|---|---|---|---|---|---|
| 001 | 世界40経済市場 | 市場40・ID一意 | COUNTRIES:L768 | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | ACCEPTED |
| 002 | 各市場3〜5主要都市 | 全市場で3〜5・領域参照有効 | SITE_CATALOG:L1643 | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | ACCEPTED |
| 003 | 物流企業・港湾・鉄道投資 | 物流企業の投資で当該設備容量増加 | transportNetworkPage:L12359 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 004 | 金融・不動産・通信・農業を含む全産業 | 各産業で承認済みの投入・産出・資産を処理 | initFirm:L2063 | test_world_phase2l_services.py: PASS [W]; test_world_phase2_property_services.py: PASS [W] | OPEN_SCOPE |
| 005 | 商品別需給・B2B・シェア | 商品別需給・契約・シェア一致、087適用 | sellMonthly:L4034 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 006 | 史実基準と経済・事件による歴史分岐 | 基準経路と分岐経路を固定入力で再現 | maybeWar:L3681 | test_world_foundation.py: PASS [W] | OPEN_SCOPE |
| 007 | 財政・金融・人口・投資・貿易マクロ | 各系列が国家別帳票へ反映 | updateWorld:L3690 | test_world_phase8_competitive_bids.py: NOT CONFIRMED; test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 008 | 国内路線・国際港湾・空港・航路 | 国内網と国際網を経由できる | v21Freight:L11493 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 009 | 資源・電力・物流・建設を優先 | 優先産業の供給契約・基礎シナリオが成立 | laborAndPlant:L3837 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 010 | 地域需給で市場価格変動 | 同商品で地域ごとの需給差が価格へ反映 | supplierPriceBase:L2259 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 011 | 物流企業の輸送・倉庫・港湾・配送契約 | 受託・保管・輸送・港湾運営を追跡 | logisticsHubsPage:L12364 | test_world_phase2l_services.py: PASS [W] | CANDIDATE_EVIDENCE |
| 012 | 国家・年代別の官民混合インフラ | 官民負担と制度切替を別記録 | worldInfrastructurePage:L13243 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 013 | 副産物・償却・品質・エネルギー・環境 | 副産物・原価・償却・消費量を検算 | laborAndPlant:L3837 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 014 | 外交・条約・関税・貿易金融・制裁・迂回 | 年代別規制と迂回処理、後発の簡略化を適用 | exportShipment:L2504 | audit_world_freight_coverage.py: FAIL [W] | OPEN_SCOPE |
| 015 | 契約・物流・海外展開・統合・危機対応AI | 各判断が権限・予算・合理的条件を守る | planAI:L3772 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 016 | 地域電力需給・送電・停電・燃料不足 | 燃料不足と送電制約で供給が変化 | laborAndPlant:L3837 | test_world_phase6_power_contracts.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 017 | B2B数量・価格・期限・品質・期間交渉 | 5条件を注文締結時に固定 | placePartOrder:L6824 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 018 | 約150種類の商品 | 172の150件・分類一致 | SUPPLY_TYPES:L2089 | test_world_phase2l_products.py: PASS [W]; test_world_phase2_property_services.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 019 | 国家別人口・平均賃金・失業率 | 国家値と市場集計を独立照合 | blankWorld:L2081 | test_world_phase3_demand.py: PASS [W]; test_world_phase6_labor.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 020 | 景気循環・金融危機・供給危機・政策 | 危機発生と政策反応を再現 | updateWorld:L3690 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 021 | プレイヤー銀行の預金・融資・株式・流動性 | 銀行業を操作し、預金元本・利益・現金を照合 | borrow:L7478 | test_world_phase2l_bank.py: PASS [W]; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 022 | 国・時代別技術伝播・模倣・特許満了、800技術維持 | 800 ID保持、年代・伝播・満了検査 | TECH_NODES:L1137 | test_step9_1200_months.py: RUNNING (checkout unverified) [L]; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 023 | 史実・イベント連動の政策 | 効力月で有効政策を切替 | maybeWar:L3681 | test_world_foundation.py: PASS [W] | OPEN_SCOPE |
| 024 | 融資・補助金・共同事業・回収期間 | 費用・資金源・回収期間を照合 | borrow:L7478 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 025 | 経営結果・競争に応じるAI | 実績差に応じて次回方針が変化 | rivalMonthlyStrategy:L1747 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 026 | 再建・清算・債権者配分・事業譲渡 | 再建と清算で債権・現金・資産を照合 | processBankruptcyLiquidations:L4262 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 027 | 貿易収支・金利・物価・資本移動が為替に反映 | レート変動と155の制度固定が両立 | updateWorld:L3690 | test_world_catalog_integrity.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 028 | 商品別の数量在庫 | 数量・原価が商品と所在で一致 | consume:L3828 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 029 | 研究連動の設備更新・性能 | 研究と更新後設備能力の対応を検証 | manageFactoryV21:L11505 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 030 | 難易度補正なし | 開始資本・緊急価格などから難易度補正を除去 | newGame:L2703 | test_world_foundation.py: PASS [W] | ACCEPTED |
| 031 | 価格・品質・ブランド・納期・契約・信用で競争 | 条件差が対象商品の需要・約定に反映 | distributeSegmentV031:L3939 | test_v031_demand_allocation.py: PASS [D]; test_world_phase3_market_b2b.py: PASS [W] | OPEN_SCOPE |
| 032 | 設備・資材・労働・電力・燃料・保守の生産制約 | 各制約を個別に与えて生産上限を検証 | factoryCapacity:L1535 | test_world_phase2l_products.py: PASS [W]; test_world_phase6_power_contracts.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 033 | 経路方針とAI最適化 | 指定方針内でAIが有効経路を選ぶ | autoShipModulesV21:L11849 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 034 | 多国籍子会社・JV・M&A・内部移転 | 別管轄法人、共同事業、対向仕訳を確認 | createSub:L7509 | test_world_phase6_construction.py: NOT CONFIRMED; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 035 | 都市の販売店・倉庫・ディーラー・容量 | 都市拠点別の販売・保管上限を検証 | ensureNetwork:L2264 | test_world_phase2l_services.py: PASS [W]; test_world_phase5_map.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 036 | 有限埋蔵量と採掘による減少 | 既存の法人共通量を鉱床別にし、採掘と減少が一致 | laborAndPlant:L3837 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 037 | 建設請負の資材・労働・設備調達 | 請負契約の投入・工程・原価照合 | factoryBuild:L1805 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 038 | モード別の数値輸送容量 | 共有区間の数値上限を超えない | autoShipModulesV21:L11849 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 039 | 投資・雇用・交通による都市成長 | 都市指標が変化し、102の固定配分は維持 | updateWorld:L3690 | no candidate | OPEN_SCOPE |
| 040 | 子会社・通貨・内部取引の連結財務 | 内部消去・換算・連結BS/PL/CF一致 | consolidate:L7832 | test_world_phase7_control.py: NOT CONFIRMED; test_step13_120_months.py: NOT CONFIRMED; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 041 | 埋蔵減少を採掘費・価格へ反映 | 埋蔵低下で承認済み係数どおりに変動 | laborAndPlant:L3837 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 042 | 数量・料金・納期の基本輸送契約 | 三条件を保存し、基本違約金を徴収しない | issueModuleShipmentV21:L11828 | test_world_phase2l_services.py: PASS [W] | CANDIDATE_EVIDENCE |
| 043 | 都市需要配分の初期案、102優先 | 国家総量と固定都市配分が一致 | marketDemandSnapshotV031:L3901 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 044 | 銀行の預金・資本・流動性・産業集中 | 集中度と資本・流動性の制約を検証 | financials:L935 | test_world_phase2l_bank.py: PASS [W]; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 045 | 収益性・回収期間による設備投資 | 採算・回収期間が投資判断に反映 | reviewLineInvestment:L5993 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 046 | 史実と企業探鉱による資源発見 | 既知・未発見・探鉱発見を区別 | initFirm:L2063 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 047 | 有限設備寿命と性能低下 | 経年で性能低下し更新で回復 | laborAndPlant:L3837 | test_world_phase2d.py: PASS [W]; test_world_phase2l_products.py: PASS [W]; test_world_phase6_power_contracts.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 048 | 容量超過による混雑・待機・遅延 | 超過分が待機し到着見込みに反映 | v21Freight:L11493 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 049 | 未納記録・解除・基本違約金なし | 未納分のみ解除・返金、違約金なし | cancelPartOrder:L6881 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 050 | 階層型・差分計算と整合性検証 | 集約の有無で残高・所有権が一致 | check:L3674 | test_step9_1200_months.py: RUNNING (checkout unverified) [L]; test_step13_120_months.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 051 | 最低資本を満たす新規参入 | 基準未満を拒否し、到達時に参入可能 | createSub:L7509 | test_step10_37_pages.py: NOT CONFIRMED; test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 052 | 原価＋目標利益率の提示価格 | 標準原価と目標率から再計算可能 | productCostQuote:L2281 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 053 | 国際輸送遅延は距離＋混雑 | 距離と混雑を独立に変え遅延を検証 | exportShipment:L2504 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 054 | 銀行の融資損失は資本減少 | 貸倒で銀行の資産・自己資本が減少 | financials:L935 | test_world_phase2l_bank.py: PASS [W]; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 055 | 時代別の産業・技術・需要構造 | 1900年と後年の解禁・需要構造が変化 | techBaseYear:L1084 | test_world_phase3_demand.py: PASS [W] | OPEN_SCOPE |
| 056 | 株数・持分・議決権・配当・支配 | 名簿、議決権、配当、支配の照合 | maOwnership:L8738 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 057 | 在庫が販売上限、売残りを保持 | 販売・引当が可用在庫以下、残量一致 | salesRoomV031:L3925 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 058 | 史実の年代別貿易制限 | 効力前後で経路・出荷可否を検証 | maybeWar:L3681 | test_world_catalog_integrity.py: PASS [W] | OPEN_SCOPE |
| 059 | 建設会社への発注でインフラ増設 | 請負の竣工後にだけ容量増加 | factoryBuild:L1805 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 060 | 清算法人の操業停止と資産清算 | 停止後の生産ゼロ、清算残高一致 | competitorEvolution:L2593 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 061 | 内部移転価格は地域市場価格基準 | 地域価格を参照し、連結で内部利益消去 | deliverMaterials:L2297 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 062 | 国・時代別の産業政策 | 国家・年代の組ごとに政策反映 | worldPolicyPage:L13235 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 063 | 費用は距離×換算数量が基本 | 157の式で距離・負荷に比例 | v21Freight:L11493 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 064 | 年代・国別の自然な技術伝播 | ライセンスなしで許容された伝播が成立 | researchUnlocked:L1803 | no candidate | OPEN_SCOPE |
| 065 | 四半期の市場シェア更新 | 月次実績から四半期だけ更新 | registerMarketSale:L1818 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 066 | 給与は国家平均賃金×従業員数が基準 | 勤務地の国家賃金と人数を参照 | sitePayrollFactor:L1697 | test_world_phase6_labor.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 067 | 標準原価を原材料市場価格で補正 | 材料価格ショックが該当商品の原価へ反映 | materialRequirement:L2278 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 068 | 仕入先は運賃込み最小到着原価 | 安価な遠方と近隣を総費用で比較 | procureNetwork:L2317 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 069 | 混雑を契機に容量投資、162で順位 | 混雑の有無と採算順位を別に検証 | settleNpcMarketV033:L2204 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 070 | 国家別GDP・物価・失業・金利・貿易収支表示 | 5指標を国家選択から照合 | worldPolicyPage:L13235 | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 071 | 時代・歴史を反映した固定ブランド基礎値 | 初期係数と後天的変動を別記録 | initFirm:L2063 | no candidate | OPEN_SCOPE |
| 072 | 不良品の検査・修理・再加工・廃棄 | 不良ロットごとの数量・費用・処置を照合 | processWarrantyMonth:L1451 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 073 | 倉庫別の容量・費用・立地・転送・不足 | 容量満杯と転送時の所在・原価を検査 | logisticsHubsPage:L12364 | test_world_phase2l_services.py: PASS [W]; test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 074 | B2B即時または30/60/90日 | 4条件を選べ、契約期限が一致 | placePartOrder:L6824 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 075 | 国家マクロの月次履歴・チャート | 国家系列が月ごとに再読込できる | updateWorld:L3690 | test_world_phase9_replay.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 076 | 土地所有権に基づく鉱物開発権 | 権利のない採掘を防ぎ、譲渡を追跡 | initFirm:L2063 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 077 | 開発・投資で都市地価変動 | 投資が該当都市の地価へ反映 | siteInvestmentQuote:L1696 | no candidate | OPEN_SCOPE |
| 078 | 電力不足時に生活・病院・基幹産業優先 | 供給不足下で優先順を検証 | laborAndPlant:L3837 | test_world_phase6_power_contracts.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 079 | 輸入先国家ごとに一律関税 | 同一国家は同一率、複合市場内の別管轄を区別 | exportShipment:L2504 | test_world_catalog_integrity.py: PASS [W] | CANDIDATE_EVIDENCE |
| 080 | 経営者が配当額・有無を決定 | 無配・配当決議・実払を分離 | capitalPage:L11351 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 081 | 採掘は施設・埋蔵・費用・労働で制約 | 制約ごとの上限と在庫増分を照合 | laborAndPlant:L3837 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 082 | 国家・年代別法人税 | 一律15%を制度表参照へ変更 | financeMonthly:L4533 | test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 083 | 出荷元減少・到着先増加 | 出荷・輸送中・到着で数量保存 | dispatchPartOrder:L6870 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 084 | 増資で資金と発行済株式数増加 | 増資後の現金、株数、希薄化が一致 | executeCapitalIssuance:L11098 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 085 | 技術普及に応じて新旧産業需要が推移 | 普及率に応じ産業別の総需要が変化 | marketDemandSnapshotV031:L3901 | test_world_phase3_demand.py: PASS [W] | OPEN_SCOPE |
| 086 | 月次の元利均等または指定額返済 | 元金・利息・未払い残を個別検算 | financeMonthly:L4533 | test_world_phase2l_bank.py: PASS [W]; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 087 | 商品間の代替禁止 | 欠品Aが商品Bへ流れない | distributeSegmentV031:L3939 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 088 | 契約時の固定工期 | 確定工期と竣工・能力付与の月が一致 | factoryBuild:L1805 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 089 | 希望販売価格は四半期更新 | 期中に希望価格が自動更新されない | rivalMonthlyStrategy:L1747 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 090 | インフラ維持費は施設規模比例 | 同一条件で規模比例の固定費 | laborAndPlant:L3837 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 091 | 通常調達は負債か増資を選択 | 両入口を維持し、117の買付資金と分離 | borrow:L7478 | test_world_phase2l_bank.py: PASS [W]; test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 092 | B2Bを注文ごとに在庫から販売 | 注文・ロット・検収が対応 | placePartOrder:L6824 | test_world_phase2l_services.py: PASS [W] | CANDIDATE_EVIDENCE |
| 093 | 資源は地域の集積拠点・倉庫を経由 | 出荷先と積替え倉庫を追跡 | ensureSupplyNetwork:L2235 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 094 | 原料・電力・労働不足で自動停止 | それぞれの不足で対象施設が停止 | laborAndPlant:L3837 | test_world_phase2l_products.py: PASS [W]; test_world_phase6_power_contracts.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 095 | 不況AIは費用・生産・雇用・投資を縮小 | 危機入力で4項目の優先が変化 | planAILegacy:L3779 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 096 | プレイヤー補充は手動 | 月次だけでは新規補充注文が生成されない | procureNetwork:L2317 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 097 | 国家・年代別の歴史的需要基準 | 基準を国・年代・商品で参照 | blankWorld:L2081 | test_world_phase3_demand.py: PASS [W] | OPEN_SCOPE |
| 098 | 物流容量は受付先着 | 同一区間の先行便が先に容量を取る | autoShipModulesV21:L11849 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 099 | 国際取引は売り手本国通貨が原則 | 売り手・買い手の異通貨仕訳と契約通貨を照合 | deliverMaterials:L2297 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 100 | 子会社現預金独立、親子資金移動は配当 | 自由プールなし、配当決済を対向照合 | groupLoan:L7545 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 101 | AIは在庫基準未満で発注 | 閾値前後と輸送中を含む発注量を検証 | resourceOrderPointV034:L11626 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 102 | 国家需要を都市に固定比率で配分 | 比率総和・整数配賦・需要総量一致 | marketDemandSnapshotV031:L3901 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 103 | B2B在庫不足時は注文先着 | 比例按分を先着の期待値に変更 | procureNetwork:L2317 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 104 | 掛期限は受注日＋30/60/90日 | 受注日の違いと月またぎを検証 | placePartOrder:L6824 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 105 | 固定月次順序 | 段階順と巻戻し、締め後仕訳ゼロ | runMonth:L4650 | test_step9_1200_months.py: RUNNING (checkout unverified) [L]; test_step13_120_months.py: NOT CONFIRMED; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 106 | 商品登場は年代と企業研究に連動 | 年代・研究の片方だけでは商品解禁なし | techPenalty:L1169 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 107 | 在庫内部分受注、残りは不成立 | 注文50・在庫30で成立30、不成立20 | placePartOrder:L6824 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 108 | 輸送中は納品まで売り手所有 | 出荷・支払が所有移転を起こさない | dispatchPartOrder:L6870 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 109 | 暦日計算、該当月末決済 | 1900年の月末・年またぎ、原期限保持 | ym:L926 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 110 | 参入・退出・上限・小規模集約 | 営業数と履歴数を分け、集約前後で帳簿一致 | competitorEvolution:L2593 | test_step9_1200_months.py: RUNNING (checkout unverified) [L] | OPEN_SCOPE |
| 111 | 規模・価格・収益・技術・シェア・垂直統合で買収評価 | 評価各項目と候補順位を再現 | processMAMonth:L10757 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 112 | 敵対時に市場買付・公開買付 | 市場約定と公開応募を別々に検証 | corporateShareQuote:L9250 | test_world_phase8_competitive_bids.py: NOT CONFIRMED; test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 113 | 友好先・自己株・価格交渉・年代別防衛 | 許容される防衛手段・資金を検証 | executeShareBuybackV0271:L11177 | test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 114 | 子会社維持か吸収合併か戦略判定 | 条件・採算差で維持と合併へ分岐 | processMAMonth:L10757 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 115 | 国・年代・業種・市場集中による規制 | 制度・集中度境界で承認可否が変化 | corporateShareQuote:L9250 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 116 | 純資産・利益・市場評価・相乗効果で価格 | 評価内訳と提示額を照合 | maValuation:L8743 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 117 | 買い手現預金で株式買付 | 借入・増資・相殺を株式買付資金に使わない | executeMADeal:L9191 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 118 | 国家・年代別の少数株主保護 | 適用制度、対価、通知・承認条件を照合 | siblingMergerEligibility:L3193 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 119 | 全資産・負債・株式・契約承継と監査 | 全承継明細、失敗時の全取消 | mergeWhollyOwnedSubsidiaries:L3253 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 120 | 大企業中心の四半期評価と連続買収制限 | 四半期だけ検討し、再買収間隔を検証 | processMAMonth:L10757 | test_world_phase7_control.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 121 | 保有比率による段階判定 | 参加・支配・完全子会社を区別 | controlSet:L2889 | test_world_phase7_control.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 122 | 競合買収は最高提示価格優先 | 複数の有効提案を通貨換算して順位判定 | maQuote:L8891 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 123 | 先に全資産を承継、整理は後段 | 合併直後の資産全件と後日の処分を照合 | mergeWhollyOwnedSubsidiaries:L3253 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 124 | 参入抑制・採算M&A・計算集約 | 履歴数で参入を塞がず、採算理由を保持 | competitorEvolution:L2593 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 125 | 為替・投資規制・競争法・法人制度による国際M&A | 国・通貨・案件条件ごとの適格性を検査 | corporateShareQuote:L9250 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 126 | 30/70/100基準 | 各閾値の直前・一致・超過を検証 | controlSet:L2889 | test_world_phase7_control.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | ACCEPTED |
| 127 | 株主別の必要プレミアム | 異なる売却条件で成立株数が変化 | maQuote:L8891 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 128 | 提案時予約、取得時決済、失敗時解放 | 二重予約なし、失敗時に利用可能額が戻る | reserveFunds:L3678 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 129 | 少数株主に存続企業株式を交付 | 交付数・旧株消滅・名簿を照合 | siblingMergerEligibility:L3193 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 130 | 国際M&Aは買い手本国通貨 | 支払通貨・換算・売り手受取を記録 | executeCorporateShareTransfer:L9281 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 131 | 他社株式の一括移管・合算・監査・取消 | 既存同銘柄と合算し、監査失敗で取消 | mergerHeldShares:L3110 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 132 | 循環持株を保持し支配を一元判定 | 循環名簿保持、重複支配・二重連結防止 | ownedGroup:L7717 | test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 133 | 消滅法人は通常一覧から除外し履歴参照 | 通常一覧に出ず、旧IDの履歴を開ける | company:L931 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 134 | 株主固有IDと売買・増資・合併後監査 | 同一発行体・株主の重複なし | consolidateExternalShareClasses:L8697 | test_world_phase7_control.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 135 | 企業価値による交換比率、希薄化・端数検証 | 価値比率と交付後株数・端数が一致 | maValuation:L8743 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 136 | 契約・借入・債権債務の承継 | 未履行契約の相手・期限・残高を追跡 | siblingMergerEligibility:L3193 | test_world_phase7_control.py: NOT CONFIRMED; test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 137 | 合併自己株は保持、議決権除外 | 合併で生じた自己株が名簿と無議決権に反映 | siblingMergerEligibility:L3193 | test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 138 | 全従業員を一旦承継し段階再編 | 合併直後の人数保存、再編は別イベント | mergeWhollyOwnedSubsidiaries:L3253 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 139 | 実績・ブランド力・維持費でブランド判断 | 維持・統合・廃止理由を保存 | mergeWhollyOwnedSubsidiaries:L3253 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | OPEN_SCOPE |
| 140 | M&A前後監査と原子的取消 | 各処理点の故障注入で状態を復元 | buyNegotiatedStake:L1953 | test_world_phase7_control.py: NOT CONFIRMED | OPEN_SCOPE |
| 141 | 国家ID・都市所属履歴・歴史分岐 | 都市IDを維持し、過去所属を再現 | SITE_CATALOG:L1643 | test_world_foundation.py: PASS [W] | OPEN_SCOPE |
| 142 | 首都・人口・経済規模を都市選定で優先 | 候補ごとの採用基準・出典を確認 | INDUSTRIAL_SITES:L1635 | test_world_foundation.py: PASS [W] | CANDIDATE_EVIDENCE |
| 143 | 商品・技術世代別レシピと副産物 | 版・原料・設備・副産物を照合 | bomPartRecipe:L6315 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 144 | 国内都市間と国際航路の階層網 | 国内区間と国際区間を接続・別計上 | transportNetworkPage:L12359 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 145 | 家計需要と企業材料需要を分離・統合 | 区分別需要の合計が商品市場と一致 | npcDemandV033:L2155 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 146 | GDP・人口・賃金などの固定初期基準 | 初期値固定、国家内訳と市場集計を検算 | POPULATION_ANCHORS:L688 | test_world_foundation.py: PASS [W]; test_world_phase3_demand.py: PASS [W] | OPEN_SCOPE |
| 147 | 分類別の数量単位 | 単位・刻み・換算の異常を拒否 | SUPPLY_TYPES:L2089 | test_world_phase2l_products.py: PASS [W] | CANDIDATE_EVIDENCE |
| 148 | モード別の実路線距離 | 同一発着点でもモード別距離を参照 | v21Freight:L11493 | test_world_catalog_integrity.py: PASS [W] | CANDIDATE_EVIDENCE |
| 149 | 重量・容積換算負荷で容量制約 | 重量・容積どちらの制約も検出 | autoShipModulesV21:L11849 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 150 | 初期AI企業数は国家GDP・産業規模に比例 | 基準値から企業数・端数配分を再現 | newGame:L2703 | test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 151 | 初期施設・能力はGDP・産業・技術に連動 | 同時代の施設数・能力・技術参照を検証 | initFirm:L2063 | test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 152 | 初期価格は商品基準＋物価・輸送・需給 | 各補正を変え初期価格を照合 | supplierPriceBase:L2259 | test_world_phase3_market_b2b.py: PASS [W] | CANDIDATE_EVIDENCE |
| 153 | 史実参考の既知・未発見鉱床と探鉱 | 既知鉱床と探鉱で初めて開発可能な鉱床を区別 | initFirm:L2063 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 154 | 史実参考の初期物流と建設による拡張 | 開通当初と増設竣工の前後を検証 | transportNetworkPage:L12359 | audit_world_freight_coverage.py: FAIL [W]; test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 155 | 現代通貨・制度原則固定、レート変動 | 歴史イベントでも制度を自動切替せずレートは変動 | COUNTRIES:L768 | test_world_catalog_integrity.py: PASS [W] | CANDIDATE_EVIDENCE |
| 156 | GDP・所得・価格から初期消費需要 | 入力別に初期商品需要が再現可能 | blankWorld:L2081 | test_world_phase3_demand.py: PASS [W] | CANDIDATE_EVIDENCE |
| 157 | 負荷×モード単価×路線距離の運賃 | 各因子と丸め、区間合計を検証 | v21Freight:L11493 | test_world_catalog_integrity.py: PASS [W] | CANDIDATE_EVIDENCE |
| 158 | 枯渇停止と周辺探鉱 | ゼロ埋蔵時に停止し別鉱床探鉱可 | laborAndPlant:L3837 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 159 | 投資・技術・内外需・政策で産業成長 | 各要因の効果を固定入力で検証 | updateWorld:L3690 | test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 160 | 所有権保全と所属・税制・規制更新 | 変遷前後の法人・施設・株主・契約を照合 | ensurePlantLocation:L1694 | test_world_foundation.py: PASS [W] | OPEN_SCOPE |
| 161 | 月次需要は所得・GDP・物価に連動 | 各指標の変化が品目別需要に反映 | marketDemandSnapshotV031:L3901 | test_world_phase3_demand.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | OPEN_SCOPE |
| 162 | 物流投資は建設費・運賃収入・維持費で採算優先 | 混雑度とは別に採算順を検証 | reviewLineInvestment:L5993 | test_world_phase6_construction.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 163 | 探鉱投資で発見確率・調査精度向上 | 投資額に対し承認済み確率・精度が単調増加 | laborAndPlant:L3837 | test_world_phase6_exploration.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 164 | 国家貿易統計は輸出・輸入総額 | 国家総額と明細一致、内部取引・返送の二重計上なし | recordExportDelivery:L2453 | test_world_phase8_competitive_bids.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 165 | 労働不足時の採用先着順 | 限定人員を先行求人が取得 | hireStaff:L7469 | test_world_phase6_labor.py: NOT CONFIRMED | ACCEPTED |
| 166 | 独立・統一・国家成立で市場開放 | 効力前を制限し、当日以降に開放 | blankWorld:L2081 | test_world_foundation.py: PASS [W] | CANDIDATE_EVIDENCE |
| 167 | 国・都市選択と港湾・鉄道・国際航路地図 | オフラインで各レイヤーと選択連動 | worldMapPage:L13220 | test_world_phase5_map.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 168 | 旧移行不要、新規ゲーム開始 | 新形式は復元、旧形式を自動移行しない | newWorldGame:L15480; newGame:L2703; savePayload:L7258; parsePayload:L7289; restore:L7405; boot:L7444 (manual mapping) | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 169 | 納品時売上、期限と実入金を別管理 | 部分納品・先払い・後払いで売上と現金を分離 | recordExportDelivery:L2453 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 170 | 全領域の統合・長期・保存・性能監査 | 長期経済・物流・株式・歴史・オフラインを通す | runMonth:L4650; check:L3674; consolidate:L7832; validateWorldExpansion:L15610; saveAuto:L7378 (manual mapping, cross-cutting audit) | test_step9_1200_months.py: RUNNING (checkout unverified) [L]; test_step13_120_months.py: NOT CONFIRMED; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |
| 171 | 地域内訳13/12/7/5/3・複合4市場 | 添付の構成と40市場を照合 | COUNTRIES:L768 | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | ACCEPTED |
| 172 | 150品目、30/45/30/30/15 | 分類件数・対応先・重複を検査 | SUPPLY_TYPES:L2089 | test_world_phase2l_products.py: PASS [W]; test_world_phase2_property_services.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED; test_world_foundation.py: PASS [W] | CANDIDATE_EVIDENCE |
| 173 | 納品前期限の前払・前受と未納返金 | 前払→一部納品→残額返金、再処理でも一度だけ計上 | accruePartClaim:L6893 | audit_world_freight_coverage.py: FAIL [W] | CANDIDATE_EVIDENCE |
| 174 | 1900年開始と歴史基準の初期状態 | 開始1900年1月、史実基準・推計・候補を識別 | newGame:L2703 | test_world_foundation.py: PASS [W]; test_world_phase9_replay.py: NOT CONFIRMED | CANDIDATE_EVIDENCE |

## Existing known scope notes (not resolved by this matrix)

- SPEC-007: Partial goods trade and national macro history evidence only: settled vehicle exports update jurisdiction balances on delivery, not dispatch; persisted journal and rate tamper rejection. Fiscal, monetary, population and investment integration not accepted. Monthly macro now uses booked investment, R&D, tax/grant, settled merchandise and confirmed cash equity payments. Industry and cumulative consumer prices affect demand; floating FX responds to trade, capital, rates and inflation. Currency union and peg rules preserved. Actual JS with substitute DOM targeted checks and one-month replay passed; browser CI and wider scope pending. No acceptance promotion.
- SPEC-027: Monthly macro now uses booked investment, R&D, tax/grant, settled merchandise and confirmed cash equity payments. Industry and cumulative consumer prices affect demand; floating FX responds to trade, capital, rates and inflation. Currency union and peg rules preserved. Actual JS with substitute DOM targeted checks and one-month replay passed; browser CI and wider scope pending. No acceptance promotion.
- SPEC-031: Partial only: v0.31 real scoring confirms price and dealer reach sensitivity, allocation respects stocks, transport capacity and demand conservation; phase 3 real B2B regional price and delivery/contract settlement. Quality, brand, delivery time, contractual and credit effects on integrated competitive choice remain unaccepted; world-mode full coverage unproven.
- SPEC-051: Foreign subsidiary and overseas sales agency formation now use actual spot conversion and target reference currency; verify opening capital and rollback failed setup. Nine actual engine checks with substitute DOM passed; full browser CI pending. No acceptance promotion.
- SPEC-070: Monthly simulated macro history, settled goods trade, and a separate sourced 1900–2022 annual GDP display implemented. GDP gaps, additional historical series, full original scope and final CI remain to be reviewed.
- SPEC-075: Monthly simulated macro history includes settled goods trade by jurisdiction. Services and other balance-of-payments flows, full original scope and final CI remain to be reviewed.
- SPEC-082: Austria standard rate 24% (2023), 23% (2024–26); Russia standard 25% (2025–26). Sources USP and FNS, future carry labelled, prior booked assessments preserved by sequence cutoff. 22 targeted game JS conditions passed; formal browser CI and wider country/year tax scope pending. Luxembourg ACD combined nominal top rate, Luxembourg City: 24.94% in 2024, 23.87% 2025–26; future carried, 2027 proposals not enacted in model. Separate sequence cutoff preserves historical tax assessments. No graduated bands, municipal variation or minimum tax. 14 actual tax-profile/validator fixture checks passed; 12 browser assertions added, formal CI pending. Source https://impotsdirects.public.lu/fr/az/c/charg_fisc.html. Philippines CREATE Section 27(A): regular domestic 25% rate from July 2020, retained under CREATE MORE. Existing monthly assessments preserve booked rates through a sequence boundary. Monthly profit is a proxy; annual transition proration, reduced rates, incentives and minimum tax remain open. Twelve Chromium checks passed. Sources https://bir-cdn.bir.gov.ph/local/pdf/RR%20No.%205-2021.pdf and https://bir-cdn.bir.gov.ph/BIR/pdf/RR%207-2025.pdf. Kenya KRA temporary resident corporation tax: 25% for April–December 2020 with the ordinary 30% rate before and after. Monthly profit proxy and sequence-based preservation of booked assessments. Twelve Chromium conditions passed, including migration, ledger, consolidated cash flow and tamper refusal. Annual proration and company-specific regimes remain open. Source https://www.kra.go.ke/news-center/public-notices/1054-accounting-for-corporation-tax-residents-in-years-of-income-2020-and-2021. Chile SII partly integrated first-category tax model: 25.5% in 2017, 27% in 2018–2026. Law 21.850 transitory Art. 6 reduces the general rate to 25.5% in 2027, 24% in 2028, and 23% from 2029. Thirteen Chromium conditions passed, including preserving legacy 2021 assessments, validating new accruals and rejecting altered rates, rule sources and cutoffs. Smaller-business regimes, annual returns, credits and deductions remain open. Source https://www.bcn.cl/leychile/Navegar?idNorma=1229250&idParte=10613934.
- SPEC-112: Partial only: market/public-lot staged acquisitions and corporate hostile proposal competition-review rejection (US fixture). Distinct legally compliant public tender offer, combined execution and jurisdiction/era rules remain unimplemented or unverified. No acceptance promotion.
- SPEC-113: Partial enabling mechanism only: integer share registry self-share purchase, treasury cancellation, transfer, save and tamper checks. No proof of use as a takeover defense, white knight, bargaining or jurisdiction/era legality; OPEN_SCOPE retained.
- SPEC-114: Individual 11-condition strategic retention test: reject unprofitable, different industry/site, crisis, non-review month, disabled AI, unreconciled claims and incomplete PMI; approve eligible AI merger and prevent duplicates. Partial strategy coverage, formal CI pending.
- SPEC-115: NZ Commerce Commission May 2022 guidance paras 3.50–3.54: CR3 70% boundary and merged share 40%/20%, first full month June 2022, country/industry group sales proxy. 14 game JS checks; not legal clearance or comprehensive cross-border review. Formal CI pending. Mexico CT-001/2015 sections 6.1–6.3: from June 2015, apply the three low-risk HHI paths and an exact ranking of independent post-deal groups using country/industry sales. Conservative hold at a tie for fourth. Fourteen Chromium checks cover thresholds, quote, stale reservation, save and non-control. CNA still lists the criteria. Earlier regimes, filing thresholds, market definition and substantive approval remain open. Source https://dof.gob.mx/nota_detalle.php?codigo=5392185&fecha=14/05/2015. Chile FNE horizontal screening from November 2012, with the revised source from June 2022. Fourteen Chromium conditions cover exact HHI and increment boundaries, non-control, save restore, and re-review of reserved funds. Country/industry sales proxy only; statutory notification and substantive analysis remain open.
- SPEC-118: Partial only: same-country Japanese direct-parent minority exchange checks include allocation, voluntary reserve terms, blocked execution without ledger mutation, preserved minority holdings, receipt/journal tamper rejection and restore (22 checks). No country/year statutory minority protection model, other ownership structures or final-SHA browser evidence yet. OPEN_SCOPE retained.
- SPEC-119:  All-account mirrored merger journal validation when both journals remain available: exact BigInt debit/credit totals, account existence, safe integer values and opposite net flow including PPE, inventory, capital and liability. Fourteen actual helper fixture checks passed; ten browser assertions registered. Archived journal pairs, coordinated forgery, complete legal succession and formal CI remain open. Reject repeated accounts or offsetting debit/credit insertions in merger transfers. Validate the retained side after the other journal rolls out of the 10,000-entry window. Four additional Chromium conditions passed including actual postings, restoration and tamper rejection. An archived counterpart’s full contents remain unverified. Persist the original full posting as a separate succession receipt, cross-checked against either live journal after rollover. Five added Chromium conditions cover balanced account substitution, receipt and marker removal, receipt substitution and legacy save migration. After either original journal rolls over, keep its account posting separately in the corresponding firm archive. Six additional Chromium conditions cover both sides rolled over, a plan plus one archived posting changed together, missing or orphan archives, malformed records and old saves. A coordinated rewrite of the plan and both archives, and comprehensive legal succession remain open.
- SPEC-123: Existing merger/minority/held-share/staff regression verifies cash/PPE and personnel/share succession at integration, not all assets or post-merger site profitability/disposal. Actual game JS checks passed; formal CI and later closure/sale scope pending.
- SPEC-124: Partial evidence: AI merger business case, post-PMI planning, one-time execution and active-company count reduction after completed merger; entry restraint and computational aggregation remain open.
- SPEC-125: NZ Commerce Commission May 2022 guidance paras 3.50–3.54: CR3 70% boundary and merged share 40%/20%, first full month June 2022, country/industry group sales proxy. 14 game JS checks; not legal clearance or comprehensive cross-border review. Formal CI pending. Singapore CCS revised substantive assessment guidance effective 2022-02; 40% merged share or 20% and CR3>=70%, structural hold, using game control and country/industry sales proxy. Earlier guidance, legal control threshold, market definition, exemptions and non-structural review remain open. 12 isolated actual-function checks with fixtures passed; 14 browser assertions added, formal CI pending. Sources https://www.ccs.gov.sg/anti-competitive-practices/mergers-and-acquisitions/ and https://www.ccs.gov.sg/media-and-events/newsroom/announcements-and-media-releases/cccs-revises-competition-guidelines-for-greater-clarity-and-guidance/. Mexico CT-001/2015 sections 6.1–6.3: from June 2015, apply the three low-risk HHI paths and an exact ranking of independent post-deal groups using country/industry sales. Conservative hold at a tie for fourth. Fourteen Chromium checks cover thresholds, quote, stale reservation, save and non-control. CNA still lists the criteria. Earlier regimes, filing thresholds, market definition and substantive approval remain open. Source https://dof.gob.mx/nota_detalle.php?codigo=5392185&fecha=14/05/2015. Chile FNE horizontal screening from November 2012, with the revised source from June 2022. Fourteen Chromium conditions cover exact HHI and increment boundaries, non-control, save restore, and re-review of reserved funds. Country/industry sales proxy only; statutory notification and substantive analysis remain open.
- SPEC-136:  All-account mirrored merger journal validation when both journals remain available: exact BigInt debit/credit totals, account existence, safe integer values and opposite net flow including PPE, inventory, capital and liability. Fourteen actual helper fixture checks passed; ten browser assertions registered. Archived journal pairs, coordinated forgery, complete legal succession and formal CI remain open. Reject repeated accounts or offsetting debit/credit insertions in merger transfers. Validate the retained side after the other journal rolls out of the 10,000-entry window. Four additional Chromium conditions passed including actual postings, restoration and tamper rejection. An archived counterpart’s full contents remain unverified. Persist the original full posting as a separate succession receipt, cross-checked against either live journal after rollover. Five added Chromium conditions cover balanced account substitution, receipt and marker removal, receipt substitution and legacy save migration. After either original journal rolls over, keep its account posting separately in the corresponding firm archive. Six additional Chromium conditions cover both sides rolled over, a plan plus one archived posting changed together, missing or orphan archives, malformed records and old saves. A coordinated rewrite of the plan and both archives, and comprehensive legal succession remain open.
- SPEC-139: Partial brand carryover only: existing max brand recognition and dealer coverage by country, deduplicated historical brand names, source history preservation and save. Eight isolated actual helper assertions passed; four browser assertions added to live merger. No sales/brand cost-driven retain/integrate/retire decision, historical coefficients or formal acceptance. Formal CI pending.
- SPEC-146: Sourced annual historical GDP is visible in the world macro table. Monthly simulation calibration and full original scope remain open.
- SPEC-150: Opening game now creates 58 paid firms (including player) covering 31 initially active jurisdictions; existing rivals retained. Additional slots and plant size use historical PPP GDP, or calibrated population/income proxy for missing GDP, with provisional sector coefficients. Actual game JS with substitute DOM and JSON clone, no browser storage I/O: 3 normal month closes and save roundtrip passed, check/consolidation clean. Full browser CI, precise historical sector/technology mix, and strict proportional allocation remain unverified. OPEN_SCOPE retained.
- SPEC-151: Opening game now creates 58 paid firms (including player) covering 31 initially active jurisdictions; existing rivals retained. Additional slots and plant size use historical PPP GDP, or calibrated population/income proxy for missing GDP, with provisional sector coefficients. Actual game JS with substitute DOM and JSON clone, no browser storage I/O: 3 normal month closes and save roundtrip passed, check/consolidation clean. Full browser CI, precise historical sector/technology mix, and strict proportional allocation remain unverified. OPEN_SCOPE retained.
- SPEC-159: Monthly macro now uses booked investment, R&D, tax/grant, settled merchandise and confirmed cash equity payments. Industry and cumulative consumer prices affect demand; floating FX responds to trade, capital, rates and inflation. Currency union and peg rules preserved. Actual JS with substitute DOM targeted checks and one-month replay passed; browser CI and wider scope pending. No acceptance promotion.
- SPEC-161: Monthly macro now uses booked investment, R&D, tax/grant, settled merchandise and confirmed cash equity payments. Industry and cumulative consumer prices affect demand; floating FX responds to trade, capital, rates and inflation. Currency union and peg rules preserved. Actual JS with substitute DOM targeted checks and one-month replay passed; browser CI and wider scope pending. No acceptance promotion.

## Evidence grouping
- PASS evidence (partial or full TBD): 69 rows
- FAIL evidence: 19 rows
- No confirmed run: 81 rows
- RUNNING only/other unconfirmed: 5 rows

STEP 1 remains incomplete: verify actual UI operations and negative paths for each row, review candidate tests against full original scope, settle approved quantitative performance criteria, published SHA/HTML, and Figma if applicable. Do not promote any acceptance or merge.