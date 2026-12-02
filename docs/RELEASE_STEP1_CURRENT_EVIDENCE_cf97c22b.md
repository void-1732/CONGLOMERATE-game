# STEP 1 — current 174-row evidence refresh, 2026-12-02 JST

Development HEAD cf97c22be97621c5b4a82b28362ac50c9df59e7a; exact pinned independent audit [A] run https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46886596842. Existing development push [P] https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46886561735/job/143479184447 (completed step API status, raw log unavailable while job running). Same-tree PR merge 60a0881fd12d720ce986257c44174272caf9a80e; compare confirmed zero changed files. [D] https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46886572212/job/143479219634. [L] https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46886572160. [S] exact staged candidate 775aceaa19a9d2edc34610f57646d6d9467088c1, raw browser job https://github.com/void-1732/CONGLOMERATE-game/actions/runs/46888259557/job/143485063374. The staged code is NOT yet on the PR branch; it changes only explicit JSON import and adds a legacy test/fixture. Baseline long-run jobs were not cancelled.

## Current script evidence grouping (not semantic acceptance)
- allLinkedPass: 122
- mixed: 17
- noPass: 31
- unlinked: 4
- failed: 0
All 174 rows accounted for. STEP_PASS means a completed successful step of the observed development workflow; LOG_PASS means raw job output checked, not a claim of all linked requirement semantics. Exact current-SHA full formal acceptance remains incomplete. The four previously accepted direct requirements below were re-reviewed at the exact staged candidate; no canonical ledger status promoted before integration/final revalidation.

## Direct revalidation
- SPEC-001: foundation L18–19 and L72–78 assert forty unique market IDs and persistent market registry after events.
- SPEC-002: L42–48 asserts 155 unique city IDs, 3–5 per market, matching territory. Historical city selection remains separate.
- SPEC-030: foundation new-world UI difficulty omission; explicit easy/hard normalized to normal and equal capital, tampered difficulty rejected, legacy difficulty preserved. Actual Chromium staged foundation passed.
- SPEC-171: L20–42 checks 13/12/7/5/3 and exact named composite territories. No new acceptance threshold.
- Source row pointers for the above (staged file): 18: assert len(catalog) == 40; 19: assert len({market["id"] for market in catalog}) == 40; 20: assert Counter(market["region"] for market in catalog) == {; 36: assert composite_territories == {; 43: assert len(cities) == len(set(cities)) == 155; 45: assert 3 <= len(market["cities"]) <= 5; 72: stillForty:Object.keys(trial.worldExpansion.openMarkets).length===40; 77: "newTerritory": "JUR-IE", "unchanged": True, "stillForty": True,; 276: assert page.locator('[name="difficulty"]').count() == 0; 285: const unchanged = ['easy','hard'].every(difficulty => {; 290: forged.config.difficulty='easy';; 297: assert all(difficulty.values()), difficulty.
- SPEC-126 and 165: completed development steps, exact independent raw logs not yet available. Do not promote from completed script evidence alone. SPEC-168 strict v1 world/automatic rejection and explicit non-world v1 recovery pass at staged candidate; private actual save still not verified.

| SPEC | Scope | Existing criterion | Latest linked script evidence | Historical ledger | Semantic review |
|---|---|---|---|---|---|
| 001 | 世界40経済市場 | 市場40・ID一意 | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | ACCEPTED | Direct revalidation at staged SHA [S]; baseline raw foundation log pending |
| 002 | 各市場3〜5主要都市 | 全市場で3〜5・領域参照有効 | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | ACCEPTED | Direct revalidation at staged SHA [S]; baseline raw foundation log pending |
| 003 | 物流企業・港湾・鉄道投資 | 物流企業の投資で当該設備容量増加 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 004 | 金融・不動産・通信・農業を含む全産業 | 各産業で承認済みの投入・産出・資産を処理 | test_world_phase2l_services.py: STEP_PASS [P]; test_world_phase2_property_services.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 005 | 商品別需給・B2B・シェア | 商品別需給・契約・シェア一致、087適用 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 006 | 史実基準と経済・事件による歴史分岐 | 基準経路と分岐経路を固定入力で再現 | test_world_foundation.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 007 | 財政・金融・人口・投資・貿易マクロ | 各系列が国家別帳票へ反映 | test_world_phase8_competitive_bids.py: RUNNING [P]; test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 008 | 国内路線・国際港湾・空港・航路 | 国内網と国際網を経由できる | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 009 | 資源・電力・物流・建設を優先 | 優先産業の供給契約・基礎シナリオが成立 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 010 | 地域需給で市場価格変動 | 同商品で地域ごとの需給差が価格へ反映 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 011 | 物流企業の輸送・倉庫・港湾・配送契約 | 受託・保管・輸送・港湾運営を追跡 | test_world_phase2l_services.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 012 | 国家・年代別の官民混合インフラ | 官民負担と制度切替を別記録 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 013 | 副産物・償却・品質・エネルギー・環境 | 副産物・原価・償却・消費量を検算 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 014 | 外交・条約・関税・貿易金融・制裁・迂回 | 年代別規制と迂回処理、後発の簡略化を適用 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 015 | 契約・物流・海外展開・統合・危機対応AI | 各判断が権限・予算・合理的条件を守る | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 016 | 地域電力需給・送電・停電・燃料不足 | 燃料不足と送電制約で供給が変化 | test_world_phase6_power_contracts.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 017 | B2B数量・価格・期限・品質・期間交渉 | 5条件を注文締結時に固定 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 018 | 約150種類の商品 | 172の150件・分類一致 | test_world_phase2l_products.py: STEP_PASS [P]; test_world_phase2_property_services.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 019 | 国家別人口・平均賃金・失業率 | 国家値と市場集計を独立照合 | test_world_phase3_demand.py: STEP_PASS [P]; test_world_phase6_labor.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 020 | 景気循環・金融危機・供給危機・政策 | 危機発生と政策反応を再現 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 021 | プレイヤー銀行の預金・融資・株式・流動性 | 銀行業を操作し、預金元本・利益・現金を照合 | test_world_phase2l_bank.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 022 | 国・時代別技術伝播・模倣・特許満了、800技術維持 | 800 ID保持、年代・伝播・満了検査 | test_step9_1200_months.py: RUNNING 5 cases [L]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 023 | 史実・イベント連動の政策 | 効力月で有効政策を切替 | test_world_foundation.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 024 | 融資・補助金・共同事業・回収期間 | 費用・資金源・回収期間を照合 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 025 | 経営結果・競争に応じるAI | 実績差に応じて次回方針が変化 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 026 | 再建・清算・債権者配分・事業譲渡 | 再建と清算で債権・現金・資産を照合 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 027 | 貿易収支・金利・物価・資本移動が為替に反映 | レート変動と155の制度固定が両立 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147]; test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 028 | 商品別の数量在庫 | 数量・原価が商品と所在で一致 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 029 | 研究連動の設備更新・性能 | 研究と更新後設備能力の対応を検証 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 030 | 難易度補正なし | 開始資本・緊急価格などから難易度補正を除去 | test_world_foundation.py: STEP_PASS [P] | ACCEPTED | Direct revalidation at staged SHA [S]; baseline raw foundation log pending |
| 031 | 価格・品質・ブランド・納期・契約・信用で競争 | 条件差が対象商品の需要・約定に反映 | test_v031_demand_allocation.py: LOG_PASS same-tree PR merge [D]; test_world_phase3_market_b2b.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 032 | 設備・資材・労働・電力・燃料・保守の生産制約 | 各制約を個別に与えて生産上限を検証 | test_world_phase2l_products.py: STEP_PASS [P]; test_world_phase6_power_contracts.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 033 | 経路方針とAI最適化 | 指定方針内でAIが有効経路を選ぶ | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 034 | 多国籍子会社・JV・M&A・内部移転 | 別管轄法人、共同事業、対向仕訳を確認 | test_world_phase6_construction.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 035 | 都市の販売店・倉庫・ディーラー・容量 | 都市拠点別の販売・保管上限を検証 | test_world_phase2l_services.py: STEP_PASS [P]; test_world_phase5_map.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 036 | 有限埋蔵量と採掘による減少 | 既存の法人共通量を鉱床別にし、採掘と減少が一致 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 037 | 建設請負の資材・労働・設備調達 | 請負契約の投入・工程・原価照合 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 038 | モード別の数値輸送容量 | 共有区間の数値上限を超えない | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 039 | 投資・雇用・交通による都市成長 | 都市指標が変化し、102の固定配分は維持 | NO LINKED TEST | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 040 | 子会社・通貨・内部取引の連結財務 | 内部消去・換算・連結BS/PL/CF一致 | test_world_phase7_control.py: STEP_PASS [P]; test_step13_120_months.py: PENDING [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 041 | 埋蔵減少を採掘費・価格へ反映 | 埋蔵低下で承認済み係数どおりに変動 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 042 | 数量・料金・納期の基本輸送契約 | 三条件を保存し、基本違約金を徴収しない | test_world_phase2l_services.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 043 | 都市需要配分の初期案、102優先 | 国家総量と固定都市配分が一致 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 044 | 銀行の預金・資本・流動性・産業集中 | 集中度と資本・流動性の制約を検証 | test_world_phase2l_bank.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 045 | 収益性・回収期間による設備投資 | 採算・回収期間が投資判断に反映 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 046 | 史実と企業探鉱による資源発見 | 既知・未発見・探鉱発見を区別 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 047 | 有限設備寿命と性能低下 | 経年で性能低下し更新で回復 | test_world_phase2d.py: STEP_PASS [P]; test_world_phase2l_products.py: STEP_PASS [P]; test_world_phase6_power_contracts.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 048 | 容量超過による混雑・待機・遅延 | 超過分が待機し到着見込みに反映 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 049 | 未納記録・解除・基本違約金なし | 未納分のみ解除・返金、違約金なし | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 050 | 階層型・差分計算と整合性検証 | 集約の有無で残高・所有権が一致 | test_step9_1200_months.py: RUNNING 5 cases [L]; test_step13_120_months.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 051 | 最低資本を満たす新規参入 | 基準未満を拒否し、到達時に参入可能 | test_step10_37_pages.py: PENDING [P]; test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 052 | 原価＋目標利益率の提示価格 | 標準原価と目標率から再計算可能 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 053 | 国際輸送遅延は距離＋混雑 | 距離と混雑を独立に変え遅延を検証 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 054 | 銀行の融資損失は資本減少 | 貸倒で銀行の資産・自己資本が減少 | test_world_phase2l_bank.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 055 | 時代別の産業・技術・需要構造 | 1900年と後年の解禁・需要構造が変化 | test_world_phase3_demand.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 056 | 株数・持分・議決権・配当・支配 | 名簿、議決権、配当、支配の照合 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 057 | 在庫が販売上限、売残りを保持 | 販売・引当が可用在庫以下、残量一致 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 058 | 史実の年代別貿易制限 | 効力前後で経路・出荷可否を検証 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 059 | 建設会社への発注でインフラ増設 | 請負の竣工後にだけ容量増加 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 060 | 清算法人の操業停止と資産清算 | 停止後の生産ゼロ、清算残高一致 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 061 | 内部移転価格は地域市場価格基準 | 地域価格を参照し、連結で内部利益消去 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 062 | 国・時代別の産業政策 | 国家・年代の組ごとに政策反映 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 063 | 費用は距離×換算数量が基本 | 157の式で距離・負荷に比例 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 064 | 年代・国別の自然な技術伝播 | ライセンスなしで許容された伝播が成立 | NO LINKED TEST | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 065 | 四半期の市場シェア更新 | 月次実績から四半期だけ更新 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 066 | 給与は国家平均賃金×従業員数が基準 | 勤務地の国家賃金と人数を参照 | test_world_phase6_labor.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 067 | 標準原価を原材料市場価格で補正 | 材料価格ショックが該当商品の原価へ反映 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 068 | 仕入先は運賃込み最小到着原価 | 安価な遠方と近隣を総費用で比較 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 069 | 混雑を契機に容量投資、162で順位 | 混雑の有無と採算順位を別に検証 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 070 | 国家別GDP・物価・失業・金利・貿易収支表示 | 5指標を国家選択から照合 | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 071 | 時代・歴史を反映した固定ブランド基礎値 | 初期係数と後天的変動を別記録 | NO LINKED TEST | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 072 | 不良品の検査・修理・再加工・廃棄 | 不良ロットごとの数量・費用・処置を照合 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 073 | 倉庫別の容量・費用・立地・転送・不足 | 容量満杯と転送時の所在・原価を検査 | test_world_phase2l_services.py: STEP_PASS [P]; test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 074 | B2B即時または30/60/90日 | 4条件を選べ、契約期限が一致 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 075 | 国家マクロの月次履歴・チャート | 国家系列が月ごとに再読込できる | test_world_phase9_replay.py: PENDING [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 076 | 土地所有権に基づく鉱物開発権 | 権利のない採掘を防ぎ、譲渡を追跡 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 077 | 開発・投資で都市地価変動 | 投資が該当都市の地価へ反映 | NO LINKED TEST | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 078 | 電力不足時に生活・病院・基幹産業優先 | 供給不足下で優先順を検証 | test_world_phase6_power_contracts.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 079 | 輸入先国家ごとに一律関税 | 同一国家は同一率、複合市場内の別管轄を区別 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 080 | 経営者が配当額・有無を決定 | 無配・配当決議・実払を分離 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 081 | 採掘は施設・埋蔵・費用・労働で制約 | 制約ごとの上限と在庫増分を照合 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 082 | 国家・年代別法人税 | 一律15%を制度表参照へ変更 | test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 083 | 出荷元減少・到着先増加 | 出荷・輸送中・到着で数量保存 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 084 | 増資で資金と発行済株式数増加 | 増資後の現金、株数、希薄化が一致 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 085 | 技術普及に応じて新旧産業需要が推移 | 普及率に応じ産業別の総需要が変化 | test_world_phase3_demand.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 086 | 月次の元利均等または指定額返済 | 元金・利息・未払い残を個別検算 | test_world_phase2l_bank.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 087 | 商品間の代替禁止 | 欠品Aが商品Bへ流れない | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 088 | 契約時の固定工期 | 確定工期と竣工・能力付与の月が一致 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 089 | 希望販売価格は四半期更新 | 期中に希望価格が自動更新されない | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 090 | インフラ維持費は施設規模比例 | 同一条件で規模比例の固定費 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 091 | 通常調達は負債か増資を選択 | 両入口を維持し、117の買付資金と分離 | test_world_phase2l_bank.py: STEP_PASS [P]; test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 092 | B2Bを注文ごとに在庫から販売 | 注文・ロット・検収が対応 | test_world_phase2l_services.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 093 | 資源は地域の集積拠点・倉庫を経由 | 出荷先と積替え倉庫を追跡 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 094 | 原料・電力・労働不足で自動停止 | それぞれの不足で対象施設が停止 | test_world_phase2l_products.py: STEP_PASS [P]; test_world_phase6_power_contracts.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 095 | 不況AIは費用・生産・雇用・投資を縮小 | 危機入力で4項目の優先が変化 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 096 | プレイヤー補充は手動 | 月次だけでは新規補充注文が生成されない | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 097 | 国家・年代別の歴史的需要基準 | 基準を国・年代・商品で参照 | test_world_phase3_demand.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 098 | 物流容量は受付先着 | 同一区間の先行便が先に容量を取る | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 099 | 国際取引は売り手本国通貨が原則 | 売り手・買い手の異通貨仕訳と契約通貨を照合 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 100 | 子会社現預金独立、親子資金移動は配当 | 自由プールなし、配当決済を対向照合 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 101 | AIは在庫基準未満で発注 | 閾値前後と輸送中を含む発注量を検証 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 102 | 国家需要を都市に固定比率で配分 | 比率総和・整数配賦・需要総量一致 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 103 | B2B在庫不足時は注文先着 | 比例按分を先着の期待値に変更 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 104 | 掛期限は受注日＋30/60/90日 | 受注日の違いと月またぎを検証 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 105 | 固定月次順序 | 段階順と巻戻し、締め後仕訳ゼロ | test_step9_1200_months.py: RUNNING 5 cases [L]; test_step13_120_months.py: PENDING [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 106 | 商品登場は年代と企業研究に連動 | 年代・研究の片方だけでは商品解禁なし | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 107 | 在庫内部分受注、残りは不成立 | 注文50・在庫30で成立30、不成立20 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 108 | 輸送中は納品まで売り手所有 | 出荷・支払が所有移転を起こさない | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 109 | 暦日計算、該当月末決済 | 1900年の月末・年またぎ、原期限保持 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 110 | 参入・退出・上限・小規模集約 | 営業数と履歴数を分け、集約前後で帳簿一致 | test_step9_1200_months.py: RUNNING 5 cases [L] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 111 | 規模・価格・収益・技術・シェア・垂直統合で買収評価 | 評価各項目と候補順位を再現 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 112 | 敵対時に市場買付・公開買付 | 市場約定と公開応募を別々に検証 | test_world_phase8_competitive_bids.py: RUNNING [P]; test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 113 | 友好先・自己株・価格交渉・年代別防衛 | 許容される防衛手段・資金を検証 | test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 114 | 子会社維持か吸収合併か戦略判定 | 条件・採算差で維持と合併へ分岐 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 115 | 国・年代・業種・市場集中による規制 | 制度・集中度境界で承認可否が変化 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 116 | 純資産・利益・市場評価・相乗効果で価格 | 評価内訳と提示額を照合 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 117 | 買い手現預金で株式買付 | 借入・増資・相殺を株式買付資金に使わない | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 118 | 国家・年代別の少数株主保護 | 適用制度、対価、通知・承認条件を照合 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 119 | 全資産・負債・株式・契約承継と監査 | 全承継明細、失敗時の全取消 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 120 | 大企業中心の四半期評価と連続買収制限 | 四半期だけ検討し、再買収間隔を検証 | test_world_phase7_control.py: STEP_PASS [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 121 | 保有比率による段階判定 | 参加・支配・完全子会社を区別 | test_world_phase7_control.py: STEP_PASS [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 122 | 競合買収は最高提示価格優先 | 複数の有効提案を通貨換算して順位判定 | test_world_phase8_competitive_bids.py: RUNNING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 123 | 先に全資産を承継、整理は後段 | 合併直後の資産全件と後日の処分を照合 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 124 | 参入抑制・採算M&A・計算集約 | 履歴数で参入を塞がず、採算理由を保持 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 125 | 為替・投資規制・競争法・法人制度による国際M&A | 国・通貨・案件条件ごとの適格性を検査 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 126 | 30/70/100基準 | 各閾値の直前・一致・超過を検証 | test_world_phase7_control.py: STEP_PASS [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | ACCEPTED | NOT FORMALLY REVIEWED at final SHA |
| 127 | 株主別の必要プレミアム | 異なる売却条件で成立株数が変化 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 128 | 提案時予約、取得時決済、失敗時解放 | 二重予約なし、失敗時に利用可能額が戻る | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 129 | 少数株主に存続企業株式を交付 | 交付数・旧株消滅・名簿を照合 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 130 | 国際M&Aは買い手本国通貨 | 支払通貨・換算・売り手受取を記録 | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 131 | 他社株式の一括移管・合算・監査・取消 | 既存同銘柄と合算し、監査失敗で取消 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 132 | 循環持株を保持し支配を一元判定 | 循環名簿保持、重複支配・二重連結防止 | test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 133 | 消滅法人は通常一覧から除外し履歴参照 | 通常一覧に出ず、旧IDの履歴を開ける | test_world_phase8_competitive_bids.py: RUNNING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 134 | 株主固有IDと売買・増資・合併後監査 | 同一発行体・株主の重複なし | test_world_phase7_control.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 135 | 企業価値による交換比率、希薄化・端数検証 | 価値比率と交付後株数・端数が一致 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 136 | 契約・借入・債権債務の承継 | 未履行契約の相手・期限・残高を追跡 | test_world_phase7_control.py: STEP_PASS [P]; test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 137 | 合併自己株は保持、議決権除外 | 合併で生じた自己株が名簿と無議決権に反映 | test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 138 | 全従業員を一旦承継し段階再編 | 合併直後の人数保存、再編は別イベント | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 139 | 実績・ブランド力・維持費でブランド判断 | 維持・統合・廃止理由を保存 | test_world_phase8_competitive_bids.py: RUNNING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 140 | M&A前後監査と原子的取消 | 各処理点の故障注入で状態を復元 | test_world_phase7_control.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 141 | 国家ID・都市所属履歴・歴史分岐 | 都市IDを維持し、過去所属を再現 | test_world_foundation.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 142 | 首都・人口・経済規模を都市選定で優先 | 候補ごとの採用基準・出典を確認 | test_world_foundation.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 143 | 商品・技術世代別レシピと副産物 | 版・原料・設備・副産物を照合 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 144 | 国内都市間と国際航路の階層網 | 国内区間と国際区間を接続・別計上 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 145 | 家計需要と企業材料需要を分離・統合 | 区分別需要の合計が商品市場と一致 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 146 | GDP・人口・賃金などの固定初期基準 | 初期値固定、国家内訳と市場集計を検算 | test_world_foundation.py: STEP_PASS [P]; test_world_phase3_demand.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 147 | 分類別の数量単位 | 単位・刻み・換算の異常を拒否 | test_world_phase2l_products.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 148 | モード別の実路線距離 | 同一発着点でもモード別距離を参照 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 149 | 重量・容積換算負荷で容量制約 | 重量・容積どちらの制約も検出 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 150 | 初期AI企業数は国家GDP・産業規模に比例 | 基準値から企業数・端数配分を再現 | test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 151 | 初期施設・能力はGDP・産業・技術に連動 | 同時代の施設数・能力・技術参照を検証 | test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 152 | 初期価格は商品基準＋物価・輸送・需給 | 各補正を変え初期価格を照合 | test_world_phase3_market_b2b.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 153 | 史実参考の既知・未発見鉱床と探鉱 | 既知鉱床と探鉱で初めて開発可能な鉱床を区別 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 154 | 史実参考の初期物流と建設による拡張 | 開通当初と増設竣工の前後を検証 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082]; test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 155 | 現代通貨・制度原則固定、レート変動 | 歴史イベントでも制度を自動切替せずレートは変動 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 156 | GDP・所得・価格から初期消費需要 | 入力別に初期商品需要が再現可能 | test_world_phase3_demand.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 157 | 負荷×モード単価×路線距離の運賃 | 各因子と丸め、区間合計を検証 | test_world_catalog_integrity.py: LOG_PASS [A:143479308147] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 158 | 枯渇停止と周辺探鉱 | ゼロ埋蔵時に停止し別鉱床探鉱可 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 159 | 投資・技術・内外需・政策で産業成長 | 各要因の効果を固定入力で検証 | test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 160 | 所有権保全と所属・税制・規制更新 | 変遷前後の法人・施設・株主・契約を照合 | test_world_foundation.py: STEP_PASS [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 161 | 月次需要は所得・GDP・物価に連動 | 各指標の変化が品目別需要に反映 | test_world_phase3_demand.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | OPEN_SCOPE | NOT FORMALLY REVIEWED at final SHA |
| 162 | 物流投資は建設費・運賃収入・維持費で採算優先 | 混雑度とは別に採算順を検証 | test_world_phase6_construction.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 163 | 探鉱投資で発見確率・調査精度向上 | 投資額に対し承認済み確率・精度が単調増加 | test_world_phase6_exploration.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 164 | 国家貿易統計は輸出・輸入総額 | 国家総額と明細一致、内部取引・返送の二重計上なし | test_world_phase8_competitive_bids.py: RUNNING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 165 | 労働不足時の採用先着順 | 限定人員を先行求人が取得 | test_world_phase6_labor.py: STEP_PASS [P] | ACCEPTED | NOT FORMALLY REVIEWED at final SHA |
| 166 | 独立・統一・国家成立で市場開放 | 効力前を制限し、当日以降に開放 | test_world_foundation.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 167 | 国・都市選択と港湾・鉄道・国際航路地図 | オフラインで各レイヤーと選択連動 | test_world_phase5_map.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 168 | 旧移行不要、新規ゲーム開始 | 新形式は復元、旧形式を自動移行しない | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 169 | 納品時売上、期限と実入金を別管理 | 部分納品・先払い・後払いで売上と現金を分離 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 170 | 全領域の統合・長期・保存・性能監査 | 長期経済・物流・株式・歴史・オフラインを通す | test_step9_1200_months.py: RUNNING 5 cases [L]; test_step13_120_months.py: PENDING [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 171 | 地域内訳13/12/7/5/3・複合4市場 | 添付の構成と40市場を照合 | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | ACCEPTED | Direct revalidation at staged SHA [S]; baseline raw foundation log pending |
| 172 | 150品目、30/45/30/30/15 | 分類件数・対応先・重複を検査 | test_world_phase2l_products.py: STEP_PASS [P]; test_world_phase2_property_services.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P]; test_world_foundation.py: STEP_PASS [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 173 | 納品前期限の前払・前受と未納返金 | 前払→一部納品→残額返金、再処理でも一度だけ計上 | audit_world_freight_coverage.py: LOG_PASS [A:143479308082] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |
| 174 | 1900年開始と歴史基準の初期状態 | 開始1900年1月、史実基準・推計・候補を識別 | test_world_foundation.py: STEP_PASS [P]; test_world_phase9_replay.py: PENDING [P] | CANDIDATE_EVIDENCE | NOT FORMALLY REVIEWED at final SHA |

No STEP 2. Scope gaps in prior scope-review document remain open, especially SPEC-039/064/071/077 and other 51 historical OPEN_SCOPE items. Existing performance numerical limits remain unapproved. New candidate needs full revalidation after integration.
