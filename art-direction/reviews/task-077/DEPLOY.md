# TASK-077 076試遊版の配備候補

対象実装は `531ba7f4b66b18f3a811bdc715974a95eddd0ba6`。予定URLは `https://aggameboy.github.io/astral-code/playtest-076/`。AGの明示承認待ち。

実行12点と画像272点、計284点を許可リスト・個別SHA-256と照合した。アーカイブSHA-256は `a5726ceedbc462d2f43a0044da9693f02722e47a612b5d2a5b2f690c2e8b486a`。[配備マニフェスト](deploy-manifest.json)

```sh
python tools/package_playtest_060.py /tmp/preview/playtest-076 531ba7f --version 076 --manifest /tmp/playtest-076-manifest.json
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/preview -cf - playtest-076 | gzip -n > playtest-076.tar.gz
```

公開後の初回はオンラインで開く。引継ぎはホーム設定の「068からコピー」。同一オリジンの同番号プレイヤーの068セーブを読み取り専用で参照し、076の空き枠にだけコピーする。保存・キャッシュ・Workerは076専用。復帰は068のURLを開く。配備の撤回は076フォルダーの追加コミットだけを取り消す。[068試遊版](https://aggameboy.github.io/astral-code/playtest-068/)
