# TASK-085 084配備候補

版は0.1.84-test、候補URLは https://aggameboy.github.io/astral-code/playtest-084/ 。配備はAGの明示承認待ち。実装は `b6b017c81ceba8076ed03fae90b77af58b732488`。配布284点のうち画像272点は081とバイト一致。アーカイブSHA-256は `7db771de1fcbf582071511c3f6953595e6afa6f7a50741b31782604c25679801`。[個別ハッシュ](deploy-manifest.json)

```sh
python tools/package_playtest_060.py /tmp/preview/playtest-084 b6b017c --version 084 --manifest /tmp/playtest-084-manifest.json
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/preview -cf - playtest-084 | gzip -n > playtest-084.tar.gz
```

配備後はまずオンラインで開く。ホーム設定の「081からコピー」で同じプレイヤー番号の空き枠へ引き継ぐ。戻るときは081の試遊URLを開く。サイトデータを削除する必要はない。撤回時は084フォルダーの追加コミットだけを取り消す。[081の試遊URL](https://aggameboy.github.io/astral-code/playtest-079/)
