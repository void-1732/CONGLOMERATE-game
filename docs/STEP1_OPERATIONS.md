# STEP1 開発再開・実行規則
正本は作業候補ブランチの docs/STEP1_MASTER.json のみ。記録ブランチの docs/STEP1_CURRENT.json は所在ポインタで、状態の転記先ではない。旧台帳・旧記録は履歴として保全する。
正式開発ブランチ codex/world-economy-full / PR #29 は Draft のまま維持。codex/step1-customs-number-batch は既存の実装候補。正式候補が固定される前に正式開発ブランチを更新して不要な重いPR CIを起動しない。
再開時はリモートHEADと正本を照合し next_work から実行。last formally certified SHA と game_candidate、試験対象SHA、管理変更後のHEADを区別する。174 ID と既定の基準を維持し、旧成功は参考証拠として保存する。正式認定には既定の同一候補証拠が必要。
コード変更時の高速CIは candidate-fast。対象ブラウザ試験・管理機構試験は candidate-targeted の変更ファイル選択または対象suiteの手動実行。記録ファイルのみの変更で両CIを起動しない。旧12 CI実行には同じ world-economy-development のPush/PR二重実行が含まれていた。候補上ではこのPush起動を削り、PR・手動実行と全既存試験コマンドを保持。正式候補での統合検証起動・既定チェックへの影響は未確認のため、正式受入前に確認する。
認証済みGit CLI利用時は scripts/step1_guard.py status、claim WORK-ID、対象test、finishを使用する。共有リモートロック、同一入力成功の再実行防止、2回同一失敗後の原因分析、記録だけでの完了拒否は隔離Git実験で合格。GitHub API直接操作では期待HEAD付き更新を必須とし、ガードの全経路への強制はできない。リポジトリ保護設定は変更しない。正式長期試験は固定候補の既定の条件で実行し、稼働中のジョブを中断しない。
