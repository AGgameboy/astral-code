# TASK-148 — 独立HTTPS試遊環境の事前準備

開始HEAD `fbfcb52db367bca8210d97b3d5b3021f255f9abc`。 [TASK-147の配信計画](../task-147/README.md) を作業ブランチの固定コミットから確認。TASK-139の公開停止を継続する。

## アカウントと無料枠

実行環境にCloudflareの接続済みID、Wranglerのローカル認証プロファイル、Cloudflare用環境変数は確認できなかった。アカウントへのログイン・認証、WorkersとZero Trustの契約・残枠、Worker作成とAccessポリシー編集の権限、アカウントの `workers.dev` サブドメイン設定、候補ホスト名の空きは未確認。

公開仕様ではWorkers Freeの静的アセット上限は20,000件、1件25 MiB。展開した296件（合計54,710,881バイト、最大2,945,201バイト）は範囲内。静的アセットの応答は無料。配信担当には専用Workerの作成・削除が可能なWorkers権限と、当該ホストのAccessアプリ・個別メール許可ポリシーを管理できる権限が必要。別承認後に既存アカウントでWorkers FreeとZero Trust Freeの適用、空き枠、専用ホストの利用可否を確認する。課金・プラン変更やアカウント新設が必要なら停止する。試遊者は許可したメールで認証し、Cloudflareの管理権限は不要。 [Workersの上限と料金](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) / [Workers権限](https://developers.cloudflare.com/workers/authorization/workers/) / [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/)

## 固定ZIPを使うローカル設定

[TASK-146の承認済みZIP](https://github.com/AGgameboy/astral-code/blob/91cf97a0d77579be5505bc82b0d610ae1a7c9a4a/art-direction/reviews/task-146/astral-code-0.1.145-test.zip) とTASK-147の展開結果を再利用。ZIP本体のSHA-256 `a5083073b984ba60abe68adfd5beacfb1c2b5dc0a9f57f1efaf4b20ea4fdf350` と展開済み296件のSHA-256を再照合し、すべて一致。既存のゲーム回帰試験は再実行していない。

[wrangler.toml](wrangler.toml) を作業用ディレクトリにコピーし、固定ZIPを直下の `site/` に展開する。 `site/trial-137/index.html` の配置を保つ。検証済みの展開ディレクトリを `site/` として参照してもよい。設定は `workers_dev = false` と `preview_urls = false` で、公開ルートとプレビューを明示無効化している。アセットだけを指定し、SPAのフォールバックは無効。認証情報・アカウントIDは設定に含めない。

```bash
CLOUDFLARE_SEND_METRICS=false npx --yes wrangler@4.170.0 deploy \
  --dry-run --config wrangler.toml --outdir dry-run
```

Wrangler 4.170.0で上記に相当するコマンドをローカル実行し、終了コード0と `--dry-run: exiting now.` を確認。Wranglerのログは305件を表示した。列挙ログはディレクトリも数えるため、内訳は実ファイル296件とディレクトリ9件で、マニフェスト生成時にディレクトリは除外される。`Total Upload` 表示の0.31 KiBは生成したno-op Workerのサイズ。外部へアップロードした量ではない。dry-runは設定とアセット読み取りの確認に用い、アカウント、権限、リモートのルーティングや認証の証跡には含めない。

## AGの別承認後に行う認証先行手順

1. 配信対象・期間・試遊者メール・担当権限を確定する。既存公開版のオリジンと主要応答を読み取りで記録し、専用候補が別オリジンとなることを確認する。既存ドメイン・アカウント共有のサブドメイン設定・既存Access設定に変更が必要なら停止する。
2. 別承認の範囲で専用Workerを作成し、機密を含まない確認用ファイルだけを置く。通常URLにホスト全体を対象としたAccessアプリを適用し、個別メールの許可と既定拒否を設定する。必要に応じてOne-time PINを選ぶ。通常URLを有効にする操作がAccessの設定に先行する場合は、認証確認が終わるまで確認用ファイルだけを置く。プレビューは常に無効化し、バージョン・Deployment・別名の各URLも無効または保護済みであることを確認する。 [workers.devのAccess設定](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) / [プレビュー設定](https://developers.cloudflare.com/changelog/post/2025-09-17-update-preview-url-setting/) / [One-time PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/)
3. 別々の使い捨てブラウザセッションで、未認証、認証済みだが未許可、許可済みの3条件を確認用ファイルで検証する。Worker・プレビュー・Accessポリシーの対象範囲を確認してから、承認済み296件だけを投入する。投入時に運用側設定で使うのは確定した専用Worker名と専用通常ルート。プレビュー無効化とAccessポリシーを反映直後にも再確認する。
4. 未認証の新規セッションで `GET /trial-137/`、`/trial-137/index.html`、`/trial-137/sw.js`、`/trial-137/trial.js?v=0.1.145-test`、`/trial-137/art/0.webp` を個別に取得する。最初のHTTP応答とリダイレクト先を記録し、所定のAccess認証への転送または拒否を確認する。未許可メールでも同じファイルを取得できないことを確認する。無効化した代替URLでは配信物に到達しないことを確認する。Cookieなどの認証データは記録しない。未認証側がゲームの実バイトを返す、所定外の転送になる、許可側も対象を取得できない場合は共有を停止する。
5. 許可済みの新規セッションで全296件を照合し、HTMLの正規化先、WorkerスクリプトのMIMEと `/trial-137/` の登録スコープ、合成保存・キャッシュ・ネット切断からの復帰を確認する。Access期限切れの認証HTMLがアセットとしてキャッシュされないことを確認する。試遊開始条件と実機試験は[TASK-147](../task-147/README.md)に従う。

## 撤退

Accessの試遊者許可を取り消し、専用の通常URLとプレビューを停止してから、専用Workerだけを削除する。通常URL、バージョン・過去プレビュー、直URLで資材が取得できないことを新規セッションで確認し、専用Accessアプリを片付ける。既存公開版の応答と主要アセットを配信前記録と照合する。端末に残る試遊キャッシュはオフラインで起動し得るため、終了を案内し、端末の試遊DBと既存版の保存は保持する。 [ルート停止](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/#disabling-workersdev) / [Worker削除](https://developers.cloudflare.com/workers/wrangler/commands/workers/#delete)

アカウント作成、外部設定変更、Worker作成・実配信、課金、公開、mainマージ、正式ゲーム・実セーブ変更は実施していない。実HTTPS、認証拒否の実測、iPhone/iPad Safari実機、発熱、制作統括の独立操作は未検証。制作統括は手順レビュー、AGは配信可否と試遊者の指定、Codexは別承認後に権限確認と認証先行試験、Workは待機。
