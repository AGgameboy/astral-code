# TASK-069 068再試遊候補

予定URLは `https://aggameboy.github.io/astral-code/playtest-068/`。外部配備は明示承認待ち。実装は `262b366`。配布物は068専用フォルダーの実行12点・既存画像272点。[配布マニフェスト](deploy-manifest.json)

```sh
python tools/package_playtest_060.py /tmp/preview/playtest-068 262b366 --version 068 --manifest /tmp/playtest-068-manifest.json
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/preview -cf - playtest-068 | gzip -n > playtest-068.tar.gz
```

アーカイブSHA-256は `f8d16bd5f0141955814e2ea71654dbf2eb37769d58f6027ba19354fbc9c6b686`。配備後は初回オンラインで開き、ホームの設定から「064からコピー」を選ぶ。同じ番号のプレイヤーの064セーブを068の空き枠に読み取り専用コピーする。068専用の保存DB・ロック・キャッシュを使う。復帰は064を開く。サイトデータの削除は不要。配備を撤回する場合は068フォルダーの追加コミットだけを取り消す。[064試遊版](https://aggameboy.github.io/astral-code/playtest-064/)

| AG未承認の挙動 | 068候補 | 比較案 |
| --- | --- | --- |
| 2枚目の保持 | 仮の並びを開始順に戻し、元の位置からチェーンを消費 | 交換済みの並びを維持し、移動したカードの識別子で消費対象を追跡する。履歴の一貫性は上がるが、選択の対応付けと回帰試験が必要 |
| 複数保持から単体への復帰 | 同じ操作の間はチェーンを維持 | 逆走で直前の選択を解除し、1枚に戻ると交換を再開する。意図した逆走と誤解除を実機で区別する必要がある |
| 取消・時間切れ | 開始順に戻す | 取消は戻し、時間切れでは最後に表示していた有効順を維持する。見た順との一致と期限境界の偶発的な確定が比較点 |
