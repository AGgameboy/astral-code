# 絶級試験の事前登録

開始HEADの全CSVとgzip CSVをGit blobで照合し、SHA-256・由来・seed列の有無を固定した。過去seedとの交差と新規群同士の交差は0。旧330は再現専用。調整ランナーへは `control.csv` と `tune.csv` だけを渡す。独立4群と置換群は、候補・編成・戦術・回帰を別コミットで固定し再取得してから渡す。各群内では同一seedの対応を保持する。

再現は開始HEADで `git ls-tree -r` を保存し、`python -B register.py TREE CACHE1 CACHE2 . --verify`。キャッシュに見つからないCSVは固定コミットから取得する。歴史監査のコピーや設計表は原戦闘のseed列と区別する。
