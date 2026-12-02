# TASK-147 — 実機試遊用の独立HTTPS配信計画・安全性検証

TASK-139の公開停止を継続。以下の配信手順はAGの別承認後に実行する。TASK-147では配信先の作成、公開、Pages設定変更、mainマージ、課金、正式ゲーム・実セーブ変更は実施していない。

## 照合とローカル再試験

- 開始HEAD `91cf97a0d77579be5505bc82b0d610ae1a7c9a4a`。同コミットの[TASK-146報告](../task-146/README.md)、[ZIP照合値](../task-146/ZIP_SHA256.txt)、[296ファイルの一覧](../task-146/SHA256SUMS.txt)、[隔離試験](../task-146/isolation.py)をGitHubで直接取得。mainの[TASK-139指示](https://github.com/AGgameboy/astral-code/blob/main/TASKS.md#task-139--独立試遊版公開配信先安全性検証2026-12-02)と[停止中の記録](../task-139-local-captures/README.md)を確認。既存公開版のルートService Workerが同一オリジンの試遊パスを捕捉し得るため、同一ホストのサブパスは不採用。
- [固定コミットの試遊ZIP](https://github.com/AGgameboy/astral-code/blob/91cf97a0d77579be5505bc82b0d610ae1a7c9a4a/art-direction/reviews/task-146/astral-code-0.1.145-test.zip)をraw HTTPSで再取得。54,490,907バイト。SHA-256は `a5083073b984ba60abe68adfd5beacfb1c2b5dc0a9f57f1efaf4b20ea4fdf350` で一致。ZIP内の重複・不足・余分なファイルなし。全296件のパスと実バイトのSHA-256が一致。展開後54,710,881バイト、最大ファイル2,945,201バイト。
- 一時領域に展開し、既存の `python isolation.py site` をChromium 156で1回実行して合格。同一オリジンでは模擬ルートWorkerが遷移を捕捉。127.0.0.1の別ポートでは0.1.145-test、`/trial-137/` の登録スコープ、専用IndexedDB・キャッシュ、既存側ダミーlocalStorage・キャッシュ・Workerの維持、オフライン再読込を確認。TASK-146の全画面回帰は再実行していない。
- 実HTTPS、配信先の認証、iPhone/iPad Safari実機、発熱・電池、制作統括の独立操作は未検証。TASK-138のLinux WebKit完全オフライン模擬の内部エラーと待機後メモリ・FPSの未計測は引き続き実機側の確認事項。

## 配信先比較

いずれも異なるHTTPSホストで通常のSafariタブから開く前提。Service Workerの適用範囲は登録先オリジンとスコープで決まり、IndexedDB・localStorage・Cache Storageはオリジン単位で分離される。Safariの容量不足や保存領域の自動削除は端末側で起こり得る。機種・OS・認証後のWorker初回登録・オフライン動作は実機で判定する。[WebKitの保存ポリシー](https://webkit.org/blog/14403/updates-to-storage-policy/)

| 候補 | 無料枠・アクセス制御 | 利用条件と撤退 |
| --- | --- | --- |
| **Cloudflare Workers Static Assets + Access** | Workers Freeは20,000ファイル・1点25 MiB。今回の296点は上限内。静的アセット応答は無料。専用 `workers.dev` の通常URLをAccessで保護し、指定メールのみ許可。 | 専用Workerを作成できるWorkers製品Admin、専用のAccessアプリ・ポリシー編集権限、Zero Trust Freeの利用条件・空き枠が必要。カスタムドメインやGit連携は不要。撤退時は通常URL・プレビューを止め、専用Workerを削除。 |
| Cloudflare Pages Direct Upload + Access | Freeは20,000ファイル・1点25 MiB。ZIPを直接投入できる。標準のAccess設定はプレビューに限られ、通常URLは別設定が必要。 | 新規専用Pagesプロジェクトの作成・削除とAccess編集権限が必要。通常ホストと全プレビューの両方を保護し、撤退時は専用プロジェクトを削除。今回のPages設定変更禁止により実行対象外。 |
| Vercel Hobby | CLIの静的アップロード上限100 MBで今回の展開サイズは範囲内。Vercel Authenticationでプレビューと個別Deployment URLを保護。Hobbyの通常Productionドメインは公開される。 | Hobbyの利用条件、プロジェクト管理権限と試遊者の認証が必要。保護外の渡し口を設けない条件を満たしにくいため不採用。撤退時は対象Deploymentと専用Projectを削除。 |

Workers Static Assets + Cloudflare Accessを推奨する。専用ホストを無料枠で用意でき、認証を通常URLに適用できる。AG側のCloudflareアカウント、権限、Zero Trust Freeの契約状態、利用可能なホスト名は未確認。無料利用または保護を確認できなければ停止する。[Workers上限](https://developers.cloudflare.com/workers/platform/limits/) / [静的アセット料金](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) / [Workers権限](https://developers.cloudflare.com/workers/authorization/workers/) / [workers.devのAccess設定](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) / [Pages上限](https://developers.cloudflare.com/pages/platform/limits/) / [Pages Preview保護](https://developers.cloudflare.com/pages/configuration/preview-deployments/) / [Vercel上限](https://vercel.com/docs/limits) / [Vercelの保護範囲](https://vercel.com/docs/deployment-protection)

## AG承認後の配信手順

1. 指定の無料アカウント、担当者権限、試遊者メール、試遊期間を確認。既存公開URLと試遊予定URLのオリジンを実URLで比較する。既存サイトのHTTP状態と公開版の主要アセットを読み取りで記録。既存サイトの設定・Worker・ブラウザ保存領域に書き込まない。
2. 専用Worker名を確保し、最初は空の確認用ファイルだけで設定する。プレビューURLを無効化（Wranglerの `preview_urls = false`）。通常の `<worker>.<account>.workers.dev` にCloudflare Accessを設定し、許可するメールを個別指定する。One-time PINを使う場合は当該ログイン方法を有効化する。ログアウト状態・未許可アカウントを拒否し、許可アカウントのみが確認ファイルを取得できることを先に確認する。[One-time PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/)
3. 固定ZIPと収録296件を再照合し、展開ルートを新規作業領域の `site/` に置く。Wrangler設定は `site/` の外。新規の専用Worker名と実行日の `compatibility_date`、`workers_dev = true`、`preview_urls = false`、`[assets]` の `directory = "./site"` と `html_handling = "auto-trailing-slash"` を指定する。サーバー用Workerコード、カスタムドメイン、SPAフォールバックは不要。 `npx wrangler deploy --dry-run` で対象を確認してから、`npx wrangler deploy` で専用Workerへ投入。 `/trial-137/` を入口にして相対パスを維持する。`index.html` への自動リダイレクトは認証・キャッシュ導入後に追跡して確認する。[静的HTMLのパス処理](https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/)
4. 許可済みの隔離ブラウザでネットワーク応答を取得し、全296件をSHA-256一覧と照合する。HTMLは正規化後の同一オリジンの応答本体を比較。ログアウト・未許可では入口に加え `sw.js`、画像、JSの直URLおよび管理画面に表示される別URLからゲームのバイトを取得できないことを確認する。許可済みではWorkerスクリプトのHTTP 200とJavaScript MIME、`/trial-137/` スコープ、専用キャッシュ、`astral-137-saves`、`astral137-` 系と `astral137.audio` の試遊側保存を確認する。認証期限切れでログインHTMLがプリキャッシュに入らないこと、再認証後の復帰、別オリジンの模擬既存データの維持を確認してから試遊へ進む。OTP・Access Cookie・実セーブは記録に含めない。

## 実機20分チェックリスト

iPhoneとiPadで個別に20分。通常のSafariタブと合成保存を使用する。機種・iOS/iPadOS・Safari版、画面向き・通信・開始時電池残量、充電状態を記録する。初回の既存版との比較が必要な場合は読み取りか既存記録で行う。

| 時間 | 操作と記録 |
| --- | --- |
| 0–3分 | OTP認証から初回起動。0.1.145-test、起動時間、素材欠け、Worker準備完了、セーフエリアとタップ誤作動の有無を確認。 |
| 3–7分 | ホーム、編成、強化、図鑑、設定、クエストを往復。ランク・スタミナの開始／消費／回復値、ミッション受領、初回支援、再読込後の合成保存を確認。 |
| 7–11分 | 単発、カード開封、詳細、続けて10連、開封、ショップと交換を確認。消費・Pt・再開時の二重処理有無を記録。 |
| 11–16分 | 通常戦とヴァルガス既定／候補の経路を確認。勝敗・報酬、降臨画像の初回取得、戦闘中の操作遅延・描画停止、バックグラウンド復帰を記録。経路に到達できなければ未試験と記録。 |
| 16–20分 | Worker準備後に通信を遮断し同入口を再読込。キャッシュ済み画面と合成保存、オンライン復帰を確認。終了時の電池残量・体感温度、OS警告、フレーム低下・異常終了を記録。 |

## 停止と撤退

- ハッシュ不一致、同一オリジンへの遷移、権限・無料枠不足、アクセス制御の漏れ、Workerの誤スコープ、既存版への干渉、保存消失・二重消費、起動や復帰の再現性ある失敗、熱警告・異常発熱で試遊開始または継続を止める。再現条件と時刻を記録してAGへ報告する。
- 撤退時は試遊者のアクセスを止め、専用Workerの通常ルートとプレビューを停止し、対象名を確認して専用Workerを削除する。通常URL、過去のプレビュー・バージョンURL、アセット直URLが新規ブラウザで取得できないことを確認した後に専用Access設定を片付ける。既存公開URLと主要アセットが配信前記録と一致することを確認する。[通常ルート停止と別URLの扱い](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/#disabling-workersdev) / [Worker削除](https://developers.cloudflare.com/workers/wrangler/commands/workers/#delete)
- サーバー側の撤退後も端末にインストール済みのWorkerとキャッシュがオフラインで動作する場合がある。試遊者に利用終了を知らせ、既存版と試遊側のDBを保持する。撤退を端末データの遠隔消去として扱わない。

次は制作統括が計画と停止条件を確認し、AGがアクセス対象と配信可否を判断する。Codexは別承認後に専用先の検証を実行する。Workの作業はなし。
