# TASK-057Q 隔離プレビューの配布準備

対象は0.1.57-test、コミット c9c3f5f。057Pで検証済みの許可リスト（ルートの実行ファイル12点と配信用artの272点）を使用する。監査原本、限定原画、参考画像、テストコード、作業報告を配布から除外する。ローカル再現には `python tests/preview_isolation_057p_audit.py` を使う。

| 候補 | 今回確認した事実 | 配布前の条件 |
| --- | --- | --- |
| 同一リポジトリのGitHub Pages | リポジトリは公開、GitHub接続では管理・push権限あり | 同じPagesオリジンのサブパスは使用しない。既存の本番設定を使用しない |
| OpenAI Sites | 読み取り接続は成功したが所有済みSiteは0件。この作業のhosting設定も未登録 | 独立Siteの登録とテスターのアクセス範囲を承認後に確定。Service Workerのルート登録とオフライン動作を配布前に確認 |
| Cloudflare Pages＋Access | 前回候補は astral-code-057p-preview.pages.dev。接続用アカウント情報とAPIトークンは見つからず、CLIも未導入 | ホストとURLの確保、テスター許可、Workerの有効範囲を確認。候補URLの利用可否は未確定 |
| ローカル検証 | 同じChromiumプロファイルで、独立オリジンの保存・キャッシュ・オフライン再読込は検証済み | iPhone／iPadに配れる外部URLは未確保 |

承認前の確認に留めた。GitHubのリポジトリ管理権限と外部ホストの登録・共有権限は別。新規アカウント作成、試験ホストの登録、公開は未実施。配布へ進む場合は、実URL、対象コミット、アクセス範囲、Cookie／認証切れのオフライン挙動を確定する。

## 簡易切替案

確保した試験URLのルートで次のクエリを使う。サーバー側の構成変更やセーブ移行は不要。

| 表示 | クエリ |
| --- | --- |
| 従来表示・一括取得 | `?raidDelivery=eager` |
| オルバ | `?orbaField=1&raidDelivery=eager` |
| ゼフィラ | `?zephyraField=1&raidDelivery=eager` |
| ヴァルガス／カグロ／ネーヴァ | `?raidFieldBatch=1&raidDelivery=eager` |
| 5ボス独立表示 | `?orbaField=1&zephyraField=1&raidFieldBatch=1&raidDelivery=eager` |
| 5ボス＋遅延配信 | 上記の末尾を `raidDelivery=lazy` に変更 |

配信モードは同一試験オリジンで保持されるため、戻すときは明示的に `raidDelivery=eager` を指定しオンラインで再読込する。試験を終えるときは従来の本番ブックマークから開く。端末データを整理する場合は試験オリジンだけを選択する。

実機では[事前チェックリスト](../task-057p/TEST_PLAY.md)に従い、iPhone／iPadの5秒操作、タッチと長押し、保存、召喚、キャッシュとオフライン、音、2.5D負荷を確認する。

## ローカルブラウザーで確認した範囲

ChromiumとLinux版Playwright WebKitで、390／768pxの5ボス切替、5秒タイマー開始、味方・敵の合成ポインター長押し、一括取得・従来表示への復帰、Service Workerのスコープ、接続切断時の保存の再読込を確認した。WebKitは不足ライブラリーを一時フォルダーに展開して起動した。WebKitのオフラインエミュレーションによる再読込は両幅で内部エラーとなった。別の接続切断試験ではWorkerのフォールバックが作動した。実機の機内モード、音、召喚、2.5D負荷は未確認。[Chromium結果](preview-chromium.json) · [WebKit結果](preview-webkit.json)
