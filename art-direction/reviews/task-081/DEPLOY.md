# TASK-081 独立試遊版配備候補

試験版は0.1.81-test、配備候補は `/astral-code/playtest-079/`。実装 `9eda5d15be9c29fb964a574f91ee4c19d8445cd1`。許可リストは実行12点と既存画像272点。アーカイブSHA-256は `6ddbe7b57542e13da2974c2b2a5369f9ca1a00e87adbf8e43deca5a6e43dab49`。[個別ハッシュ](deploy-manifest.json)

```sh
python tools/package_playtest_060.py /tmp/preview/playtest-079 9eda5d15be9c29fb964a574f91ee4c19d8445cd1 --version 079 --manifest /tmp/079-manifest.json
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/preview -cf - playtest-079 | gzip -n > playtest-079.tar.gz
```

配備は明示承認待ち。配備後はオンラインで開き、ホーム設定の「076からコピー」で空き枠へコピーする。復帰は076のURLを開く。配備を取り消す場合は079フォルダー追加のコミットだけを取り消す。[076試遊版](https://aggameboy.github.io/astral-code/playtest-076/)
