# STEP 1 — requirement-specific evidence and remaining scope review

Pinned development SHA: ee85e2a835804fff4d8f3ae017eb4fba889ce32a. Prior matrix: 0481b87f25d67d6baafa4509e19a29235dc3a24f.
This is an individually authored gap review for all 174 requirements, based on confirmed design criteria, the ledger, actual CI logs, current source inspection and selected extracted existing JS test blocks executed with a substitute DOM. It is not a completed semantic acceptance audit; no rows promoted. Where a gap says 'need' or 'candidate', it means the retrieved evidence has not yet established the full criterion, not necessarily an absent implementation. Do not infer proof from a script filename or an unrelated PASS. Existing 174 criteria remain unchanged.

| ID | Requirement | Current evidence / specific remaining proof |
|---|---|---|
| 001 | 世界40経済市場 | foundation L18-19,72-78 directly checks forty unique and persistent IDs; review expanded-world replay and final pinned run. |
| 002 | 各市場3〜5主要都市 | foundation L43-48 directly checks 155 distinct city IDs, 3–5 per market and same-market territory; keep historical city selection separate. |
| 003 | 物流企業・港湾・鉄道投資 | Freight audit tests routes, not necessarily actual logistics-company capex increasing port and rail capacity; link construction completion receipts. |
| 004 | 金融・不動産・通信・農業を含む全産業 | Eight service pathways and S12/S14 pass; cross-check all original industries against actual input/output and asset ledgers, not service-category labels. |
| 005 | 商品別需給・B2B・シェア | Demand quote and B2B settlement are distinct tests; prove market share calculation and no cross-product substitution in the same trade cycle. |
| 006 | 史実基準と経済・事件による歴史分岐 | Historical event replay checks specified transitions, not economic endogenous branching; isolate baseline and alternative path. |
| 007 | 財政・金融・人口・投資・貿易マクロ | Phase9 core macro inputs checks 16 fields; verify national fiscal, population, employment, financial and investment output and full series. |
| 008 | 国内路線・国際港湾・空港・航路 | International and domestic routes need end-to-end multi-leg capacity and title evidence; freight audit failure is synthetic migration related. |
| 009 | 資源・電力・物流・建設を優先 | Construction and grid tests are candidates; define scenario where priority sectors provide actual inputs for downstream industries. |
| 010 | 地域需給で市場価格変動 | Demand quote tests wealth, industry and CPI; vary regional supply independently to prove market price response. |
| 011 | 物流企業の輸送・倉庫・港湾・配送契約 | Service test L57–103 checks warehouse and freight custody, payment, capacity; add distinct port operation and delivery contracts. |
| 012 | 国家・年代別の官民混合インフラ | Public/private power diagnostics prove selected allocation; require country-era infrastructure policy and separate public/private funding receipts. |
| 013 | 副産物・償却・品質・エネルギー・環境 | Product tests cost/power/input consumption; require byproduct, depreciation, quality and environmental effects independently. |
| 014 | 外交・条約・関税・貿易金融・制裁・迂回 | Credit/freight tests cannot establish diplomacy, treaties, sanctions and permitted reroute; identify country/date cases and agreed simplifications. |
| 015 | 契約・物流・海外展開・統合・危機対応AI | AI purchase, investment and merger examples exist; need all delegated authority, budgets and crisis-response paths. |
| 016 | 地域電力需給・送電・停電・燃料不足 | Power core public/private commitments and fuel checks pass; still real shortage, outage and grid distribution UI proof. |
| 017 | B2B数量・価格・期限・品質・期間交渉 | B2B L59–85 fixes quantity and price, delivery; verify quality and term negotiation, exact deadlines and persistence. |
| 018 | 約150種類の商品 | Catalog 150 counts proven; actual execution per item and all service paths needed, candidate status not historical calibration. |
| 019 | 国家別人口・平均賃金・失業率 | Verify national population, wage, unemployment data and composite market aggregation rather than market proxy. |
| 020 | 景気循環・金融危機・供給危機・政策 | Regulatory/AI tests not sufficient for macro crisis triggers and central bank/fiscal response; establish reproducible scenario. |
| 021 | プレイヤー銀行の預金・融資・株式・流動性 | Regional banking CI pass, 205 bank-limit engine flags pass; add player bank equity/loan/deposit/liquidity UI and constrained bankruptcy. |
| 022 | 国・時代別技術伝播・模倣・特許満了、800技術維持 | 800 IDs directly checked; country-era diffusion, imitation and patent expiry need separate chronological cases. |
| 023 | 史実・イベント連動の政策 | Foundation historical event effectiveness proves opening transitions, not all fiscal/monetary policies. |
| 024 | 融資・補助金・共同事業・回収期間 | Infrastructure succession tests funding receipts; require subsidy, JV, return period, rejected funding and no double counting. |
| 025 | 経営結果・競争に応じるAI | Strategic retention diagnostics cover specific merger choice; need operating policy reaction to past performance and competition. |
| 026 | 再建・清算・債権者配分・事業譲渡 | Phase7 cash liquidation flags pass; require creditor priority, restructuring, full transfer and recovery balances. |
| 027 | 貿易収支・金利・物価・資本移動が為替に反映 | Phase9 macro core demonstrates trade/capital/rate/inflation direction and pegs; full world browser and macro calibration remain. |
| 028 | 商品別の数量在庫 | Product test consumes quantities/cost per item; prove location-level physical stock and in-transit reconciliation across all classes. |
| 029 | 研究連動の設備更新・性能 | Product test installed tool transfers book basis and gates output; compare actual upgrade capacity/performance before/after. |
| 030 | 難易度補正なし | Foundation L218–241 directly checks no difficulty selector, capital normalization, rejected tamper and legacy distinction. |
| 031 | 価格・品質・ブランド・納期・契約・信用で競争 | Price/dealer response and real B2B settlement pass; quality, brand, delivery, contract and credit sensitivity individually missing. |
| 032 | 設備・資材・労働・電力・燃料・保守の生産制約 | Recipe power/equipment/year inputs tested; need labor, maintenance, fuel and capacity constraints separately in actual month. |
| 033 | 経路方針とAI最適化 | AI route choice must honor player's route policy and compare allowed path total cost, not merely route existence. |
| 034 | 多国籍子会社・JV・M&A・内部移転 | Foreign capital conversion 9 core flags pass; JV legal structure, asset/contract transfers and foreign-control cases remain. |
| 035 | 都市の販売店・倉庫・ディーラー・容量 | Warehouse service capacity pass; map and retail/dealer capacity in multiple cities still needs browser operation. |
| 036 | 有限埋蔵量と採掘による減少 | Finite depletion audit candidate; test reserve conservation across deposits and multiple firms over time, not just national total. |
| 037 | 建設請負の資材・労働・設備調達 | Construction tests receipts and transfers; prove each material/labor/equipment constraint and milestone costs. |
| 038 | モード別の数値輸送容量 | Freight audit covers finite load; independently verify rail/road/sea/air and shared capacity simultaneous orders. |
| 039 | 投資・雇用・交通による都市成長 | No linked test; establish investment, employment and transport shocks with city growth while demand shares stay fixed. |
| 040 | 子会社・通貨・内部取引の連結財務 | Founding and acquisition accounting core pass; require all internal trade, FX, NCI, BS/PL/CF and actual consolidated UI. |
| 041 | 埋蔵減少を採掘費・価格へ反映 | Depletion cost curve must reconcile reserve changes, unit extraction cost and market price sensitivity. |
| 042 | 数量・料金・納期の基本輸送契約 | Warehouse/freight service tests show settlement and charges; check basic contract has no unauthorized penalty and all 3 terms. |
| 043 | 都市需要配分の初期案、102優先 | Demand test L26–35,100–102 directly tests fixed integer shares and conservation; confirm country vs composite scope. |
| 044 | 銀行の預金・資本・流動性・産業集中 | Bank-limit flags cover jurisdiction exposures; deposit reserves, concentration and own capital/liquidity stress need actual bank scenarios. |
| 045 | 収益性・回収期間による設備投資 | Construction profitability diagnostics and public power investment; verify capex threshold, payback and alternate nonprofitable option. |
| 046 | 史実と企業探鉱による資源発見 | Exploration candidate; verify historical known/unknown deposits and firm discovery with actual paid action and dates. |
| 047 | 有限設備寿命と性能低下 | Power/production tests cover some asset wear; demonstrate useful life, depreciation and replacement restoring performance across asset types. |
| 048 | 容量超過による混雑・待機・遅延 | Freight and construction capacity receipts; create concurrent shipments above shared limit and prove waiting and ETA. |
| 049 | 未納記録・解除・基本違約金なし | Refund evidence exists; demonstrate contract cancellation of only undelivered amount with zero basic penalty. |
| 050 | 階層型・差分計算と整合性検証 | Long-run accounting passes four legacy scenarios; compare indexed/aggregated and unaggregated balances, not merely endurance. |
| 051 | 最低資本を満たす新規参入 | Foreign founding 9 flags include insufficient capital rejection; verify all industry minima and relevant country-year restrictions. |
| 052 | 原価＋目標利益率の提示価格 | B2B price rises with inflation; reconcile explicit standard cost and target markup, rounding, transport inclusion. |
| 053 | 国際輸送遅延は距離＋混雑 | Freight distance and dated contract tests; isolate congestion and distance shocks against calculated arrival times. |
| 054 | 銀行の融資損失は資本減少 | Bank-loan impairment code candidate; verify principal loss, provision reversal, bank equity reduction and recovery. |
| 055 | 時代別の産業・技術・需要構造 | Consumer availability test covers one late item; require full industry and technology demand changes by era. |
| 056 | 株数・持分・議決権・配当・支配 | Share registry core checks exact lots, votes and transfer; dividend monthly and all ownership events still need live browser. |
| 057 | 在庫が販売上限、売残りを保持 | B2B sale delivery and real buyer stock pass; vary shortages and leftover seller inventory explicitly. |
| 058 | 史実の年代別貿易制限 | Catalog test covers route and era rules; verify actual historical trade-restriction source and blocked dispatch for relevant countries. |
| 059 | 建設会社への発注でインフラ増設 | Construction contracts need before/after commissioning capacity and no premature asset; not proven by succession alone. |
| 060 | 清算法人の操業停止と資産清算 | Cash liquidation core case passed; assert closed firm zero production and complete residual assets and liability settlement. |
| 061 | 内部移転価格は地域市場価格基準 | Domestic regional quote passes; internal transfer pricing and elimination at external resale require linked actual ledger case. |
| 062 | 国・時代別の産業政策 | Need dated country industrial policies with effect on investment/industry and rejection when outside period. |
| 063 | 費用は距離×換算数量が基本 | Freight fee formula in services/catalog tests; separate distance, quantity and unit conversion boundary across modes. |
| 064 | 年代・国別の自然な技術伝播 | No candidate; test diffusion without license for eligible age/country and blocked unauthorized transfer. |
| 065 | 四半期の市場シェア更新 | Demand file is quote-oriented; need monthly share history and exact quarter boundary with no intervening auto update. |
| 066 | 給与は国家平均賃金×従業員数が基準 | Labor-capacity test candidate; assert payroll using local national wage × actual employee count including partial periods. |
| 067 | 標準原価を原材料市場価格で補正 | Recipe input book-cost test; change regional raw-material market price and verify new standard costs, retain existing booked cost. |
| 068 | 仕入先は運賃込み最小到着原価 | B2B single procurement path pass; compare two valid suppliers with total landed cost and transport delays. |
| 069 | 混雑を契機に容量投資、162で順位 | Construction capacity and investment candidate; demonstrate congestion triggers review but profit ranks projects. |
| 070 | 国家別GDP・物価・失業・金利・貿易収支表示 | Foundation GDP table and macro core flow; verify all five national indicators and source labels in UI. |
| 071 | 時代・歴史を反映した固定ブランド基礎値 | No candidate; record brand initial baseline by country/era and independent reputation dynamics. |
| 072 | 不良品の検査・修理・再加工・廃棄 | Product output tests do not establish defects; create rejected quality lot, rework, repair, disposal and quantity/cost proof. |
| 073 | 倉庫別の容量・費用・立地・転送・不足 | Service L59–103 confirms damaged/full/hazard restrictions, custody and settlement; transfer and capacity of distinct warehouses remain. |
| 074 | B2B即時または30/60/90日 | Calendar freight tests precede failure; explicitly inspect four payment options and contract UI/receipt for each. |
| 075 | 国家マクロの月次履歴・チャート | Phase9 core macro frames and tamper pass; require complete monthly series and real chart display/reload. |
| 076 | 土地所有権に基づく鉱物開発権 | Exploration title test candidate; show denial without land right, transfer and new owner's extraction rights. |
| 077 | 開発・投資で都市地価変動 | No candidate; isolate city land price response to investment, demand and location, keep population fixed. |
| 078 | 電力不足時に生活・病院・基幹産業優先 | Power commitments core passes; actual hospital/household/critical industry priorities and deficit distribution require browser. |
| 079 | 輸入先国家ごとに一律関税 | Catalog CI pass; verify uniform importer-jurisdiction duty regardless origin/product except approved rules, composite market distinction. |
| 080 | 経営者が配当額・有無を決定 | Dividend test pending browser; demonstrate player chooses zero and nonzero, resolution vs payment and independent cash. |
| 081 | 採掘は施設・埋蔵・費用・労働で制約 | Exploration/production candidate; separately constrain deposit, facility, workers and operating cash. |
| 082 | 国家・年代別法人税 | 137 engine tax flags pass for targeted countries/years; full 46 jurisdiction coverage and rate sources/other tax classes remain OPEN_SCOPE. |
| 083 | 出荷元減少・到着先増加 | Freight partial delivery evidence before failure; prove stock, in-transit and recipient conservation through all route modes. |
| 084 | 増資で資金と発行済株式数増加 | Integer registry core tests issuance and dilution; verify cash and equity ledger across authorized issuance UI. |
| 085 | 技術普及に応じて新旧産業需要が推移 | Demand quote tests era, not diffusion share; require technology adoption changing old/new sector demand. |
| 086 | 月次の元利均等または指定額返済 | External loan monthly repayment UI block not rerun; banking core limit evidence does not prove principal/interest schedule. |
| 087 | 商品間の代替禁止 | Product recipe identity and quantity tests; explicit zero-stock A/no substitute B across consumer and B2B allocation. |
| 088 | 契約時の固定工期 | Construction candidate; freeze duration at contract signature, prove actual month completion and delayed prerequisites. |
| 089 | 希望販売価格は四半期更新 | B2B quote result is monthly; verify desired offer price unchanged until quarterly update. |
| 090 | インフラ維持費は施設規模比例 | Construction asset depreciation evidence not equal maintenance expense; compare two sizes with same unit maintenance. |
| 091 | 通常調達は負債か増資を選択 | Bank/issuance core checks separate acquisition funding restrictions; verify normal operations choose debt/equity without restricted cash leakage. |
| 092 | B2Bを注文ごとに在庫から販売 | Service and B2B actual settlement; match order ID, lot cost, delivery acceptance and refund. |
| 093 | 資源は地域の集積拠点・倉庫を経由 | Construction route/depot tests; prove mandatory regional collection warehouse and physical transfer/title. |
| 094 | 原料・電力・労働不足で自動停止 | Product power/equipment checks; independently withhold raw material, power, labor and verify stopping/no phantom revenue. |
| 095 | 不況AIは費用・生産・雇用・投資を縮小 | AI strategy candidate; inject downturn, compare costs, production, employment and capex in same firm. |
| 096 | プレイヤー補充は手動 | B2B AI orders explicitly enabled; require player no automatic replenishment under month close, even with shortage. |
| 097 | 国家・年代別の歴史的需要基準 | Demand quote era and wealth checks use provisional data; country-era-product historical basis and source coverage unapproved. |
| 098 | 物流容量は受付先着 | Freight audit FIFO cases candidate; show same shared segment queues ordered by acceptance and no later overtaking. |
| 099 | 国際取引は売り手本国通貨が原則 | Credit/freight multi-currency settlement passes some cases; verify seller currency rule for every international contract exception. |
| 100 | 子会社現預金独立、親子資金移動は配当 | Dividend core/browser pending; verify parent cannot freely pool subsidiary cash and actual authorized transfer counterpart. |
| 101 | AIは在庫基準未満で発注 | B2B L47–65 detects planned deficit and no duplicate; inspect available/inbound threshold just below/equal/above. |
| 102 | 国家需要を都市に固定比率で配分 | Demand test fixed sum 10000, conserved integer quantity, tiny allocation 3,2,1,1; specific candidate proof, full final audit pending. |
| 103 | B2B在庫不足時は注文先着 | B2B sample one approved order; require competing orders and first-come residual stock (not proportional). |
| 104 | 掛期限は受注日＋30/60/90日 | Freight credit calendar prior pass; verify accepted date and 30/60/90-day exact deadline across calendar boundaries. |
| 105 | 固定月次順序 | runMonth fixed step sequence reviewed, Phase9 deterministic replay pass; inject failures at each required stage, verify rollback and post-close no duplication. |
| 106 | 商品登場は年代と企業研究に連動 | Recipe test L43–47 explicitly verifies date and research gates; UI selection and all product release pathways remain. |
| 107 | 在庫内部分受注、残りは不成立 | One B2B 4-unit order delivered; need 50 requested, 30 available and 20 rejected fixture or equivalent exact partial case. |
| 108 | 輸送中は納品まで売り手所有 | Freight audit title and delivery cases passed before migration fail; preserve seller title during partial prepaid and reroute. |
| 109 | 暦日計算、該当月末決済 | Calendar and leap-year credit log passed; link exact date/settlement assertions to 1900 non-leap and year crossing. |
| 110 | 参入・退出・上限・小規模集約 | Four legacy long runs reach 60 firms; expanded world firm cap, entry/exit and aggregation ledger preservation unproven. |
| 111 | 規模・価格・収益・技術・シェア・垂直統合で買収評価 | Phase8 strategic score helper candidate; require all six score components and reproducible target ranking. |
| 112 | 敵対時に市場買付・公開買付 | Phase8 staged acquisition 8 engine flags pass; distinct public tender process still OPEN_SCOPE. |
| 113 | 友好先・自己株・価格交渉・年代別防衛 | Integer registry buyback flags pass; use as defense, friendly bidder, price bargaining and legal date restrictions separate. |
| 114 | 子会社維持か吸収合併か戦略判定 | Strategic retention 11 engine flags pass; broaden across industries and acquisition/merger decisions with actual UI. |
| 115 | 国・年代・業種・市場集中による規制 | 144 targeted competition flags pass in engine; full countries, historical rules, cross-border law and source validation still OPEN_SCOPE. |
| 116 | 純資産・利益・市場評価・相乗効果で価格 | Strategic score and minority plan candidate; prove net assets, earnings, market price and synergy individually influence offer. |
| 117 | 買い手現預金で株式買付 | Funding/deposit core 16 flags pass and cash liquidation; actual related-party/loan repayment UI and provenance coverage remain. |
| 118 | 国家・年代別の少数株主保護 | Minority exchange 22 engine flags pass; limited Japanese direct-parent case, other jurisdiction and approval/notification rules open. |
| 119 | 全資産・負債・株式・契約承継と監査 | Merger journal and successive assets candidate; asset/contract/loan/share completeness plus injected rollback all stages. |
| 120 | 大企業中心の四半期評価と連続買収制限 | Cash liquidation core quarterly flag pass; large-company qualification, cooldown and repeat acquisition control across AI firms. |
| 121 | 保有比率による段階判定 | Paid threshold and staged 8 flags pass; keep exact 30/70/100 rights, dates and accounting in full browser. |
| 122 | 競合買収は最高提示価格優先 | Existing competitive bid selection test candidate; verify same currency conversion basis, invalid high bid rejected, tie policy. |
| 123 | 先に全資産を承継、整理は後段 | Staff/share/infrastructure succession core passes examples; asset-by-asset transfer first, later disposal/profitability open. |
| 124 | 参入抑制・採算M&A・計算集約 | Strategic merger planning core pass; entry restraint, active count vs historic entities, computational aggregation still open. |
| 125 | 為替・投資規制・競争法・法人制度による国際M&A | Competition core flags and foreign capital/transfer examples; full investment restrictions and national legal form not proved. |
| 126 | 30/70/100基準 | Core test matches all six paid boundary rows 29.99/30/69.99/70/99.99/100 and flags; prior formal status not moved, actual browser pending. |
| 127 | 株主別の必要プレミアム | Need different shareholder premium floors and partial lot acceptance with exact consideration. |
| 128 | 提案時予約、取得時決済、失敗時解放 | Reserve/quantity core 18 flags pass; corporate cross-border actual IndexedDB reload, expiration and exact payment remain. |
| 129 | 少数株主に存続企業株式を交付 | Minority exchange 22 flags pass specific case; exact issued share count, old-share cancellation and multiple shareholders by law open. |
| 130 | 国際M&Aは買い手本国通貨 | Verify payment in buyer local currency, seller receipt FX and cross-border accounting; domestic funding test not sufficient. |
| 131 | 他社株式の一括移管・合算・監査・取消 | Consecutive held-share succession 18 flags pass; test all existing same-security lots, basis and rollback with full browser. |
| 132 | 循環持株を保持し支配を一元判定 | Circular ownership 7 flags pass; ensure one controlling group and no duplicate consolidation in larger cycles. |
| 133 | 消滅法人は通常一覧から除外し履歴参照 | Merger archive browser test candidate; after merge active list excludes old ID while historical records remain accessible. |
| 134 | 株主固有IDと売買・増資・合併後監査 | Registry/lots/exact share core checks pass; verify all issue, buyback, transfer, merger changes and actual registry UI. |
| 135 | 企業価値による交換比率、希薄化・端数検証 | Minority exchange 22 flags pass; independent valuation ratio, dilution, round-off and broader jurisdiction remain OPEN_SCOPE. |
| 136 | 契約・借入・債権債務の承継 | Loan, deposit and scheduled claims core pass; all unfulfilled contracts/obligations and multistage customs receipts still require browser. |
| 137 | 合併自己株は保持、議決権除外 | Integer share buyback/cancellation test covers general treasury; distinguish merger-generated treasury and no voting rights. |
| 138 | 全従業員を一旦承継し段階再編 | Staff succession 12 flags pass; full workforce and later separate restructuring event need UI and ongoing employment test. |
| 139 | 実績・ブランド力・維持費でブランド判断 | Brand carryover fixture partial, preserve previous status; actual maintain/integrate/retire decision by profitability and upkeep open. |
| 140 | M&A前後監査と原子的取消 | Late rollback 7 engine flags pass; failure injection at each transaction stage and fresh restore remains. |
| 141 | 国家ID・都市所属履歴・歴史分岐 | Foundation and 40 core postcolonial flags; full historical city affiliation timeline and alternative branch data open. |
| 142 | 首都・人口・経済規模を都市選定で優先 | Foundation verifies city count only; approved source/ranking for each selected city required. |
| 143 | 商品・技術世代別レシピと副産物 | 104 recipes tested for input/output; technology generations, byproducts, recipe versions and historical source calibration remain. |
| 144 | 国内都市間と国際航路の階層網 | Freight and map tests candidate; end-to-end domestic/international leg accounting with transfer depot. |
| 145 | 家計需要と企業材料需要を分離・統合 | Demand quote and isolated B2B aggregation fixtures separate national consumer/business; reconcile actual realized totals in market UI. |
| 146 | GDP・人口・賃金などの固定初期基準 | GDP and population baselines plus macro model inputs; historical missing values and all national aggregation approval open. |
| 147 | 分類別の数量単位 | Product test unit class; test integer/decimal granularity, invalid unit rejection and freight conversion. |
| 148 | モード別の実路線距離 | Catalog distance CI pass; route reference/source and different modes for same endpoints with actual dispatch. |
| 149 | 重量・容積換算負荷で容量制約 | Freight finite cargo tests; independently saturate weight and volume and verify whichever binds. |
| 150 | 初期AI企業数は国家GDP・産業規模に比例 | Phase9 opening 6 flags pass, 58 firms; strict GDP proportionality, sector mix and provisional proxy approved status open. |
| 151 | 初期施設・能力はGDP・産業・技術に連動 | Opening paid asset/capacity core flags pass; actual GDP/industry/technology scaled equipment and historical model calibration open. |
| 152 | 初期価格は商品基準＋物価・輸送・需給 | Regional B2B inflation price example; independently perturb base price, CPI, freight, regional supply/demand. |
| 153 | 史実参考の既知・未発見鉱床と探鉱 | Known deposits/exploration candidate; dated discovery, true unknown state, paid discovery and origin sources. |
| 154 | 史実参考の初期物流と建設による拡張 | Freight routes plus construction candidates; verify historical network initial date and post-completion capacity with actual cost. |
| 155 | 現代通貨・制度原則固定、レート変動 | Catalog CI and Phase9 macro currency core pass; modern currency fixed across historical events, variable FX and legacy distinction; final world browser pending. |
| 156 | GDP・所得・価格から初期消費需要 | Demand L80–89 tests wealth, industrial and CPI; isolate GDP, income, price as separate factors and all initial products. |
| 157 | 負荷×モード単価×路線距離の運賃 | Catalog and service L100–103 exact 3×29×0.15 calculation; unit/mode/distance rounding across multi-leg shipments. |
| 158 | 枯渇停止と周辺探鉱 | Exploration candidate; fully deplete, block production, pay to explore nearby and restore independently. |
| 159 | 投資・技術・内外需・政策で産業成長 | Phase9 macro core investment/research/tax and industry flags pass; domestic/export demand and policy factors and empirical calibration open. |
| 160 | 所有権保全と所属・税制・規制更新 | Foundation and 40 postcolonial flags preserve identity; verify facilities, shareholder registry, contracts and changed jurisdiction tax/regulation. |
| 161 | 月次需要は所得・GDP・物価に連動 | Demand and macro core show wealth/industry/CPI directions; monthly historical GDP/income series and actual per-product changes open. |
| 162 | 物流投資は建設費・運賃収入・維持費で採算優先 | Power investment core profitability flags pass; logistics project revenue/maintenance/capex ranking and congestion independently. |
| 163 | 探鉱投資で発見確率・調査精度向上 | Exploration candidate; vary paid investment amount and reproducible probability/precision, require approved coefficient/source. |
| 164 | 国家貿易統計は輸出・輸入総額 | Phase8 actual vehicle trade block candidate; national exports/imports match actual external invoices with internal and refunds not double counted. |
| 165 | 労働不足時の採用先着順 | Existing real-UI hiring source L31–94 directly tests finite first-come, rejection, released slots, AI and restore; current full run pending. |
| 166 | 独立・統一・国家成立で市場開放 | Foundation opening history and 40 postcolonial core flags; verify all remaining historical opening dates and coherent old registry fixture. |
| 167 | 国・都市選択と港湾・鉄道・国際航路地図 | Map browser candidate; verify offline layers, selection, routes, city/facility capacity and no external requests. |
| 168 | 旧移行不要、新規ゲーム開始 | New-world save format tested, legacy cold reload reproduced failure separately; do not confuse fresh-start spec with preservation of existing-game saves. |
| 169 | 納品時売上、期限と実入金を別管理 | Freight delivery/payment checks before audit failure; confirm recognition at actual acceptance, separate due date and cash receipts. |
| 170 | 全領域の統合・長期・保存・性能監査 | 4/5 long runs completed; world 1200, expanded-world 120, 37 pages, true storage, performance approval and all 174 semantics still required. |
| 171 | 地域内訳13/12/7/5/3・複合4市場 | Foundation L20–42 directly verifies region counts and four composites; final pinned evidence still required. |
| 172 | 150品目、30/45/30/30/15 | Foundation exact 30/45/30/30/15 and unique 150, product and service physical pathways; source/recipe calibration and all actual outcomes remain distinct. |
| 173 | 納品前期限の前払・前受と未納返金 | Freight advances/refunds prior PASS evidence; partial prepayment/receipt/refund and duplicate replay exact ledger across cases. |
| 174 | 1900年開始と歴史基準の初期状態 | Foundation 1900 normal and historical GDP display; opening 58 firms core checks; every source-labelled initial data/calibration field needs review. |

## Formal gate
- Recheck latest exact source and actual CI checkout; retain failures, distinguish browser and engine diagnostics, real vs synthetic user saves, and separate historic data calibration.
- Independent browser audit run 46876713290 exercises original candidate scripts individually without patching source, tests or final acceptance.
- No original ledger status changed. The 51 OPEN_SCOPE items remain open; every row must receive final requirement-level semantic review at the fixed final candidate.
- STEP 1 incomplete; do not proceed to STEP 2 unless all its original gates met.