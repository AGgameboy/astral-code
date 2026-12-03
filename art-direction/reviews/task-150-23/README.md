# TASK-150-23 — 限定実機試遊の事前調査

2026-12-03。開始コミットは `7e2f73be9ef66755417f4291c8e24cc1188b0e2a`。AGが承認した事前調査を実施。実アカウントでの権限・残枠・専用ホストの確認は保留。Work待機。

## 取得した根拠

- 指定ブランチからTASK-150-21とTASK-148のREADMEを直接取得した。版別オリジン固定、認証先行、直URL拒否、プレビュー停止、認証後296件の照合、費用上限0円、撤退手順を適用する。 [TASK-150-21](../task-150-21/README.md) · [TASK-148](../task-148/README.md)
- 配信候補は固定TASK-150-18のZIP。SHA-256は `00765baecb455d323444c9c9f8ff4d5802bd0c021f3bc99b717f3a44d9351001`。展開296件、合計54,725,822バイト、最大2,945,201バイト。TASK-150-20のWrangler 4.170.0 dry-run合格を再利用した。同一URL差替えでは旧HTMLと新JSの混在が再現済みで、旧版での編成書込後に新しい版で保存不整合が起きる。 [固定成果物](../task-150-18/README.md) · [既存の検証](../task-150-20/README.md)

## Cloudflare環境の確認結果

この実行環境にはCloudflare用の連携・認証情報が見つからず、Wrangler 4.170.0の `whoami` は `You are not authenticated` を返した。別途ローカルのログ保存先には書込制限があった。ログインや設定変更は実施していない。管理者の既存権限で以下を読み取り、件数・可否などの非機密の結果を共有すれば事前調査を再開できる。認証情報、メールアドレス、セッションや認証ログはGitHubに記録しない。

| 項目 | 確認結果と再開時の確認 |
| --- | --- |
| Worker管理 | 実アカウントの担当者権限・対象スコープは未確認。担当者が専用Workerを作成・設定・配備できるか、撤退時に専用Workerの停止・削除を行えるか、アカウント管理者が既存ロールから確認する。個別Workerへの編集権限しかない場合は作成・撤退担当も確定する。 [Workersの権限](https://developers.cloudflare.com/workers/authorization/workers/) |
| Accessポリシー | 既存組織のAccess編集権限は未確認。専用ホスト全体を対象にアプリとポリシーを作成・編集し、許可削除と対象セッション失効まで行える担当を確認する。既存アプリとの適用範囲の重複も読み取る。 [Cloudflare Oneの権限](https://developers.cloudflare.com/cloudflare-one/roles-permissions/) |
| Workers Free | 公称上限はアカウントあたり100 Workers、1バージョンあたり静的ファイル20,000件、1ファイル25 MiB。固定版はファイル上限内。契約、既存Worker数、残数は未確認。既存Worker数に専用Worker 1件を加えて収まることを確認する。 [Workersの上限](https://developers.cloudflare.com/workers/platform/limits/) |
| Zero Trust Free | Freeプランは提供されている。既存組織の契約、席上限、消費済み席、残数は未確認。既存のCloudflare Oneプランと使用席を読み取り、既存利用者との重複を除いた新規消費人数を確認する。許可外の比較用アカウントなどが席を消費する場合はその分も含める。 [Freeプラン](https://developers.cloudflare.com/cloudflare-one/setup/) · [使用席の計算](https://developers.cloudflare.com/cloudflare-one/faq/getting-started-faq/) |
| 追加費用0円 | 静的アセットへのリクエストは無料。既存のWorkers FreeとZero Trust Freeの枠内に収まり、静的配信と既存の認証手段で完結し、有料オプション・従量課金機能・新規ドメイン購入・契約変更が不要と管理者が確認した場合に成立。現在は実アカウントの契約と残枠を照合できていない。 [静的アセットの料金と上限](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) |

## 専用HTTPSホスト候補と分離

候補は `https://astral-code-150-18.<account-subdomain>.workers.dev/trial-137/`。アカウントの既存サブドメインとWorker名の空きは未確認。Cloudflareの公開仕様では `workers.dev` のWorkerにAccessを適用できる。 [workers.devとAccess](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/)

GitHub Pages APIで、既存公開先が `https://aggameboy.github.io/astral-code/`、公開元が `main` のルート、カスタムドメイン設定なしと確認した。候補はこのオリジンとホストが異なる。旧版の全公開先、リダイレクト先、Cloudflare上の経路は未確認。既存設定を読み、候補と本番・旧版のURLについてスキーム・ホスト・ポートおよび最終到達先を比較する。パスだけで分ける構成と同一URLへの差替えは不可。TASK-139/148は停止を維持する。 [GitHub Pagesメタデータ](https://api.github.com/repos/AGgameboy/astral-code/pages)

## 未確定の試遊条件

- 許可する試遊者と人数、許可外の比較用アカウント、試遊担当と撤退担当。許可リストは承認された試遊者に限定し、個人識別子は承認済みの非公開経路で扱う。
- 開始日・開始時刻、試遊期間、終了日時とタイムゾーン、Accessのセッション有効期間。iPhoneとiPadのSafari実機、担当者、各20分の枠を確定する。
- 合成保存専用の試験環境と復元担当。実セーブには接触せず、既存版・本番のサイトデータを試験に使わない。

## 次回以降の承認と実施順

1. **読み取りの継続。** 実アカウントでの権限と残枠、0円の条件、ホストの空きと分離、試遊者・期間・撤退担当を確定する。試遊用設定を変更する前にAGが実施対象を承認する。
2. **専用環境と認証の設定承認。** 名前・ホスト・対象パス・許可条件・終了時刻・撤退操作を固定する。Accessが専用ホスト全体を先に保護する状態を作り、`preview_urls = false` を設定する。プレビュー・バージョン別URL・代替ルートから到達できないことを確認する。空の環境または無害な検査ファイルで、未認証と認証済み許可外の両方を試す。Assetを返す前にAccessが拒否することを確かめ、固定版のアップロードは行わない。
3. **固定版の配信承認。** 前段の合格と0円成立を条件に、AGから固定TASK-150-18のアップロードと限定共有について別承認を得る。アップロード前に固定ZIPのSHA-256を確認し、設定と配備先が前段と一致することを確認する。配信直後かつ共有前に、Cookieなしと許可外セッションで `/trial-137/`、`/trial-137/index.html`、`/trial-137/sw.js`、`/trial-137/trial.js?v=0.1.145-test`、`/trial-137/art/0.webp` を直接GETする。Accessへのリダイレクトまたは401/403とし、静的ファイルの本文が返らないことを確認する。
4. **認証後の照合と実機試遊。** 許可済みセッションで固定版の一覧にある296件の応答本文をSHA-256で全件照合する。正規化リダイレクトがあるURLは同じ専用オリジン内で追跡し、ログインページを成功と数えない。認証前後のキャッシュ分離、Service Workerのスコープ、旧版混在の有無を確認する。合格後に許可者へ共有し、iPhone／iPadのSafariで合成保存を使った操作・復元を行う。
5. **撤退。** 承認した終了時刻、または認証漏れ・プレビュー経路・ハッシュ不一致・旧版混在・保存異常・追加費用の兆候があれば、撤退担当が共有を停止し、専用Accessの許可を取り消して対象セッションを失効させる。保護を残したまま専用Workerの配信を停止し、旧URL・直URL・代替経路が本文を返さないことをオンラインで再確認する。撤去は承認対象の専用リソースに限定する。端末の既取得キャッシュはサーバー停止で消えないため、試験用プロファイルの専用サイトデータを整理し、実セーブのあるプロファイルには触れない。

今回は資料取得、既存成果との照合、公開メタデータとCloudflareの公開仕様の確認、および承認案の作成まで。外部設定・アカウント・配信・課金・実セーブ・正式ゲーム・mainへの変更は行っていない。実HTTPS、認証後296件照合、Safari実機と合成保存の復元は後続工程。
