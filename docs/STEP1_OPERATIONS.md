# STEP1 開発・認定の分離
唯一の現行管理台帳: docs/STEP1_MASTER.json。旧 checkpoint と SHA 別 JSON は監査履歴であり新規の進捗台帳にしない。174 ID と既存判定を保持。旧候補の6000月成功は履歴のみ。
開発候補: 524bebdfabf7feb8d0e394991441db7a2f94dec8 (管理のみの後続コミットはゲーム変更に数えない)。
作業開始: `python scripts/step1_guard.py status` → 未完了の作業IDで `python scripts/step1_guard.py claim WORK-ID`。認証済み Git CLI と clean checkout 必須。共有 remote lock は通常 push で作成し、所有者のみ解放。異常終了時は所有者・実行状態を確認して手動復旧。直接 GitHub API を使うエージェントはこのガードを迂回できるため、全参加者に使用を必須化すること。ブランチ保護は別途管理者設定。
コードをコミットし `python scripts/step1_guard.py finish` で台帳記録と通常 push。index.html の差分がない作業を実装完了として登録しない。完了済みID再登録拒否。試験は `python scripts/step1_guard.py test TEST-ID python -B tests/対象.py`。成功済み同一入力は拒否、同一入力2回失敗で原因分析へ。試験記録のみは実装数に含まない。最終試験は固定候補の手動CIのみ。記録更新ではゲーム再試験不要。正式判定は個別174基準と全必須試験の対象SHA証拠が揃うまで保留。旧証拠を転記して合格扱いしない。
依存順: macro → trade / industry → merger。93審査待ち・32再認定は台帳のキューから集中審査。未承認係数や歴史制度は推定値で正式認定しない。
