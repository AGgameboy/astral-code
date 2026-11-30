# TASK-064 過去指示・報告の照合

指示は main `f6950576f8a56b5e64cd85039275a7788fb0ced7`、作業報告と履歴は共有基準 `64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6`。
指示の箇条書きを全件索引化した。指示上の状態、当時の作業報告、実機判定は別々に読む。
「報告あり」は当時の成果の記録を指し、個別要件の現在の再現合格を意味しない。
根拠欄のコミットはTASK番号付きの履歴または報告追加のコミット。個別根拠は各行の報告へリンクした。

## TASK-001 — 制作基準の同期と水属性試作

- 指示時点の状態　試作提出済み・承認待ち（task/001-water-art-study）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L18)、[`621c3e1`](https://github.com/AGgameboy/astral-code/commit/621c3e1)、[`2951729`](https://github.com/AGgameboy/astral-code/commit/2951729)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 指示ID: TASK-001 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L20)
- 状態: 承認待ち [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L21)
- 実施内容: GitHub の main（03ef924）にある TASKS.md を確認し、専用の作業ブランチを作成。既存のローカル main（85402a2）を保全したまま、制作基準と双方の完成稿を複製した。イオネとイグニスの実画像を制作時に渡し… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L22)
- 成果物パス: [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L23)
- ブランチ・コミット: task/001-water-art-study / 制作基準・画像 2951729。本報告は後続の報告用コミットに記録。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L30)
- 検証結果: 制作基準と参照2画像は元ファイルとバイト単位で一致。3画像ともRGBA PNGで、完全透過と半透明の画素があり、不透明に近い輪郭は画像内に収まっている。サヒルの寸法は1402×1122。明暗の背景で全身と縮小時のシルエット、顔の比較画像… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L31)
- 未実施・問題点: ゲーム素材の差し替え、実装、mainへのマージ、量産は未実施。ゲーム実行テストは対象外。既存の未公開ゲーム変更は元の作業ツリーに保全。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L32)
- 承認が必要な事項: サヒルの顔・衣装・構図・水の見せ方、およびイオネとイグニスとの画風の統一感。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L33)

指示の要求

- ローカルのAGENTS.md、ART_DIRECTION.md、イオネとイグニスの完成稿の所在を確認する。既存成果を保全し、共有可能な作業ブランチに保存する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L11)
- 両完成稿を実画像で参照し、水属性★6を1体試作する。画風を統一し、顔・衣装・構図・能力表現は独自に設計する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L12)
- 3体の全身と顔の比較画像を提出する。承認までゲームへの反映や量産は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L13)
- 参照画像が利用できない場合は生成せず報告する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L14)
- 作業ブランチとコミット、画像パスを報告する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L15)

## TASK-002 — サヒルの完成度改善

- 指示時点の状態　改稿提出済み・採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L35)、[`0cd07f6`](https://github.com/AGgameboy/astral-code/commit/0cd07f6)、[`cb9dc4b`](https://github.com/AGgameboy/astral-code/commit/cb9dc4b)、[`651625b`](https://github.com/AGgameboy/astral-code/commit/651625b)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 指示ID: TASK-002 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L37)
- 状態: 承認待ち [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L38)
- 実施内容: main の指示（651625b）を確認し、イオネとイグニスの完成稿、およびサヒルの元案を画像参照に指定して改稿を1枚制作した。サヒルの褐色の肌、顔立ち、白い前髪を含む短い巻き髪、陶製封印盤を引き継いだ。片膝を引き上げる姿勢に変え、封印… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L39)
- 成果物パス: [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L40)
- ブランチ・コミット: task/001-water-art-study / 画像・比較資料 cb9dc4b。本報告は後続コミットに記録。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L44)
- 検証結果: 改稿は1402×1122のRGBA PNG。アルファ値の範囲は0〜255で、不透明に近い輪郭は画像内に収まる。明背景と暗背景で、顔立ち・線画・彩色・質感・構図を参照2点および元案と目視比較した。暗背景ではズボンの青紫の面と水の明るい反射… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L45)
- 未実施・問題点: ゲーム反映、mainへのマージ、他属性の量産は承認待ち。ゲーム内の表示検証は対象外。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L46)
- 承認が必要な事項: サヒル改稿の採否。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L47)

指示の要求

- task/001-water-art-study の制作基準、参照画像、報告を引き継ぐ。既存の試作を保全し、別名で改稿1枚を制作する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L19)
- イオネとイグニスを毎回実画像参照する。サヒルの顔立ち、肌色、髪型、陶製封印盤という固有設定は維持する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L20)
- 現状は水の表現が薄く、直線的な脚の構図と日常的な靴・ズボンが★6の特別感を弱めている。水を透明な流体と鋭い反射面の組み合わせで描き、封印盤から前後へ流れる立体的な構成にする。顔と手元を主役にし、衣装の固有意匠と動きのある姿勢を改善する。単純な装飾増… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L21)
- 暗背景でズボンと水の暗部を分離し、縮小時の顔・輪郭の視認性を確認する。元案と改稿、イオネ・イグニスとの全身・顔比較を提出する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L22)
- WORK_REPORT.md に追記し、画像と報告をGitHubの共有ブランチへpushする。ブランチ・コミット・パスを報告する。承認までゲーム反映、mainへのマージ、他属性の量産は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L23)

## TASK-003 — キャラクター訴求力の基準追加とサヒル再設計

- 指示時点の状態　完成稿提出済み・人体整合性のため採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L49)、[`af74f87`](https://github.com/AGgameboy/astral-code/commit/af74f87)、[`d7f45de`](https://github.com/AGgameboy/astral-code/commit/d7f45de)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：承認待ち [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L51)
- 実施内容：main の指示（d7f45de）を取り込み、[制作基準](ART_DIRECTION.md#キャラクターの訴求力)に想定顧客、年齢に応じた演出、個別の魅力、多様性の方針を追記。イオネとイグニスの実画像をラフと完成稿の両方に参照として使用… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L52)
- ラフ比較：左のAは両足接地で威厳があり、封印盤を独立して見せやすい。右のBは軸足と後ろ足の役割が異なり、視線、衣装、封印盤を回す手、水の流れから能力を扱い慣れた余裕が伝わるため採用した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L53)
- 成果物：[ラフ2案](art-direction/reviews/task-003/sahil-roughs.png) / [完成稿（透過PNG）](art-direction/reviews/task-003/sahil-water-six-fi… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L54)
- 自己評価 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L55)
- 検証：完成稿は1312×1199のRGBA PNG。アルファ値は0〜255で、不透明に近い輪郭は画像内に収まる。元案、前稿、参照画像に差分がないことを確認した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L61)
- ブランチ・コミット：task/001-water-art-study / 制作基準・画像 af38bda。この報告は後続コミットに記録。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L62)
- 承認待ち：完成稿の採否。ゲーム反映、mainへのマージ、量産は承認後の対象。ゲーム内表示は未検証。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L63)

指示の要求

- task/001-water-art-study の最新成果を引き継ぎ、ART_DIRECTION.md に以下の共通方針を追記する。既存基準を保全する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L27)
- 主な想定顧客を男性のソーシャルRPGプレイヤーとする（市場調査済みという意味ではない）。所有したい、使いたい、憧れる魅力を優先する。色気は露出の増加ではなく、表情、視線、姿勢、体格、衣装、余裕、構図、能力の演出で表現する。成人キャラクターに限り成熟… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L28)
- 男性は格好良さ、強さ、知性、威厳、色気などから個別の魅力を選ぶ。女性は美しさ、可愛さ、強さ、知性、色気などから個別に選ぶ。性別で体型や性格を固定せず、年齢、体格、種族、職業、表情、構図の多様性を維持する。画風の統一と人物の個性を両立する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L29)
- サヒルは成人男性として、現改稿の細い足首、靴、膝の曲げ方、重心、脚と胴のバランスを再設計する。肩、腰、太腿、ふくらはぎ、足の接地または浮遊時の力の方向を自然にする。過剰な筋肉化は禁止。余裕ある表情と視線、能力を自在に操る姿勢、洗練された衣装で魅力を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L30)
- 構図の異なるラフ2案（安定した威厳／動きと余裕）を比較し、最も訴求力が高い案を完成稿1枚にする。イオネとイグニスを実画像参照し、過去稿も保全する。水の視認性はTASK-002の改善を維持する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L31)
- 全身・顔・96px縮小・明暗背景比較を提出し、魅力、身体構造、構図、画風、★6の特別感を自己評価する。WORK_REPORT.mdに追記し共有ブランチへpushする。承認までゲーム反映、mainへのマージ、量産は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L32)

## TASK-004 — サヒルの人体・衣装・構図の整合性修正

- 指示時点の状態　提出済み・採用保留・追加生成停止
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L65)、[`2cd4982`](https://github.com/AGgameboy/astral-code/commit/2cd4982)、[`d710311`](https://github.com/AGgameboy/astral-code/commit/d710311)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：承認待ち [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L67)
- 実施内容：main の指示（d710311）を取り込み、TASK-003のB完成稿を基礎に、前稿およびイオネ・イグニスの実画像を参照した。画面右側の軸足で受ける構図を引き継ぎ、後ろ足を接地面に近づけ、胴のひねりと膝の屈曲を緩めた。顔、巻き髪と白い前… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L68)
- 成果物：[人体ラフ](art-direction/reviews/task-004/01-anatomy.png) / [衣装ラフ](art-direction/reviews/task-004/02-costume.png) / [彩色確認稿](… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L69)
- 検証：人体ラフで肩線と骨盤線の差、胸郭から腰のつながり、膝とつま先の向き、軸足の足裏と荷重線を確認。衣装ラフでは襟、胸の前合わせ、腰ベルト、後方へ流れる裾、曲げた膝周辺のしわを照合した。完成稿は水を画面右の空間へ回し、膝と足首が隠れないことを明暗背… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L70)
- 残る違和感と検証範囲：段階ごとに前段の画像を使って編集した。生成編集は関節座標を固定する機能を持たず、部位は各稿を並べて目視照合した。人体・衣装ラフでは後ろ足のつま先が床に触れて見える。床を抜いた完成稿ではつま先が軽く浮いても見え、接地の印象には差… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L71)
- 制作基準：[人体→衣装→彩色→演出→最終検査](ART_DIRECTION.md#人体から演出までの制作工程)を全キャラクター共通の工程として追記。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L72)
- ブランチ・コミット：task/001-water-art-study / 制作基準・画像 c7a01bc。この報告は後続コミットに記録。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L73)
- 承認待ち：修正完成稿の採否。ゲーム反映、mainへのマージ、量産は承認後の対象。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L74)

指示の要求

- TASK-003のB採用完成稿を基礎とし、顔、髪、肌、衣装意匠、封印盤、水の魅力を維持する。過去稿は保全する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L36)
- AG指摘：足の向き、服の向き、上半身の向きが噛み合わない。肩・胸郭・骨盤の向き、脊柱のひねり、股関節から膝・足首・つま先への連続性、軸足と重心、カメラの遠近を一体として再設計する。方向を機械的に揃えるのではなく自然なひねりを成立させる。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L37)
- まず衣装・水なしの非性的な人体マネキンまたは骨格ラフを制作し、肩線・骨盤線・関節・接地面・重心を確認する。次に衣装ラフを重ね、襟・前合わせ・ベルト・裾・しわが人体と動作、風や慣性に整合するか確認する。最後に彩色・水を追加する。水で関節の破綻を隠さな… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L38)
- Bの構図が自然に成立しない場合は、魅力を維持しつつポーズを変更する。完成稿1枚と骨格ラフ、衣装ラフ、前後比較、明暗背景・96px比較を提出する。イオネ・イグニスを実画像参照する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L39)
- ART_DIRECTION.mdに全キャラクター共通の人体→衣装→彩色→演出→最終検査の工程を追記する。生成ツールが段階的編集に対応しない場合はその制約を報告し、別ラフとの比較検証を行う。検証していない内容を合格としない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L40)
- WORK_REPORT.mdに検証結果と残る違和感を記録し、共有ブランチにpushする。承認までゲーム反映・mainへのマージ・量産は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L41)

## TASK-005 — 女性★6の制作優先・生成予算管理

- 指示時点の状態　提出済み・採用候補・追加生成なし
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L76)、[`ed8e514`](https://github.com/AGgameboy/astral-code/commit/ed8e514)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：提出済み・採否保留 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L78)
- 実施内容：main の指示（7580cc7）に従い、既存ユニット定義の風属性★6「疾風弓姫シルフィ」を使用。空中遺跡を調査する成人の弓手として描いた。イオネとイグニスの実画像を参照し、完成稿を1回生成。比較画像は3枚の既存画像を合成した。生成回数は… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L79)
- 成果物：[透過PNG](art-direction/reviews/task-005/sylphy-wind-six.png) / [画風比較](art-direction/reviews/task-005/style-comparison.jpg… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L80)
- 検査：1086×1448のRGBA PNGでアルファ値は0〜255。不透明に近い輪郭は画像内。明瞭な視線、弓、風の流れを確認。太腿から足首までの線と立ち姿は追える。左右の靴は同じ編み上げ構造と厚底に見えるが、正面寄りと側面寄りの角度差があり、つま先… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L81)
- ブランチ・コミット：task/001-water-art-study / 制作基準・画像 fa2c671。この報告は後続コミットに記録。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L82)
- 保留：追加生成なし。サヒルの全成果と参照画像が前回のコミットから変わっていないことを確認。サヒルは凍結中。シルフィの採用とゲーム反映、mainへのマージは承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L83)

指示の要求

- サヒルは全成果を保全して凍結する。追加生成・修正・採用・ゲーム反映は禁止。AGの明示指示まで再開しない。過去TASKの他属性制作禁止は本TASKの試作に限り解除する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L45)
- task/001-water-art-study の最新制作基準とイオネ・イグニス実画像を引き継ぐ。ART_DIRECTION.mdに以下の効率方針を追記する。従来の段階別画像生成必須ルールは廃止し、内部設計・目視検査に置き換える。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L46)
- 新規キャラクターは原則完成稿の画像生成1回。追加修正は最大1回かつAGまたは監督チャットの明示指示時のみ。自動再生成、複数ラフ生成、段階ごとの生成、不要な比較資料は禁止。不合格は保留し次へ進む。画像生成回数と利用枠が確認できる場合のみ消費量を報告す… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L47)
- 初回プロンプトで人体の左右の太腿・ふくらはぎ・足首・手足の比率、同一の靴の長さ・幅・厚み・形状、衣服のサイズ・縫い目・関節・重心・遠近・装飾の整合性を指定する。意図的な非対称と描画破綻を区別する。エフェクトで隠さない。生成後に一括目視検査し、問題は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L48)
- 今回は風属性★6の成人女性1体を制作する。仮称・職業は既存設定を確認して整合させる。未確定なら風を操る遺跡探索者を仮案とする。魅力的な顔、視線、洗練された衣装、自然な体型と優雅で読みやすい構図を優先し、単純な露出増加や既存2体の顔・衣装・ポーズの流… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L49)
- 提出は透過PNG完成稿1枚、既存画像を合成した簡潔な比較1枚（新規画像生成不要）、短い検査報告のみ。生成1回で停止し、問題があっても勝手に再生成しない。WORK_REPORT.mdに記録し共有ブランチへpush。承認までゲーム反映・mainへのマー… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L50)

## TASK-006 — 光属性★6の成人女性制作

- 指示時点の状態　取消・実行停止（TASK-007で置換）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L85)、[`294b3b1`](https://github.com/AGgameboy/astral-code/commit/294b3b1)、[`b0adc73`](https://github.com/AGgameboy/astral-code/commit/b0adc73)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：提出済み・採用承認待ち [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L87)
- 実施内容：main の指示（b0adc73）に従い、既存の通常★6「聖騎士アステル」（光属性、固有技「聖域展開」）を採用。イオネ・イグニスの実画像と既存のアステルの立ち絵を参照し、成人の聖騎士として完成稿を1回生成した。星の髪飾り、剣、守護のモチー… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L88)
- 成果物：[透過PNG](art-direction/reviews/task-006/aster-light-six.png) / [イオネ・イグニスとの明暗背景比較](art-direction/reviews/task-006/style-co… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L89)
- 検査：1024×1536のRGBA PNGでアルファ値は0〜254。顔、剣先、両足と光の主要部は画面内。肩から肘と手首、膝から足首、衣装の縫い目と布の重なりを目視。前後にずらした両足と同型に見える短靴を確認したが、遠近差と布に隠れた太腿の正確な寸法… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L90)
- 制作基準：[将来の限定★6](ART_DIRECTION.md#将来の限定6)の方針を追記。制作対象は通常★6のアステル1体。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L91)
- 共有ブランチ：task/001-water-art-study。サヒル、シルフィ、参照画像は保全。ゲーム反映とmainへのマージは承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L92)

指示の要求

- サヒル凍結、シルフィ採用候補を維持。既存成果を保全し、両者の追加生成は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L54)
- TASK-005の生成予算と一括検査を継続。イオネ・イグニスの実画像を参照し、光属性★6の成人女性を完成稿1回のみ生成する。既存ユニット定義を確認し、設定との整合性を保つ。設定が未確定なら聖律教団の光を操る聖術師を仮案とする。既存設定と衝突する場合… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L55)
- シルフィの格好良い軍装系とは対照的に、可愛さ、美しさ、優雅さ、柔らかな表情、透明感を主軸にする。成人らしい上品な色気は視線・仕草・自然なシルエットで表現する。露出の増加だけに頼らない。白・淡金・光の屈折を候補とし、重装甲や過剰な金具、巨大な円形エフ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L56)
- 将来の限定★6は可愛さ・成人の上品な色気・美しさ・神秘性を兼ね備えたゲームの象徴として別途検討する。始祖リリンの魅力の構成を参考にするが外見は模倣しない。今回は通常★6のみ、限定の生成や設計作業は行わない。この方針を制作基準に短く記録する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L57)
- 透過PNG1枚、既存画像との合成比較1枚、簡潔な検査報告のみ提出。追加生成なし。WORK_REPORT.mdに記録し共有ブランチへpush。承認までゲーム反映・mainへのマージは禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L58)

## TASK-007 — 旧キャラクター設定の完全撤廃・新規制作

- 指示時点の状態　基準更新完了・生成停止条件適用済み
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L94)、[`ee7671b`](https://github.com/AGgameboy/astral-code/commit/ee7671b)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：制作基準の更新完了。新規光属性の制作は停止条件により保留。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L96)
- 実施内容：main の最新指示（a438b63）に従い、[制作基準](ART_DIRECTION.md)と[作業指示](AGENTS.md)を更新。旧設定の継承指示を無効にし、旧成果を新規設計の参照対象から外した。世界観と6属性を維持し、イオネ・イ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L97)
- 生成と検証：TASK-006は中止扱い。生成済みの[アステル透過PNG](art-direction/reviews/task-006/aster-light-six.png)と比較画像は保全した。今回の画像生成は0回。新規稿の採点・人体検査は未実… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L98)
- 共有ブランチ：task/001-water-art-study。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L99)

指示の要求

- TASK-006を中止する。旧ユニット定義、名前、性別、容姿、職業、衣装、武器、能力、固有技、所属を新規キャラクターの設計根拠にしない。既存キャラ一覧を参照して新キャラを設計することも禁止。旧データは破壊せず隔離扱いとし、ゲームコードの削除・変更は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L62)
- イオネとイグニスの実画像は線画・彩色・透明感など画風の参考にのみ使用し、人物設定や構図を継承しない。サヒル、シルフィ、アステル等の旧設定由来の作品は保留し、再生成しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L63)
- ART_DIRECTION.mdおよびAGENTS.mdの旧設定継承指示を無効化し、今後は完全新規のキャラクターを設計する。世界観と属性システムは維持する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L64)
- 今回は光属性の成人女性を完全新規で1体設計・生成する。名前、職業、能力、衣装、構図は白紙から考案する。可愛さ、美しさ、上品な色気、独自性、所有欲を優先。通常★6を目標とするが不合格なら保留。限定制作は後日。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L65)
- 評価配点：人物の魅力30、所有欲25、独自性15、構図演出15、描画品質10、画風統一5。通常★6は85以上、限定★6は95以上かつAG承認必須。人体破綻は点数に関係なく不合格。点数は主観評価であり正式採用はAGが決める。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L66)
- 生成は最大1回、追加生成なし。人体・衣装・靴の左右整合性を一括検査。完成PNGと簡潔な報告のみ。既にTASK-006で生成済みなら保全して報告し、利用枠節約のため今回の追加生成はせず停止する。WORK_REPORT.mdに記録し共有ブランチへpus… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L67)

## TASK-008 — 完全新規の光属性女性・人物魅力優先

- 指示時点の状態　不採用・AG評価0/100（Codex自己評価84/100）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L101)、[`b15e9c1`](https://github.com/AGgameboy/astral-code/commit/b15e9c1)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：提出済み・通常★6の自己評価基準に1点届かず保留。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L103)
- 制作：main の指示（b246ced）に従い、微笑みと視線を起点に成人女性を白紙から設計。片膝をつく構図、深い赤紫と翡翠色、ガラスの折り扇を決めた後、昼光をガラスに蓄えて解放する「採光工ネメア」と設定した。イオネとイグニスは画風だけに参照し、完成… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L104)
- 成果物：[透過PNG](art-direction/reviews/task-008/nemea-light-six.png) / [制作基準](ART_DIRECTION.md#キャラクターデザイン)。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L105)
- 検査：1402×1122のRGBA PNG。アルファ値は0〜255で、不透明に近い輪郭は画面内。左右の膝から足首と接地、袖口と手のつながり、衣装の縫い目を目視確認。明白な人体破綻は見当たらない。後ろ足の靴は膝と角度で一部が隠れ、左右のつま先や留め具… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L106)
- 自己評価：人物の魅力26/30、所有欲20/25、独自性13/15、構図演出13/15、描画品質8/10、画風統一4/5。計84/100。微笑みと色彩は印象に残る一方、扇の映り込みが顔への視線を分散させ、縮小時の輪郭に課題がある。最終判断はAG。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L107)
- 共有ブランチ：task/001-water-art-study。旧成果は保全。採用、ゲーム反映、mainへのマージは承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L108)

指示の要求

- TASK-007の旧設定継承禁止を恒久維持する。今回の生成停止条件は解除し、完全新規の成人女性を1体だけ生成する。旧キャラ一覧・旧立ち絵・アステル等を参照しない。イオネとイグニスは画風のみ参照。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L71)
- 人物の魅力を最初に設計し、次に作品としての構図・衣装・色彩、最後に光属性の能力・名前・職業を決める。ART_DIRECTION.mdの職業先行の記述はこの優先順位に修正する。職業の典型的な立ち絵にしない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L72)
- 通常★6目標。可愛さ、美しさ、成人の上品な色気、神秘性、記憶に残る顔と独自のシルエットを重視。光属性だから白金の騎士や聖職者にする必要はない。色・モチーフ・構図は自由に考案し、直立の武器持ちポーズ、過剰な装飾、汎用魔法陣を避ける。人物と演出を一体化… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L73)
- 画像生成は完成稿1回のみ。追加生成禁止。透過PNG1枚と簡潔な報告を提出し、既定の100点配点で自己評価する。通常85以上、限定95以上、人体破綻は不合格。点数を水増ししない。AG承認まで採用・ゲーム反映・mainマージ禁止。限定制作は後日。共有ブ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L74)

## TASK-009 — 光属性女性の方向性刷新

- 指示時点の状態　提出済み・人物改善・演出不足で採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L110)、[`c394d1c`](https://github.com/AGgameboy/astral-code/commit/c394d1c)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：提出済み・AGの採用判断待ち。ネメアは不採用として保全。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L112)
- 制作：main の指示（8523893）に基づき、新規の成人女性「光折りのエリア」を設計。淡金の髪と穏やかな視線を起点に、黒地と白い裾の幻想衣装、指先で折り畳んだ光に腰掛ける全身構図にした。実画像はイオネとイグニスを画風にのみ使用し、監督チャットの… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L113)
- 成果物：[透過PNG](art-direction/reviews/task-009/elia-light-six.png)。制作基準に今回の光属性方針と、属性の視覚的明瞭さ・指定遵守の必須条件を追記。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L114)
- 検査：1402×1122のRGBA PNG。アルファ値は0〜255で主な輪郭は画像内。目視で膝と足首のつながり、同型に見える靴と衣装の重なりを確認し、明白な人体破綻は見当たらなかった。手の一部は光片と重なり、指の全形は追えない。明暗背景と96pxで… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L115)
- 自己評価：人物の魅力26/30、所有欲22/25、独自性12/15、構図演出13/15、描画品質9/10、画風統一4/5。計86/100で通常★6の点数基準を満たす。浮遊座位と配色は指定に沿うが、一部で光片と布の形が似て見える。最終判断はAG。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L116)
- 共有ブランチ：task/001-water-art-study。既存成果を保全。ゲーム反映とmainへのマージは承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L117)

指示の要求

- ネメアは不採用、保全のみ。旧キャラ・ネメアの設定や容姿を継承せず完全新規の成人女性1体を制作。通常★6目標85点、限定95点は維持。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L78)
- AGの今回の光属性の指定：金髪または淡金・プラチナ系、明るく透明感のある肌、神秘的で華やかな幻想衣装。脚（太腿を含む）や胸元、肩などの素肌を適度に見せる成人向けの上品なデザイン。軍服、秘書風、全身を覆う制服、赤毛・褐色を今回の案では避ける。他属性や… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L79)
- 参考作品の教祖クロウリー、神才マクスウェル、オリジン：マキナから抽象化した特徴：黒の深い面と白・金の明快な対比、繊細で鋭い線、明瞭なセル影、人物の顔と全身が主役、髪・布・光が一体となった密度と余白、神秘的な光の造形、優雅な座位・浮遊または躍動的な構… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L80)
- 画風参照はイオネ・イグニスのみ。今回の指定を優先し、人物の魅力と光属性の視覚的明瞭さを最優先。人体、靴、衣装の左右整合性を確認。過剰な装飾や汎用円形エフェクトに頼らない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L81)
- 生成前に短い文章で設計を内部確認し、完成稿1回のみ生成。追加生成なし。PNGと簡潔な報告のみ。自己採点は採用判断と分離し、AGの評価を優先。属性の視覚的明瞭さ・指定遵守を合否の必須条件に追加。ART_DIRECTION.mdに今回の方針を記録。共有… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L82)

## TASK-010 — エリアの最高レア演出強化

- 指示時点の状態　実行待ち（最新指示）
- 実装・制作の根拠　当時の指示は実行待ち。独立した完了根拠なし
- 実機判定　実機合格の独立記録なし

指示の要求

- TASK-009のエリア完成PNGを実画像参照し、顔・髪・体型・衣装・素肌のバランスを維持。別人化や旧設定の復活は禁止。編集生成は1回のみ、追加生成なし。元稿保全。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L86)
- AG評価：人物は格段に改善したが周囲が淡白で★5相当。美人だけでなく強さと神秘性が必要。能力の光を折るという固有性を、前景・中景・後景にまたがる大きな屈折光の造形、黒い面と白金の強い対比、細密な光学的意匠、大小のリズム、光源と影、奥行きで表現。人物… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L87)
- 参考のクロウリー4枚から抽象化：日常衣装の人物中心から、能力を象徴する立体的な光の造形と威厳、さらに限定では空間全体に物語を感じる構図へ。通常★6でも十分な密度・強さ・神秘性が必要。限定95点以上、通常85点以上は維持。参考画像の固有意匠やポーズを… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L88)
- ART_DIRECTION.mdの過剰装飾回避を、意味のない装飾を避けるが最高レアに必要な演出密度は確保する、と修正。全属性に適用。自己評価は参考のみ、AG判断優先。完成PNGと短い報告のみ、共有ブランチpush、WORK_REPORT.md追記。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L89)

## TASK-011 — 全キャラクター再設計・多様性の確立

- 指示時点の状態　構成案提出済み・修正待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L119)、[`43c0c46`](https://github.com/AGgameboy/astral-code/commit/43c0c46)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：初期24体の構成案を提出。AG承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L121)
- 実施内容：main の最新指示（6f6e5af）に従い、[初期24体の新規構成](ART_DIRECTION.md#初期24体の新規構成task-011承認前)を制作基準に追記。★3〜★6の各枠に仮称、人物像、姿勢と輪郭、固有能力と見せ場を記載した… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L122)
- 検証：6属性×4レアリティの全24枠と仮称に重複なし。女性15・男性5・性別不定または非人間型4。属性に種族を固定せず、未成年2枠の描写は日常・作業の仕草とした。戦闘能力は設計案であり、動作とバランスは未検証。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L123)
- 保全：既存全作品を★6採用対象外とし、素材は保全。TASK-010の成果・報告は共有ブランチに見当たらず、着手しなかった。今回の画像生成は0回。正式採用、降格、ゲーム反映、mainへのマージは未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L124)
- 共有ブランチ：task/001-water-art-study。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L125)

指示の要求

- イオネ、イグニス、サヒル、シルフィ、アステル、ネメア、エリアを含む既存全作品を★6採用対象から外す。素材は保全し、正式採用・降格・ゲーム反映は行わない。旧人物設定の継承禁止。画風参考と採用基準を区別する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L93)
- TASK-010が実行中または完了なら成果を保全し、追加生成しない。未着手なら停止。今回は画像生成0回。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L94)
- 初期24体の新規構成案を文章の表で提出。女性を過半数とし、暫定15女性・5男性・4性別不定または非人間型を目安とする。老若男女、人間、神話的存在、魔族、精霊、機械生命、幻獣などを組み合わせ、年齢・体格・種族・シルエット・魅力・能力・構図を多様化する… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L95)
- 6属性×4レアリティの既存システムを維持し、各枠の新規コンセプト、固有能力、視覚的魅力、最高レアの演出差を簡潔に提案する。通常★6は85以上、限定★6は95以上かつAG承認。人物だけでなく能力の強さ、神秘性、独自性、作品全体の完成度を重視。限定制作… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L96)
- ART_DIRECTION.mdに反映し、WORK_REPORT.mdに報告して共有ブランチへpush。AG承認前の画像生成・ゲーム反映・mainマージ禁止。過去指示と衝突する場合は本指示優先。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L97)

## TASK-012 — 初期24体の訴求力と年齢構成の再調整

- 指示時点の状態　改訂案提出済み・正式承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L127)、[`7b951e0`](https://github.com/AGgameboy/astral-code/commit/7b951e0)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：改訂案を提出。AG承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L129)
- 実施内容：main の最新指示（e4281d4）に従い、[24体構成表](ART_DIRECTION.md#初期24体の新規構成task-012承認前)を更新。★6は若い成人女性5体と老成の空棲幻獣1体。女神・半神・機械生命・人造神・幻獣それぞれの… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L130)
- 構成確認：6属性×★3〜★6の24枠と仮称に重複なし。女性15（若い成人10、少女3、老年2）、男性5（少年・青年3、壮年・老年2）、性別不定・非人間型4。未成年4体は遊びや日常の非性的な描写とした。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L131)
- 戦闘との整合：index.html の resolve、active、skillKinds を静的に確認。同一枠の同属性パネル2枚・4枚、単一の敵、共有HP、被ダメージ軽減、攻撃の遅延、手札変換に沿って能力を改訂。位置変更、列攻撃、個別HPは前提か… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L132)
- 共有ブランチ：task/001-water-art-study。画像生成0回。既存画像、ゲームコードは保全し、ゲーム反映とmainへのマージは承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L133)

指示の要求

- TASK-011の24体案を改訂する。女性15、男性5、性別不定・非人間型4を暫定維持。女性は若い成人10、少女3、成熟・老年2を目安、男性は少年・青年3、壮年・老年2を目安とする。未成年は非性的表現のみ。年齢だけで魅力を決めない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L101)
- 現案の★6女性が全員29歳以上で、測師・標本師・採集者等の職業先行が再発している。人物や存在そのものの魅力、神話的な格、固有の象徴、能力の強さ、作品全体の構図を優先。女神、英雄、機神、幻獣、魔族等を自由に組み合わせ、日常職業や道具の説明に偏らない。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L102)
- 6属性×4レアリティの24枠を維持。各枠に仮称、年齢層・種族、魅力、象徴的な外見、能力、構図を簡潔に記載。★6は特に神秘性・強さ・所有欲・演出密度を具体化する。通常85以上、限定95以上、AG承認必須。旧キャラ設定継承禁止、既存画像全て★6採用外を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L103)
- 能力案は現行のパネル戦闘と整合するか確認し、移動・列攻撃等の未確認機能を前提にしない。未検証事項を明記。今回は文章のみ、画像生成0回。ART_DIRECTION.mdの構成案を更新しWORK_REPORT.mdに記録、共有ブランチへpush。AG承… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L104)

## TASK-013 — 新規光属性★6の試作・最高レア演出検証

- 指示時点の状態　取消・TASK-014で置換
- 実装・制作の根拠　TASK-014で置換
- 実機判定　実機合格の独立記録なし

指示の要求

- TASK-012の白昼の双貌ミレフ（21歳の女性半神）を暫定候補として完成イラスト1枚のみ試作する。本指示は試作のみ許可し、24体構成の正式承認や採用を意味しない。旧キャラの設定・容姿は継承しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L108)
- 淡金髪、透明感ある肌、魅力的な顔、脚・肩・胸元を適度に見せる幻想衣装、黒・白・金の強い対比を今回の光属性の方向性とする。軍服・秘書風を避ける。白い面は固有の象徴として顔を隠さず配置。神聖な正午の光を自在に操る半神の威厳、強さ、神秘性を表現。人物と前… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L109)
- 既存作品は全て★6採用外。イオネ等は線・彩色の参考のみで、演出密度の上限にしない。人体・衣装・靴の左右整合、属性明瞭性、指定遵守を一括検査。通常85点以上、限定95点以上、AG承認必須。自己評価は参考のみ。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L110)
- 生成は1回のみ、ラフ画像や追加生成禁止。透過PNGと簡潔な報告を提出し共有ブランチへpush、WORK_REPORT.mdに記録。ゲーム反映・mainマージ・他キャラ生成は禁止。戦闘能力の実装・バランス検証は今回対象外。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L111)

## TASK-014 — 外見年齢を軸とした全24体の再設計

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　独立報告なし。構成検討はTASK-015参照
- 実機判定　実機合格の独立記録なし

指示の要求

- TASK-013を停止。生成済みなら保全のみ。旧構成を白紙から再設計し、設定年齢と外見年齢を分離する。神族・エルフ・機械等の長寿と外見は独立。最高レアに成人限定を設けない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L115)
- 初期24体は女性15、男性5、その他4を目安とし、外見は子供2、高校生相当10、若い成人6、中年・老年2、人間換算不可4を暫定目安とする。年齢不詳も可。未成年または未成年に見える人物は設定年齢にかかわらず非性的な衣装・構図・表現とする。成人に見える… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L116)
- 6属性×4レアリティを維持。通常★6にも高校生相当の少年少女や神話的存在を配置し、可愛さ、美しさ、強さ、神秘性、独自性を重視。全員を成熟した顔・体格にしない。旧キャラ設定継承禁止。通常85点以上、限定95点以上、AG承認必須。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L117)
- ART_DIRECTION.mdとAGENTS.mdの矛盾する旧指示を更新し、24体の改訂表を提出する。今回は画像生成0回。WORK_REPORT.mdに記録し共有ブランチへpush。AG承認まで画像生成・ゲーム反映・mainマージ禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L118)

## TASK-015 — 女性比率75％への構成変更

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L135)、[`a769e36`](https://github.com/AGgameboy/astral-code/commit/a769e36)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：AG承認済みの人数配分を反映し、24体の構成案を提出。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L137)
- 実施内容：main の指示（9082de8）に従い、共有ブランチのTASK-012構成表にTASK-014の外見年齢方針とTASK-015の人数配分を反映。水★4と闇★5の幻獣を女性型とし、闇★3を女性の「影袋のヨナ」に変更した。各枠に設定年齢と外… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L138)
- 検証：6属性×★3〜★6の全24枠と仮称に重複なし。女性18（75％）、男性4、性別不定・非人間型2。外見は子供2、高校生相当10、若い成人6、中年・老年2、人間換算不可4。水・光・闇の★6に高校生相当を配置した。市場の画像別年齢分布は未検証で、外… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L139)
- 成果物：[24体の構成表](ART_DIRECTION.md#初期24体の新規構成task-015承認前) / [作業指示](AGENTS.md)。共有ブランチは task/001-water-art-study。画像生成0回。ゲーム反映とmain… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L140)

指示の要求

- TASK-014の年齢多様化方針を維持し、初期24体の性別構成を女性18、男性4、性別不定・非人間型2に変更する。AG承認済みの人数配分。女性型の神族・機械・精霊等も女性枠に含め、種族の多様性を維持する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L122)
- 外見年齢の暫定目安はTASK-014を維持するが、市場の画像別年齢分布は未検証であり確定値としない。最高レアにも高校生相当の外見を採用可能。未成年または未成年に見える人物は非性的に描く。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L123)
- 6属性×4レアリティを維持し、ART_DIRECTION.md、AGENTS.md、24体構成表を更新。TASK-014と矛盾する性別人数指定は本指示で置換。画像生成0回、ゲーム反映・mainマージ禁止。WORK_REPORT.mdに記録し共有ブラ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L124)

## TASK-016 — 若々しい外見の光属性★6試作

- 指示時点の状態　保留（TASK-017優先）
- 実装・制作の根拠　TASK-017を優先して保留
- 実機判定　実機合格の独立記録なし

指示の要求

- TASK-015のミレフを暫定候補として新規完成稿1枚を試作する。試作のみ許可し、全24体の正式承認とはしない。設定121歳、外見は高校生相当。年齢変更だけでなく顔立ち、体格、表情、衣装、構図を若々しい非性的なデザインとして再設計する。TASK-0… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L128)
- 可愛さ、美しさ、神秘性、強さを重視。白い面と正午の光を固有象徴とし、顔を隠さず、黒白金の対比、繊細な線、透明感、前中後景の光と衣装の一体化、全身構図で最高レアの存在感を作る。既存作品の固有意匠は複製しない。イオネ等は画風のみ参照。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L129)
- 生成1回のみ。自動再生成禁止。人体・衣装・属性・構図を一括検査し、通常85点以上かつAG承認を採用条件とする。透過PNGに加え既存画像の縮小変換だけで長辺800px以下のJPEGレビュー画像を作成し、パスを報告する。WORK_REPORT.mdに記… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L130)

## TASK-017 — 旧ソシャゲ画風を維持した通常★6演出の強化

- 指示時点の状態　提出済み・採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L152)、[`fd95df5`](https://github.com/AGgameboy/astral-code/commit/fd95df5)、[`afd3847`](https://github.com/AGgameboy/astral-code/commit/afd3847)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：光属性の新規候補「暁写しのテリゼ」を提出。通常★6の採用は保留。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L154)
- 実施内容：main の TASKS.md に従い、設定・外見とも23歳の人間の女性として白紙から設計。ネリカ・オルネアの鋭い黒線、黒ベタ、セル塗りを基盤とした。三つの小窓を持つ掌を固有の象徴とし、陶版を押す動作を起点に、後景の光の彫像と手前の投影を… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L155)
- 生成回数：完成稿1回、追加生成0回。既存作品の再生成なし。JPEGは原本から縮小変換。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L156)
- 成果物：[完成原本PNG](art-direction/reviews/task-017/original.png) / [確認用JPEG](art-direction/reviews/task-017/preview.jpg) / [使用プロンプ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L157)
- 検証：原本は1480×1062のRGBA PNG、生成ファイルとバイト一致、アルファ範囲は0～255。JPEGは1024×735、232,343バイト。原寸と白・暗色背景、長辺96pxで目視。両足と顔が収まり、両靴は遠近差を除いて同型に見える。陶版… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L158)
- 自己評価：84/100（人物の魅力26/30、所有欲20/25、独自性14/15、構図演出12/15、描画品質8/10、画風統一4/5）。版から掌と投影へつながる仕組みは読めるが、巨大な掌が人物より目立ち、前景の投影は平面的。指定した外周6%の余白… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L159)
- 共有ブランチ：`task/001-water-art-study`。ディバインゲートの参考画像と切り抜きはローカル保管。ゲーム反映・mainへのマージは未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L160)

指示の要求

- 新しいチャットで確立したネリカ・オルネアの画風プロンプトを基盤に、完全新規の光属性通常★6候補を1体制作する。若々しい成人女性を今回の暫定対象とし、既存キャラの設定・意匠は継承しない。人物の魅力、神秘性、所有欲を優先する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L135)
- 鋭い黒線、大胆な黒ベタ、明瞭なセル塗り、鮮やかな属性色を維持。オルネアの平面的な演出を改善し、固有象徴、細密な紋様、局所的な発光・透明感、大小の造形と前中後景の重なりで格を高める。顔の視認性を維持し、金属光沢や均質なグラデーションに戻らない。切り抜… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L136)
- 生成は1回のみ。既存作品の再生成禁止。通常85点以上かつAG承認を採用条件とする。完成原本PNG、長辺1024px・500KB以下目安のpreview.jpg、prompt.txt、references.txtを共有ブランチに保存し、WORK_RE… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L137)

## TASK-018 — 人物と演出の一体化・画風の固定

- 指示時点の状態　提出済み・採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L162)、[`96e7ec4`](https://github.com/AGgameboy/astral-code/commit/96e7ec4)、[`40b849a`](https://github.com/AGgameboy/astral-code/commit/40b849a)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：闇属性の通常★6候補「夜目のルヴィエ」を提出。採用は保留。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L164)
- 実施内容：設定・外見ともに24歳の成人女性。振り返って袖を払う動作から能力「夜目の帳」が始まる。瞼をかたどった袖の刺繍を半透明の影の開口部へつなげ、顔の後ろと足元の手前に影を通した。ネリカは線・黒ベタ・セル塗り、オルネアは前後の重なり、切り抜き済み… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L165)
- 生成回数：完成稿1回、追加生成0回。既存成果は保全。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L166)
- 成果物：[完成原本PNG](art-direction/reviews/task-018/original.png) / [確認用JPEG](art-direction/reviews/task-018/preview.jpg) / [使用プロンプ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L167)
- 検証：原本は1480×1063のRGBA PNGで生成出力とバイト一致。実アルファ範囲は0～255。JPEGは1024×735、276,661バイト。原寸および明暗の背景で、袖から影への連続、手足と靴の輪郭を確認。両靴は同系統の形に見えるが、遠近と… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L168)
- 自己評価：81/100（人物の魅力25/30、所有欲20/25、独自性10/15、構図演出13/15、描画品質8/10、画風統一5/5）。鋭い線、広い黒ベタ、明瞭なセル影は固定基準を満たす。構図演出は、袖と影の連続および前後の重なりで13点。組紐や… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L169)
- 共有ブランチ：`task/001-water-art-study`。ディバインゲートの参考画像と切り抜きはローカル保管。ゲーム反映とmainへのマージは未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L170)

指示の要求

- ネリカの漫画的な線・黒ベタ・セル塗りを固定基準とし、オルネアの演出の重なりを参考にする。テリゼの巨大な掌のように人物と演出が分離し主役を奪う構図を避ける。切り抜き済みのディバインゲート参考画像から人物と能力が一体化した例を2〜3枚選び、実画像を生成… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L142)
- 今回は完全新規の闇属性通常★6候補、若い成人女性1体を試作する。顔・表情・髪・衣装・姿勢だけでも魅力が成立することを優先し、能力は人物の動きと衣装の流れを延長する造形とする。強い黒の色面、鮮やかな属性色、局所的な細密描写と透明感、前後の重なりで格を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L143)
- 画風と最高レア感を独立した必須条件として評価し、一方の高得点で他方の不足を相殺しない。通常85点以上に加え画風5/5、構図演出13/15以上、所有欲21/25以上を今回の暫定試作基準とし、AG承認必須。96px縮小時の顔と属性の視認性も検査する。生… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L144)
- 原本PNG、preview.jpg（長辺1024px・500KB以下目安）、prompt.txt、references.txtを共有ブランチへ保存し、WORK_REPORT.mdに評価・生成回数・パスを追記してcommit・pushする。参考画像原… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L145)

## TASK-019 — 人物デザイン刷新と参考資料の公開安全監査

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　独立報告なし。資料保護の後続対応はTASK-020／021参照
- 実機判定　実機合格の独立記録なし

指示の要求

- ルヴィエは★6採用保留、再生成しない。ネリカ等の既存生成画像を次回の直接参照から外し、線・黒ベタ・セル塗りのみ文章で固定する。既存の和装、組紐、房飾り、帯状の影、反復刺繍を踏襲しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L150)
- 新規の水属性通常★6候補、設定・外見とも成人の女性1体。女性的な顔立ちと体型、魅力的な表情、肩・鎖骨・脚など適度な肌の見える幻想衣装を優先。首と肩の接続が明瞭な自然な姿勢、極端な振り返りを避ける。固有の象徴と異なる材質・形状の装飾で豪華さを作り、同… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L151)
- 公開安全監査を実施。ディバインゲートの原画像27枚、切り抜き26点・アイコン19点、ZIP等を公開・コミット・pushしない。全取得可能なGit refs（ブランチ・タグ）と到達可能な履歴、追跡ファイル、公開ビルド対象、GitHub Pages設定… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L152)
- 監査を先行し、混入が判明した場合は生成・pushを止め報告する。問題が確認されない場合のみ試作し、原本PNG、preview.jpg、prompt.txt、references.txt（ファイル名のみ）、WORK_REPORT.mdを共有ブランチに… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L153)

## TASK-020 — 作業連携の復旧・生成停止

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L172)、[`090e850`](https://github.com/AGgameboy/astral-code/commit/090e850)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：TASK-019は未生成。ローカルに完成画像や未pushコミットはなく、共有ブランチ task/001-water-art-study は当時のリモート先端 96e7ec4 と一致。TASK-020の画像生成は0回。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L174)
- 公開安全監査：リモートの全2ブランチ（タグなし）と取得できる履歴70コミットを対象に、参考原画像27枚、切り抜き26枚、アイコン19枚、ZIP1件の計73ファイルを追跡パスとGit blobハッシュで照合し、一致なし。参考資料はGit作業ツリー外に… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L175)
- 公開範囲：GitHub Pagesはmainのルートを公開。mainの55追跡ファイルのうち取得できた54件は公開サイトとバイト一致し、art/.gitkeepは取得不可。Releasesは0件。ActionsのPages成果物30件は一覧を確認し… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L176)
- 方針：公開対象は自作ゲーム素材に限り、第三者参考資料、切り抜き、アイコン、ZIP、加工複製は作業ツリー外に維持する。対象資料に該当するファイルを発見した場合は共有を止めて報告する。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L177)

指示の要求

- TASK-019の新規生成は一時停止。既存の実行結果、ローカル成果物、git status、現在のブランチ、remote、未pushコミットを確認する。生成済みなら再生成禁止。未実行なら明記する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L158)
- TASK-019の公開安全監査を先行し、混入や監査不能箇所を報告する。安全に共有できると確認した自作成果物と報告のみ共有ブランチへcommit・pushする。参考画像・ZIP・切り抜きは共有禁止。混入時はpush停止。履歴改変、公開、mainマージ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L159)
- WORK_REPORT.mdに実行状況、生成回数、監査範囲、未確認事項、共有先と成果物パスを記録する。push後にremoteのコミットとファイルを照合する。共有不能なら理由をチャットに報告する。今回の画像生成0回。AG承認まで次の制作禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L160)

## TASK-021 — 参考資料の保護強化と制作再開

- 指示時点の状態　提出済み・採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L179)、[`0cbad3b`](https://github.com/AGgameboy/astral-code/commit/0cbad3b)、[`68e709f`](https://github.com/AGgameboy/astral-code/commit/68e709f)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 実施内容：取得可能な全2ブランチと到達可能な72コミットを再検査し、参考資料73ファイルのハッシュ一致・参考資料名の追跡を確認しなかった。前回確認したmainからの変更はTASKS.mdのみ。Actions成果物30件の内容は前回に引き続き未確認。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L181)
- 制作：水属性の通常★6候補「凪の潜り姫 マレイナ」（設定・外見とも25歳）。黒とコバルトの幻想礼装と、腕の水膜が波と足場へ連なる「水面返し」を組み合わせた。ラウフェイ、アルル、クロウリーの切り抜きのみを直接参照し、既存生成作品は参照から外した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L182)
- 生成回数：完成稿1回、追加生成0回。過去の水属性候補やルヴィエの再生成なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L183)
- 成果物：[原本PNG](art-direction/reviews/task-021/original.png) / [確認用JPEG](art-direction/reviews/task-021/preview.jpg) / [プロンプト全文]… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L184)
- 検証：生成原本とバイト一致。1480×1062 RGBA、アルファ0～255。JPEGは1024×735、212,006バイト。原寸および明暗背景で首・肩の接続、手足、足の支点を目視。長辺96pxでは顔の位置と水属性を識別できるが、笑顔や襟留めの細… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L185)
- 自己評価：83/100（人物26/30、所有欲20/25、独自性11/15、構図演出13/15、描画品質9/10、画風4/5）。首肩の姿勢が自然で、袖から爪先まで水の動線が続く。波の大きな面と同型の白い波頭が目を引き、固有の象徴が小さい。水の広いグ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L186)
- 共有先：task/001-water-art-study。参考資料の実ファイル、公開設定、ゲーム素材・コード、mainは変更対象外。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L187)

指示の要求

- TASK-020の監査報告をWORK_REPORT.mdへ記録する。AGから共有された報告ではTASK-019未生成、73ファイルのハッシュ一致なし、Actions成果物30件の内容未確認。監査限界を維持する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L165)
- 参考資料はGit管理外に維持し、実際の保管名・配置に合わせた限定的な.gitignoreを設定する。自作素材を誤除外しないこと。ステージ済みファイルを確認し、参考資料や加工複製を含めない。Actions成果物の内容は取得不能なら未確認と明記。公開設… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L166)
- 上記確認後、混入が発見されなければTASK-019の新規水属性成人女性候補を1回のみ生成する。TASK-019の人物・画風・構図条件を維持。追加生成禁止。今回も同様の人物・装飾・構図の問題が出た場合は再試作せず、制作工程の根本見直しへ移行するため報… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L167)
- 自作原本、preview.jpg、prompt.txt、references.txt（ファイル名のみ）、WORK_REPORT.mdを共有作業ブランチへ保存しpush、remote照合する。参考資料公開・ゲーム反映・mainマージ禁止。混入発見時は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L168)

## TASK-022 — 最高レアの設計工程を根本刷新

- 指示時点の状態　中止（TASK-023に移行）
- 実装・制作の根拠　TASK-023に移行
- 実機判定　実機合格の独立記録なし

指示の要求

- マレイナは保留、再生成禁止。今回は画像生成0回。既存の切り抜き参考資料をローカルで観察し、最高レアの人物・衣装・固有象徴・能力の関係を異なる3例以上で分析する。固有意匠はコピーしない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L173)
- 画風プロンプトは固定し、人物設計と最高レア演出を別工程として文章で設計する。属性や職業から汎用的な衣装・波・炎を組み立てる方法を改め、人物の性格、神話的な存在感、記憶に残るシルエット、固有象徴から能力と構図を導く。豪華さを装飾の反復や巨大な背景で代… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L174)
- 完全新規の通常★6候補を異なる方向性で3案、文章のみで提出。各案に外見年齢、性格、顔・髪・衣装、固有象徴、能力、前中後景の構図、所有欲の根拠を記載。成人女性の魅力を個別設計し、未成年に見える人物は非性的に描く。画風と最高レア感の独立評価を維持。96… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L175)
- ART_DIRECTION.mdとWORK_REPORT.mdを更新し共有ブランチにcommit・push。AG承認まで生成・採用・ゲーム反映・mainマージ禁止。参考資料はGit管理外、既存.gitignore維持。通常のgit操作とステージ対象… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L176)

## TASK-023 — ASTRAL CODE独自画風・既存キャラクターへの復帰

- 指示時点の状態　実査・制作基準更新完了
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L189)、[`355efc1`](https://github.com/AGgameboy/astral-code/commit/355efc1)、[`b1660c4`](https://github.com/AGgameboy/astral-code/commit/b1660c4)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：制作基準更新・現行資産の静的実査完了。制作再開はAG承認待ち。画像生成0回。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L191)
- 範囲：main の b1660c4 と共有ブランチのゲーム関連ファイルに差分がないことを確認。index.htmlのユニット定義と画像パス、ui.css、manifest.json、sw.js、追跡画像を確認し、配信用画像を縮小一覧で目視。ゲーム実… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L192)
- 画風：採用画像にある星界の意匠、幻想光、天体紋、属性ごとの武器・衣装の精密さを基盤に戻した。アステル・ノクティスの大型絵では、背景と光が人物の演出に組み込まれている。既存試作は保全し、正式採用の対象から外した。ディバインゲートは戦闘と操作性の参考に… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L193)
- 成果物：[制作基準](ART_DIRECTION.md)・[作業指示](AGENTS.md)・本報告。共有先は task/001-water-art-study。既存画像・ゲーム設定・公開設定・.gitignoreは維持。参考資料公開、mainマー… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L226)

指示の要求

- AG承認によりディバインゲート風の画風再現を終了し、TASK-022および関連する旧画風・旧キャラ継承禁止指示を supersede する。既存ASTRAL CODEの正式キャラクター、設定、画像を制作基盤に戻す。試作画像は保全するが正式採用しない… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L181)
- 既存ゲームのキャラ定義、画像、背景、レアリティ、進化・アイコン資産を実際に確認し、現状一覧と不足を報告する。既存の星・天体・神話・高度文明、幻想的な光、衣装や武器の精密さを独自画風の基準とする。白背景・透過・セル塗りの強制を解除。背景は人物ごとに選… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L182)
- 既存キャラの一律再生成・削除・設定変更は行わない。既存資産の活用と不足分の制作計画を優先順位付きで提出する。今回は画像生成0回、ゲーム変更なし。ART_DIRECTION.md、AGENTS.mdの矛盾する制作指示を更新し、WORK_REPORT.… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L183)
- ディバインゲートは戦闘システム・操作性の参考に限定し、今後の画像生成への直接参照を終了する。参考資料はGit管理外に維持し公開禁止。既存.gitignoreを維持。mainマージ、公開設定変更、追加外部API監査は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L184)

## TASK-024 — 既存★6大型イラストの整備再開

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　制作開始の独立報告なし。大型絵はTASK-027以降に個別記録
- 実機判定　実機合格の独立記録なし

指示の要求

- TASK-023の実査結果に基づき、炎剣姫イグニス（ID 3）の専用大型イラスト候補を1点整備する。現行カード画像・設定・能力を正とし、アステルとノクティスの採用大型画像を独自画風・用途・品質の基準にする。旧ディバインゲート風試作は直接参照しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L189)
- 既存の制作原本と自作ignis-final.pngを実際に目視し、現行カードとの人物同一性、画風、解像度、画角を比較する。適合する原本があれば生成せず流用する。不適合または原本不足の場合のみ、現行カードと採用大型画像を参照し新規完成稿1回を許可する… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L190)
- 原本と確認用JPEG（長辺1024px、500KB以下目安）、現行カード・採用大型絵との比較画像（既存画像の合成のみ）、生成した場合のprompt.txtと参照ファイル名を共有作業ブランチに保存する。WORK_REPORT.mdに流用可否の根拠、生… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L191)
- 現行30体の画像・設定・ゲームコードは変更しない。今回の候補以外の生成、mainマージ、公開設定変更、参考資料の公開は禁止。既存.gitignoreを維持し、ステージ対象を確認する。追加外部API監査は不要。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L192)

## TASK-025 — 承認済み戦闘パネル7種の実装

- 指示時点の状態　実行待ち（UI優先、TASK-024の既存成果は保全）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L228)、[`201e079`](https://github.com/AGgameboy/astral-code/commit/201e079)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 実施内容：AG添付の完成見本（1254×1254）から、炎・水・風・光・闇・無・回復を順に切り抜いた。文字プレートの上で切り、外側の宇宙背景を輪郭マスクで透明化。黒地、金属枠の主要部、属性色と紋章を残し、192×192の透過・可逆WebPに統一した… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L230)
- 素材：[art/panels/0～6.webp](art/panels/)（番号順に炎、水、風、光、闇、無、回復）。戦闘の手札、配置枠、ドラッグ表示、味方・図鑑等の属性表示に適用した。操作、判定、属性効果、タイマー、キャラクター設定は維持。サービス… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L231)
- 検証：Chromiumの320×568モバイルエミュレーションで旧版と実装版を比較。7種の画像・ラベルの識別、タッチによる選択と配置、ポインターでの同属性連結ドラッグ、キーボード操作、タイマー開始・時間切れ、確定時の回復（初期編成・回復2枚で+27… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L232)
- 比較：[同一画面・同一手札での新旧比較](art-direction/reviews/task-025/battle-panel-comparison.jpg)。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L233)
- 共有先：task/001-water-art-study。main反映と公開は別指示待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L234)

指示の要求

- AG承認済みの新規ASTRAL CODEパネル見本（炎・水・風・光・闇・無・回復）を使用する。AGがCodexに添付する完成見本画像を実際に確認すること。画像が未添付・取得不能なら実装を停止し報告。別デザインの生成は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L197)
- 見本から7種を個別素材化し、文字プレートと外側の宇宙背景を除去し、同一正方形サイズに統一。黒地、金属装飾、属性色、固有紋章を維持。必要な切り抜き・透明化・縮小のみ許可。種族アイコンは今回は対象外。画像生成0回。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L198)
- 現行のパネル描画箇所を確認し、戦闘パネルと対応する属性表示に新素材を適用。操作、判定、属性効果、タイマー、キャラ設定は変更しない。小画面で7種の識別、操作、回復、既存戦闘の回帰テストを実施。未実施の検証は明記。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L199)
- 自作素材のみ共有作業ブランチにcommit・pushし、WORK_REPORT.mdに素材パス、変更点、テスト結果、比較画像を記録。参考資料は公開禁止。main反映・公開は検証結果確認後の別指示まで保留。通常git操作のみ、追加外部API監査不要。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L200)

## TASK-026 — 新パネルの表示調整と正式公開

- 指示時点の状態　公開完了
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L236)、[`558e5fb`](https://github.com/AGgameboy/astral-code/commit/558e5fb)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 表示：承認済みの7素材をそのまま使用し、手札の紋章を枠内で拡大。属性別の控えめな背景・枠色と文字ラベルを併用した。ボタンの操作領域は維持。画像生成0回。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L238)
- 公開差分：index.html、ui.css、sw.js、art/panels/0～6.webp の10ファイル。TASK-025の対象変更のみを取り込み、共有ブランチ全体はマージしていない。参考資料、試作、監査資料、比較画像は公開コミット対象外。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L239)
- 検証：Chromiumの320×568・390×844モバイルエミュレーションで全7種の画像とラベルを確認。タッチ配置、同属性の連結ドラッグ、キーボード配置、タイマー開始・時間切れ、回復2枚・初期編成の回復量+275、炎2枚の通常攻撃85がTASK… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L240)
- 比較JPEG：[320px幅](art-direction/reviews/task-026/task026-compare-320.jpg)・[390px幅](art-direction/reviews/task-026/task026-comp… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L241)
- 公開コミット：main の 02cdfdebd0678ce2b383c081eb221ffff6b44c07。既存GitHub Pagesから公開コード3点と素材7点を取得し、コミット済みファイルとバイト一致を確認した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L242)

指示の要求

- TASK-025の7種素材を採用。比較画像では紋章が小さく、旧版より属性色の面積が減っている。既存素材の表示サイズを枠内で可能な限り拡大し、属性別の控えめな背景色または枠色を復活させ、文字・操作領域を維持する。画像生成0回。320px幅と一般的なス… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L205)
- TASK-025と本調整の必要なゲームファイル・自作パネル7点のみをmainへ反映する。作業ブランチ全体のマージは禁止。参考資料・試作・監査資料を公開対象に含めない。差分を確認し、タッチ・ドラッグ・タイマー・回復・攻撃・キャッシュ更新を再検証する。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L206)
- 検証成功時のみmainへcommit・pushし既存GitHub Pagesへ反映する。公開設定変更は禁止。公開URLで新素材とコードの取得を確認し、公開反映未確認なら明記。WORK_REPORT.mdに変更ファイル、コミット、テスト結果、比較JP… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L207)

## TASK-027 — イグニス大型イラスト制作再開

- 指示時点の状態　制作完了・正式採用確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L244)、[`d5b6526`](https://github.com/AGgameboy/astral-code/commit/d5b6526)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：炎剣姫イグニス（ID 3）の専用大型イラスト候補を提出。AGの採用承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L246)
- 原本照合：共有ブランチと確認可能なローカル成果にTASK-024の完成候補は見つからなかった。ignis-final.png（1528×1222、透過）は短い暗色の髪、赤黒の上衣、白いボトムで、現行カードの長い金髪、冠、赤金の甲冑、剣と一致しない。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L247)
- 実施内容：現行カード art/units/3.webp を人物の基準に、aster.webp・noctis.webp（各504×1024）を画角・仕上げの基準にし、3点を実画像入力した。星界と炎の背景、赤金の甲冑、赤い結晶の冠、剣を中心に縦長の肖像… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L248)
- 生成回数：完成稿1回、追加生成0回。原本は出力とバイト一致。確認用JPEGは長辺1024px以下・500KB以下。比較JPEGは現行カード、候補、採用大型絵2点の合成のみ。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L249)
- 評価：88/100（人物27/30、所有欲22/25、独自性12/15、構図演出13/15、描画品質9/10、画風統一5/5）。金髪、冠、赤金の甲冑、剣の赤い宝石と柄頭で現行カードとの連続性が読める。星界と炎の色を分け、顔と剣の握りを確認できる。冠… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L250)
- 成果物：[原本PNG](art-direction/reviews/task-027/original.png)・[確認用JPEG](art-direction/reviews/task-027/preview.jpg)・[比較JPEG](art-… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L251)
- 共有先：task/001-water-art-study。ゲーム・既存素材・.gitignoreに変更なし。mainのパネル公開変更を保全。mainマージ・公開設定変更・参考資料公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L252)

指示の要求

- TASK-024の未完了作業を再開する。既存成果があれば先に確認し重複生成しない。現行mainのパネル公開変更を保全する。炎剣姫イグニス（ID 3）のみ対象とし、TASK-024の原本照合、独自画風、人物同一性、縦長大型絵の条件を適用する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L212)
- 適合原本がなければ新規生成は最大1回。アステル・ノクティスの採用大型絵と現行カードを基準に、星界と炎の背景、固有武器、人物の魅力を重視する。ディバインゲート画像は直接参照しない。自動再生成・他キャラ制作禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L213)
- 原本、長辺1024px以下の確認JPEG、現行カードとの比較JPEG、必要なプロンプトを共有ブランチへ保存しWORK_REPORT.mdに評価・生成回数・パスを記録してcommit・push、remote照合する。AG承認までゲーム反映・mainマ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L214)

## TASK-028 — 蒼海のセレス大型イラスト制作

- 指示時点の状態　制作完了・正式採用確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L254)、[`7dd2199`](https://github.com/AGgameboy/astral-code/commit/7dd2199)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：水属性★6「蒼海のセレス」（ID 7）の専用大型絵候補を提出。AG採用承認待ち。TASK-027イグニスは候補のまま保全した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L256)
- 原本照合：現行カード art/units/7.webp（225×216）と旧水属性絵 art/1.webp（700×525、透過）を目視。旧絵は銀髪・杖を持つ構図と衣装が現行の青髪・結晶冠と異なり、横長のため流用しなかった。確認可能なローカル成果・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L257)
- 制作：現行カードとアステル・ノクティスの採用大型絵を実画像参照。青髪・銀白の結晶冠・貝殻の縁飾りを継承し、伏し目の着座、海蝕洞と沈んだ遺構、指先から広がる波紋で「蒼海の凪」を表現。正式な年齢設定を確認できなかったため、非性的な姿勢と衣装を指定。完成… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L258)
- 生成回数：1回。追加生成0回。生成原本とバイト一致、確認用JPEGは長辺1024px・500KB以下。比較JPEGは現行カード・候補・採用大型絵2点の合成。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L259)
- 自己評価：87/100（人物26/30、所有欲22/25、独自性12/15、構図演出13/15、描画品質9/10、画風統一5/5）。冠と青髪の連続性、水面に触れる動作でイグニスとの差が読める。一方、髪・衣装・背景が同系色に寄り、縮小で輪郭が一部なじ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L260)
- 成果物：[原本PNG](art-direction/reviews/task-028/original.png)・[確認JPEG](art-direction/reviews/task-028/preview.jpg)・[比較JPEG](art-d… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L261)
- 共有先：task/001-water-art-study。ゲーム反映、mainマージ、第三者参考資料の公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L262)

指示の要求

- AGの独自画風への肯定的評価を制作方針に反映。TASK-027イグニスは保全し、明示的な正式採用承認までゲーム反映しない。次は蒼海のセレス（ID 7）のみ。現行カードと設定を正とし、適合する大型原本があれば流用、不足時のみ生成1回。既存アステル・ノ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L219)
- 水属性固有の背景・衣装・能力演出、人物の魅力と最高レアの格を重視。イグニスと同じ立ち姿・視線・金装飾・背景構成を機械的に反復しない。成人と確認でき成人に見える人物のみ適度な露出を個別設計し、未成年またはそう見える人物は非性的に描く。背景は世界観に合… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L220)
- TASK-027同様に原本、確認JPEG、比較JPEG、プロンプトと参照名、評価、生成回数、未確認事項を共有ブランチに保存しWORK_REPORT.mdを更新、commit・push、remote照合。追加生成、他キャラ制作、ゲーム反映、mainマ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L221)

## TASK-029 — 疾風弓姫シルフィ大型イラスト制作

- 指示時点の状態　制作完了・正式採用確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L264)、[`8ce334b`](https://github.com/AGgameboy/astral-code/commit/8ce334b)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：風属性★6「疾風弓姫シルフィ」（ID 11）の専用大型絵候補を提出。AGの正式採用承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L266)
- 原本照合：現行カード（227×216）及びアステル・ノクティスの採用大型絵はmainと一致。旧絵 art/2.webp（525×700）は短髪・衣装・弓の意匠が現行と異なる。TASK-005の試作（1086×1448）は短い暗色の髪、暗色の装束、透… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L267)
- 制作：現行カードと採用大型絵2点を実画像として入力。現行カードの髪、スカーフ、弓、矢筒を基に、浮遊遺跡の石縁を蹴って矢を放った直後を描いた。白緑の羽形と髪・布の流れで固有技「千羽の疾風」を表現。TASK-005の成人設定は旧試作用で、正式年齢は現行… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L268)
- 生成回数：1回、追加生成0回。原本は生成出力とバイト一致。確認JPEGは長辺1024pxかつ500KB以下。比較JPEGは現行カード、新候補、アステル、ノクティスの合成。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L269)
- 自己評価：88/100（人物27/30、所有欲22/25、独自性12/15、構図演出13/15、描画品質9/10、画風5/5）。深緑の装束を明るい空から分け、ポニーテールと弓を持った跳躍で直立・着座の既存候補との差を出した。弓の上端は画角外で、縮小… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L270)
- 成果物：[原本PNG](art-direction/reviews/task-029/original.png)・[確認JPEG](art-direction/reviews/task-029/preview.jpg)・[比較JPEG](art-d… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L271)
- 共有先：task/001-water-art-study。イグニスとセレスの候補を保全。ゲーム反映、mainマージ、第三者参考資料の使用・公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L272)

指示の要求

- 風属性★6 疾風弓姫シルフィ（ID 11）のみ対象。現行カード・設定を正とし、適合する大型原本を先に確認、流用不能時のみ生成1回。採用大型絵を画角・品質基準とし、ASTRAL CODE独自画風を維持。イグニス・セレスは保全し正式承認まで実装しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L226)
- 風と弓の固有性、軽快な動き、人物の魅力と最高レア感を重視。既存カードの容姿・武器を尊重し、空や浮遊遺跡等は構図に応じて選択。背景と人物の明暗・色面を分離し、既存2候補と姿勢・視線・装飾を差別化する。年齢設定を確認し、成人と確認でき成人に見える人物の… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L227)
- TASK-028と同様に原本、確認JPEG、比較JPEG、プロンプト・参照名、評価、生成回数、未確認事項を共有ブランチに保存しWORK_REPORT.mdを更新、commit・push、remote照合。追加生成、他キャラ制作、ゲーム反映、main… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L228)

## TASK-030 — ゼロ大型イラスト制作

- 指示時点の状態　制作完了・正式採用確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L274)、[`1c9d729`](https://github.com/AGgameboy/astral-code/commit/1c9d729)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：無属性★6「機神人形ゼロ」（ID 23）の専用大型絵候補を提出。AGの正式採用承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L276)
- 現行定義：名称、無属性、★6、アビリティ「時間支配」、固有技「世界再構築」（手札をすべて自身の属性に変換）を照合。名称とカードは機神人形を示すが、正式な種族フィールド、年齢、来歴は現行定義から確認できなかった。非性的な機装と構図を指定した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L277)
- 原本照合：現行カード art/units/23.webp（227×216）と採用大型絵はmainと一致。旧無属性絵 art/5.webp（467×700）は長い銀髪と周囲の独立機構が主体で、現行カードの短い銀髪、歯冠状光輪、白い外装と整合しない。確… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L278)
- 制作：現行カードを人物の基準、アステル・ノクティスを画角と品質の基準として実画像入力。手の間で無彩色の多面体が組み上がる様子と、呼応する黒い神代遺構で「世界再構築」を表現。斜め上の視線、硬質な関節、無彩色に琥珀光を絞った画面で既存候補と差別化した。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L279)
- 生成回数：1回、追加生成0回。原本は生成出力とバイト一致。確認JPEGは長辺1024px、500KB以下。比較JPEGは現行カード、新候補、採用大型絵2点の合成。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L280)
- 自己評価：87/100（人物26/30、所有欲22/25、独自性12/15、構図演出13/15、描画品質9/10、画風5/5）。銀髪・金の瞳・光輪で連続性があり、白い機装は暗い遺構から分離する。光輪の左端は画角外で、金の装飾光から光属性寄りに見える… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L281)
- 成果物：[原本PNG](art-direction/reviews/task-030/original.png)・[確認JPEG](art-direction/reviews/task-030/preview.jpg)・[比較JPEG](art-d… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L282)
- 共有先：task/001-water-art-study。TASK-027〜029の候補を保全。ゲーム反映、mainマージ、参考資料の公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L283)

指示の要求

- 現行無属性★6ゼロのみ対象。現行定義からID・名称・種族・設定を照合し、現行カードを人物の正とする。適合大型原本を先に確認し、不足時のみ生成1回。採用大型絵を画角・品質基準とし、ASTRAL CODE独自画風を維持。TASK-027〜029の候補は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L233)
- 無属性固有の象徴、人物または存在の魅力、最高レアの威厳と神秘性を重視。単なる冒険者や装飾の追加で済ませず、設定に即した背景・能力演出・シルエットを設計する。既存候補と姿勢・視線・色彩・背景を差別化し、人物の視認性を確保する。年齢未確認または未成年の… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L234)
- TASK-029同様に原本、確認JPEG、比較JPEG、プロンプト・参照名、評価、生成回数、未確認事項を共有ブランチに保存しWORK_REPORT.mdを更新、commit・push、remote照合。追加生成、他キャラ制作、ゲーム反映、mainマ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L235)

## TASK-031 — ヴェラ大型絵・構図多様化・戦闘設計調査

- 指示時点の状態　制作・調査完了、正式採用確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L285)、[`c33ba3a`](https://github.com/AGgameboy/astral-code/commit/c33ba3a)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：闇属性★6「影録の司書ヴェラ」（ID 28）の大型候補を提出。現行値は攻撃220、HP510、吸血、固有技「禁書・影縫い」。正式な年齢・種族は未確認。適合する大型原本は確認範囲に見つからず、現行カード・アステル・ノクティスを直接入力した。生成… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L287)
- 構図：眼鏡、銀紫の編み髪、星文様のフードと禁書を引き継ぎ、書庫で着座し、頁から伸びる紫の縫い目を描いた。非性的な衣装。生成前に左向きと軽い俯瞰を指定したが、実画は右向きの伏し目で俯瞰は弱く、禁書の右端は画角外。自己評価85/100（人物26/30、… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L288)
- 画像：[原本](art-direction/reviews/task-031/original.png)・[確認JPEG](art-direction/reviews/task-031/preview.jpg)・[比較JPEG](art-direc… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L289)
- 調査：mainの戦闘に属性相性、敵属性、種族、リーダースキルはない。30体の種族候補、敵定義、既存セーブ、相性と同種族補正の比較、現行値による試算とテスト計画を[戦闘設計案](BATTLE_DESIGN.md)に記録。未承認のため未実装。個別の種族… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L290)
- 共有先：task/001-water-art-study。TASK-027〜030の候補を保全。ゲーム変更、mainマージ、公開、第三者資料の直接参照は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L291)

指示の要求

- 現行★6ヴェラのみ大型絵制作対象。名称・ID・属性・設定を現行定義で照合し、適合原本がなければ生成最大1回。TASK-030までの候補を保全。独自画風と人物同一性を維持し、正面または左向き、俯瞰等から性格に適した構図を選ぶ。右上視線の反復を避ける。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L240)
- ART_DIRECTION.mdに今後の構図管理を追加。顔の方向、視線、カメラ角度、姿勢、画角、背景を制作前に記録し、既存大型絵と比較する。正面、左右、俯瞰、煽り、背面振り返り、着座、跳躍等を分散。既存絵の再生成禁止。レクスは次回、ヴェラと異なる構… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L241)
- 戦闘コード・全現行ユニット定義・敵定義・保存形式を実際に調査し、現行属性相性の有無・倍率・適用箇所、種族フィールドの有無、編成・リーダースキルとの重複を報告。BATTLE_DESIGN.mdに設計案を作成。暫定案は水>炎>風>水、有利1.5倍、不利… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L242)
- 原本・確認JPEG・比較JPEG・プロンプト・参照名、評価・生成回数・調査結果を共有ブランチに保存しWORK_REPORT.md更新、commit・push・remote照合。ゲーム変更、mainマージ、公開、追加生成、参考資料公開は禁止。通常gi… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L243)

## TASK-032 — レクス大型絵と属性相性の試験実装

- 指示時点の状態　試験実装完了・正式公開待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L293)、[`5b1e1a4`](https://github.com/AGgameboy/astral-code/commit/5b1e1a4)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 無属性★6「遺構執行機レクス」（ID 29、攻撃209、HP575、連撃、零式再構成）を現行カードと定義で照合。適合大型原本は確認できず、現行カード・アステル・ノクティスを参照し1回生成。追加生成0回。正面の顔と胴体、低めのカメラ、左右の装甲を維持… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L295)
- 画像：[原本](art-direction/reviews/task-032/original.png)・[確認JPEG](art-direction/reviews/task-032/preview.jpg)・[比較JPEG](art-direc… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L296)
- 試験実装：共有ブランチの index.html、ui.css、sw.js に限定。全51面に暫定敵属性を明示。味方の通常攻撃と直接技のみ補正し、敵打撃・回復・固定継続・非ダメージ技は従来どおり。敵属性と有利不利の表示を追加。種族・リーダー・難度は変… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L297)
- 検証：Chromium 320×568／390×844で36相性、未設定、51面の属性、複合攻撃、固定継続、吸血の丸め、直接技・回復技、旧セーブの読み込み、タッチ・ドラッグ・タイマー、表示とキャッシュ登録を確認。通常1/5/45・イベント1/6を旧… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L298)
- 共有先：task/001-water-art-study。main、公開版、既存大型候補は保全。レクス画像のゲーム反映、mainマージ、参考資料公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L299)

指示の要求

- 現行★6遺構執行機レクス（ID29）の大型絵のみ制作。現行カード・設定を照合し適合原本がなければ生成最大1回。正面を向く威圧的な構図を第一候補とし、顔・胴体・視線・カメラ角度を明示、右上視線を避ける。採用絵は画風のみの基準とし構図を模倣しない。機械… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L248)
- BATTLE_DESIGN.mdに基づき属性相性のみ共有ブランチで試験実装。水>炎>風>水、有利1.5、不利0.75、光闇相互1.5、無等倍。敵属性は明示フィールドとし全51面の暫定割当表を根拠付きで作成、未設定は等倍。通常攻撃と直接ダメージ固有技… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L249)
- 種族は人間候補21、機械候補3、未分類6に偏るためボーナス実装を保留。人間・竜・神・魔族・精霊・獣・機械を暫定候補に、既存30体の設定案と今後の追加枠での種族分散を提案。外見・職業のみで確定しない。種族変更・追加キャラ生成・リーダースキル実装禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L250)
- WORK_REPORT.mdとBATTLE_DESIGN.mdを更新し共有ブランチへcommit・push・remote照合。AGの正式承認まで大型絵のゲーム反映、mainマージ、公開、参考資料公開は禁止。通常git操作のみ、追加外部API監査不要… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L251)

## TASK-033 — イベント専用ボス・降臨戦の試験実装

- 指示時点の状態　試験実装完了・公開待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L301)、[`efbb5c7`](https://github.com/AGgameboy/astral-code/commit/efbb5c7)、[`98907dd`](https://github.com/AGgameboy/astral-code/commit/98907dd)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：共有ブランチの試験版。炎属性の竜「炎獄竜ヴァルガス」（仮称）を独立した降臨タブで初級から絶級まで実装。HP50%以下の第二段階と予告付きブレスを追加。旧イベント進行・報酬および通常45面を維持。ボス獲得・限定報酬・他属性は文章案のみ。大型絵8… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L303)
- 画像：採用大型絵3点を世界観と仕上げの参考にして1回生成、追加生成0回。低角度、胸部の三本の火口と門の遺構を採用。翼端は原画でも一部画角外。ゲーム素材は生成原本から頭〜胸を切り出した専用WebP。[原本](art-direction/reviews… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L304)
- 結果：固定条件で段階移行、予告、回復275と防御時の被弾49を検証。実装済み戦闘関数による4編成×6難度×9シードを相性あり・等倍で比較した。相性ありの絶級は初期0/9、中間9/9、最大水主体9/9、最大★6なし混成9/9。数値・累計値・未実装案は… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L305)
- 回帰：Chromium 320×568・390×844で表示、タッチ配置、ドラッグ、タイマー、旧セーブの読込と旧イベント6面の勝利報酬、降臨の独立進行、キャッシュ事前取得を確認。通常1/5/45、既存イベント1/6でTASK-032の固定条件結果と… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L306)
- 未検証：実機・他ブラウザ、手動の全難度通し、長期バランス、採用と公開。種族・リーダースキル・main・公開設定に変更なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L307)

指示の要求

- TASK-032の属性相性試験を保全し、共有作業ブランチ上でイベント改修を優先する。通常45面の難度・既存セーブ・パネル操作を維持。既存大型絵8体は保全し、今回の反映対象外。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L256)
- 現行イベント6面の敵HP・攻撃・間隔・報酬と実際の育成済み編成の火力を調査。初級・中級・上級・超級・神級・絶級の難度案を作成し、まず炎属性の専用降臨ボス「炎獄竜ヴァルガス」（仮称、竜）1体を対象に試験実装。通常敵の画像流用禁止。ASTRAL COD… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L257)
- HP50%以下で第二段階へ移行、予告付き大技、回復や防御で対処できる仕組みを試作。HP・攻撃の単純増加だけに依存せず、属性有利と混成編成双方に攻略余地を残す。初級から絶級まで同一ボス素材を活用し、数値と行動を段階化する。既存イベントの進行・報酬を失… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L258)
- 実際の初期・中間・最大育成編成で固定条件と複数の乱数条件を比較し、勝敗、ターン数、被ダメージ、回復、特殊行動発動、属性差を報告。高難度は★6必須と決めつけず、適切な編成・操作で攻略可能か検証。未達なら数値調整し再テスト。旧セーブ、通常1/5/45、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L259)
- 原本、確認JPEG（長辺1024px・500KB以下目安）、プロンプト、テスト結果、変更点、未検証事項をWORK_REPORT.mdとBATTLE_DESIGN.mdに記録。自作素材・必要コードのみ共有ブランチへcommit・pushしremote… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L260)

## TASK-034 — 利用制限前の正式実装・公開

- 指示時点の状態　ASTRAL CODE公開済み・修正待ち、TANK別環境
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L309)、[`3671402`](https://github.com/AGgameboy/astral-code/commit/3671402)、[`52034a9`](https://github.com/AGgameboy/astral-code/commit/52034a9)、[`3c04547`](https://github.com/AGgameboy/astral-code/commit/3c04547)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- ASTRAL CODE：公開版0.1.18。mainの `3c04547` から分けた作業ツリーに、TASK-032属性相性とTASK-033ヴァルガス降臨6難度のゲーム差分を選択反映。大型絵はイグニス3、セレス7、シルフィ11、ゼロ23、ヴェラ2… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L311)
- 公開差分：index.html、ui.css、sw.js、art/featured/{ignis,ceres,sylphy,zero,vera,rex}.webp、art/raids/valgas.webp の10点。現行カードと定義、既存公開設定… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L312)
- 検証：Chromium 320×568と390×844で8体の画像取得・図鑑詳細・現行カード、旧セーブの読込、既存イベント進行と報酬、通常1/5/45および旧イベント1/6の固定条件比較、36相性・未設定・複合攻撃・直接技・回復・継続ダメージ、タッ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L313)
- ASTRAL CODE公開：main `52034a9816883346cf798af1ec83f019f7aff825`。GitHub Pagesの公開URLからコード3点、大型絵8点、降臨画像1点を取得し、計12点が公開コミットとバイト一致した… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L314)
- TANK：この作業環境にはAGgameboy/tanks-gameの作業コピー、未pushコミット、未公開差分を確認できなかったため、実装・動作確認・公開は未実施。差分のある元のTANK Codexチャットで実行が必要。ASTRAL CODEへの混… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L315)

指示の要求

- AGの公開指示に基づき、TASK-027〜032の大型絵6点を既存採用2点と合わせて全8体の大型表示へ反映。現行カード・ID・設定・所持データを維持し、適切なWebPに変換、図鑑詳細等で表示確認。TASK-032属性相性とTASK-033炎竜降臨6… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L265)
- 最新mainを基準に必要なゲームコード・自作素材だけを選択反映。共有ブランチ全体のマージ禁止。参考画像・ZIP・切り抜き・試作原本・レビュー・プロンプトを公開差分に含めない。既存公開設定と.gitignoreを保全。旧セーブ、通常・旧イベント、降臨… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L266)
- TANKは別リポジトリ AGgameboy/tanks-game の既存更新分を対象とする。ASTRAL CODEのファイルを混ぜない。TANK作業環境にある未push・未公開差分を確認し、既存のゲーム仕様と保存データを維持して動作確認後、既存公開… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L267)

## TASK-035 — 画像統一・パネル配置操作の修正

- 指示時点の状態　最新最優先・実行待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L317)、[`7c5bd18`](https://github.com/AGgameboy/astral-code/commit/7c5bd18)、[`02d765d`](https://github.com/AGgameboy/astral-code/commit/02d765d)、[`70088bd`](https://github.com/AGgameboy/astral-code/commit/70088bd)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 画像：採用大型絵から顔・髪・衣装・装備が読める正方形を選び、ID 3/7/11/15/19/23/28/29 の art/units/<ID>.webp を320×320に統一。図鑑一覧、召喚排出一覧・結果、編成、戦闘、通常詳細ダイアログはこのカー… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L319)
- 配置：旧判定はpointerupのelementFromPointに依存し、枠の隙間や見た目上の端でドラッグ画像が重なっても失敗した。ドラッグ画像の中心と指座標を揃え、見えている枠の実測矩形を候補表示とドロップで共用。直ヒットを優先し、枠外では境界… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L320)
- Chromiumタッチ試験：320×568と390×844の各幅で、中央・上端から6px外・片側に寄った隙間・高速ドラッグを各10回。各幅40/40成功・隣枠への誤配置0回。隙間中央・枠外・満杯・pointercancel・時間切れを各10回、各幅… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L321)
- 回帰：8体すべてのカード／図鑑・召喚詳細画像、旧セーブ、通常1/5/45、旧イベント1/6と報酬、降臨の進行とブレス、全36相性・未設定、回復・固有技、サービスワーカーの0.1.18→0.1.19移行を確認。WebKit実行環境なし。実機、他ブラウ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L322)
- 公開：0.1.19、main `02d765d5d5c058efab12af5d8fd246749143a176`。必要なコード3点・自作カード8点のみをpush。GitHub Pagesの公開URLから11点を取得しコミットとバイト一致。第三者資… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L323)

指示の要求

- 公開版0.1.18を基準に、採用大型絵8体（ID3,7,11,15,19,23,28,29）から顔と特徴が読めるカード用WebPを切り出し、図鑑一覧、召喚排出一覧、召喚結果、編成、戦闘、詳細ダイアログ等の全参照箇所を確認して統一。詳細画面は大型絵を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L272)
- パネル配置の入りにくさを修正。現行elementFromPointとpointerup、ドラッグ表示、指とパネルの座標差、枠の余白・境界・スクロール・pointercancel・タイマー競合を調査。見た目と判定を統一し、パネルと枠の重なりや適度な吸… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L273)
- 320/390pxのタッチ操作で中央・端・隙間・高速ドラッグを反復試験し成功数と誤配置数を報告。可能ならWebKitでも試験し実機未検証は明記。全8体の表示、旧セーブ、降臨、属性相性を回帰確認。キャッシュ版更新、必要な自作素材とコードのみmainへ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L274)

## TASK-036 — 固有技再使用・長押し情報表示

- 指示時点の状態　作業報告上公開完了・実機確認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L325)、[`46df46e`](https://github.com/AGgameboy/astral-code/commit/46df46e)、[`2000ca7`](https://github.com/AGgameboy/astral-code/commit/2000ca7)、[`c33c08a`](https://github.com/AGgameboy/astral-code/commit/c33c08a)
- 実機判定　公開報告あり。実機確認待ち

当時の実施結果

- 固有技：30体の12種類を照合し、攻撃3、凍結・防御・吸収・呪い・攻撃補助4、継続炎・大回復・回復遅延・部分変換5、全手札変換・回復防御6ターンとした。初回は従来どおり3ターン（高速詠唱のみ2）。使用ターンの終了は数えず、その後のターン終了から進む… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L327)
- 長押し：iOS向けCSSで画像の保存メニューを抑止し、画像を直接のポインター対象から外した。contextmenu・画像dragstartを抑止。味方・敵を約500ms長押しすると既知の情報が開き、タイマーを停止する。閉じると残り時間から再開。最初… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L328)
- 検証：Chromium 320×568／390×844で3〜6ターンの境界、同ターン連打、戦闘リセット、味方・敵の長押し、戦闘中の停止と再開、配置ドラッグ各幅40/40・誤配置0、拒否ケース各幅50/50、連続タップ、8体の画像参照、旧セーブ、通常… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L329)
- 難度：神・絶級を3編成・各9シードの簡易操作方針で旧1回制限と比較。初期編成は神級0/9→6/9、絶級0/9→1/9。最大育成の★6なし混成と変換・防御編成はいずれも両条件で両難度9/9。再使用で初期編成の攻略余地が増えた。手動の勝率・長期難度は未… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L330)
- 公開：0.1.20、main `2000ca7183496124e32a24d2255ae94cf2b9f06b`。index.html、ui.css、sw.jsのみ変更。既存Pagesから取得した3ファイルがコミットと一致。TASK-035の8体… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L331)

指示の要求

- 戦闘中1回限りの固有技をターン制リキャストへ変更。初回使用可能ターンは現行維持。暫定分類は攻撃・小回復3、防御・補助4、属性変換・大回復5、全手札変換・強力な特殊技6ターン。全固有技を実際に調査し個別設定、強力な効果は連発による難度崩壊を検証。使用… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L279)
- ゲーム内画像のネイティブ長押し保存メニュー、画像ドラッグを抑止。iOS向け-webkit-touch-callout:none、必要なcontextmenu/dragstart抑止等を適用し、通常のパネル操作を壊さない。味方・敵画像の約500ms長… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L280)
- TASK-035が未完了なら先に完了させる。新規画像生成0回。320/390pxタッチ、可能ならWebKitで検証しiPhone実機未検証は明記。旧セーブ、パネル配置、属性相性、降臨、再使用ターン境界を回帰試験。必要なコードのみmainへpush、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L281)

## TASK-037 — 種族シナジー試験実装

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L333)、[`8b337eb`](https://github.com/AGgameboy/astral-code/commit/8b337eb)、[`9ff94f7`](https://github.com/AGgameboy/astral-code/commit/9ff94f7)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：共有ブランチのみの試験版0.1.21-test。TASK-036公開版0.1.20のゲームコードと画像を共有ブランチへ同期し、ID・セーブを維持。全30体を照合し、人間候補21、機械候補3、未分類6で仮置き。正式な種族、リーダースキル、敵・報… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L335)
- 実装：一意IDの同種族2/3/4体で該当種族の通常攻撃+5/10/15%を非累積適用。固定ダメージ・回復・固有技には適用しない。編成・詳細に現在値と条件を表示。[全30体の根拠・適用順・数値比較](BATTLE_DESIGN.md)。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L336)
- 検証：320×568・390×844のChromiumで補正境界、未分類と重複、固定ダメージ・回復・固有技の除外、旧セーブ、リキャストと長押し・停止再開、8体の画像、属性36通り、降臨、基本5秒と連続タップ、0.1.20→0.1.21-testのキ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L337)
- 比較結果：6編成×通常45・降臨絶級×9シードを補正ありなしで比較。初期同種は降臨絶級で1/9→4/9。人間の配分が多く、機械4体段階は現行の候補数では成立しない。初回の固定試験で水の未分類セレスが攻撃に加わったため、単体の補正確認では異属性の未分… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L338)
- 未検証：WebKit、実機、全ステージの手動周回、長期バランス、種族の確定。main反映・正式公開・第三者資料公開は未実施。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L339)

指示の要求

- TASK-036公開版を基準に共有ブランチで試験実装。BATTLE_DESIGN.mdの既存種族案と全30体の設定を照合し、人間・竜・神・魔族・精霊・獣・機械の暫定分類を根拠付きで提示。未確定は未分類とし、外見のみで確定しない。既存ID・セーブ・画… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L286)
- 同種族2/3/4体で該当種族の通常攻撃のみ+5/10/15%（非累積、同一IDの重複は人数に数えない）を暫定試験。未分類は対象外。編成画面と詳細に種族、発動条件、実際の補正を表示。回復・固定ダメージ・固有技は対象外。属性相性との計算順を明示。人間偏… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L287)
- TASK-036のリキャストと長押し、TASK-035のパネル操作を保全。初期・中間・最大育成の同種族/混成編成で通常・降臨の固定条件と複数シードを比較し、補正境界、旧セーブ、タッチ、タイマー、画像表示を回帰検証。新規画像生成0回。敵数値・報酬は変… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L288)

## TASK-038 — 降臨難度再調整と複数戦闘の試験実装

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L341)、[`5fba245`](https://github.com/AGgameboy/astral-code/commit/5fba245)、[`27768f1`](https://github.com/AGgameboy/astral-code/commit/27768f1)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.22-test。TASK-037共有版を基準に、ヴァルガス降臨の初級〜絶級を2・3・3・4・5・5戦に変更。既存の自作敵素材を使用。画像生成0回、画像ファイル変更0件。ヴァルガスの第二段階・予告ブレスを維持。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L343)
- 味方HPと固有技の使用記録・通算ターンを引き継ぎ、手札と敵の状態・一時効果は次戦で初期化。障壁と根性の一度限りの消費は維持。最終戦のみ進行を保存。従来の降臨通貨報酬なしを維持し、敗北・中断・再読込後の再挑戦は第1戦から。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L344)
- 8編成・6難度・9シードで連戦のみ、上限調整、小幅調整を比較（計1,296試行）。上限調整では初期2編成が神級0/9になったため最終戦の数値は据え置いた。採用条件の絶級は初期同種1/9、初期混成0/9。Lv35の種族補正なし・★6なし混成は9/9。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L345)
- Chromiumの320×568・390×844で戦闘間引き継ぎ、パネル確定と技による突破、ボス段階とブレス、最終戦のみの進行保存、勝利連続処理、敗北・中断確認・再読込・再挑戦、通常45面と旧イベント6面の設定、旧セーブ・旧イベント報酬、種族補正境… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L346)
- 初回の確認で、パネル確定時の既存の自動回復50をHP期待値に含めておらず、技の試験が低HPの前哨敵を倒して遷移した。回復後HPでの引き継ぎとボス戦でのリキャストを再確認した。中断ボタンのテストは可視のボタンに限定して再実行。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L347)
- WebKit実行環境なし。iPhone実機、全難度の手動完走、長時間の回復戦術は未検証。共有ブランチでの試験に限定。main・公開設定・第三者資料は変更していない。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L348)

指示の要求

- TASK-037試験版を基準に共有ブランチのみで実施。通常45面・旧イベント・既存セーブ・報酬を維持。ヴァルガス降臨を対象に初級2、中級3、上級3、超級4、神級5、絶級5戦を暫定目標とする。既存自作敵素材で前哨戦を構成し、降臨専用の敵追加は後続タス… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L293)
- 戦闘間で味方HPと固有技の残りリキャスト・初回使用条件の経過を引き継ぐ。戦闘内の敵状態・手札・一時効果の扱いを明示し、無限回復・報酬重複・途中離脱による進行破損を防止。現在戦闘数/総数と次戦への遷移を表示。単戦クエスト互換を維持。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L294)
- 難度は初級据え置き、中級HP+5%、上級HP+10%攻撃+5%、超級+20/+10%、神級+35/+20%、絶級+50/+30%を比較用の上限目安とし、複数戦闘による消耗と二重に難化させない。まず複数戦闘のみ、次に数値調整を比較し、初期・中間・最大… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L295)
- 種族補正・属性相性・長押し・パネル操作・タイマー・キャッシュ・旧セーブ・通常/旧イベントの回帰試験、戦闘間の引継ぎ、最終戦のみ報酬、敗北・離脱・再挑戦を検証。320/390pxタッチ、可能ならWebKit。WORK_REPORT.mdとBATTLE… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L296)

## TASK-039 — 戦闘操作・属性別攻撃予告・戦闘UI改修

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L350)、[`50f4f83`](https://github.com/AGgameboy/astral-code/commit/50f4f83)、[`764b1b8`](https://github.com/AGgameboy/astral-code/commit/764b1b8)、[`082e2e2`](https://github.com/AGgameboy/astral-code/commit/082e2e2)、[`2b011ce`](https://github.com/AGgameboy/astral-code/commit/2b011ce)、[`6a24c01`](https://github.com/AGgameboy/astral-code/commit/6a24c01)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 確認時の共有ブランチはTASK-038まで。TASK-039の操作、UI、5体対応をコミット `082e2e2` に実装し、敵難度は別コミットで調整。最終試験版0.1.24-test。新規画像生成0回。元のキャラ画像は変更せず、既存全30体を一覧で… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L352)
- 戦闘UIは上段がHP・キャラ1・キャラ2、下段がリーダー・キャラ3・キャラ4。顔38px、HPバー7px、操作領域高さ44px以上。敵画像・枠・手札・味方領域の計測値は下表。手札サイズと枠の内部配置・容量を維持し、枠は正方形。画面：[320px](… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L353)
- 旧セーブの4体と所持・進行を維持し、先頭をリーダーとして5枠目は空き。5枠目の装備・保存・再読込・解除、全5体の長押しと固有技、空き枠での出撃、種族補正+20%、5体の水強攻撃予告と実処理の5 COMBO、回復予告と実回復量を確認。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L354)
- 320×568・390×844のChromiumタッチで満杯枠の交換、連続・高速移動、別枠への誤配置防止、取消、時間切れを確認。既存手札配置は各幅40/40成功・隣枠誤配置0、拒否50/50。連結ドラッグ、連続タップ、基本5秒、属性相性36通り、リ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L355)
- 通常・旧イベント・降臨を9シードで比較し、通常序盤と降臨初級の敵値を維持。絶級は試験条件の最大育成高レア混成で4/9・別高レア編成で6/9。選んだ編成と配置方針で勝率が変わった。候補比較、数値、残HPとターン、代替編成は[BATTLE_DESIGN… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L356)
- WebKit実行環境なし。実機での長押し・ネイティブメニュー、全難度の手動完走、長期勝率は未検証。TASK-040は予約のまま。main・正式公開・第三者資料に変更なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L357)

指示の要求

- TASK-038の0.1.22-testを保全し共有ブランチで試験。AG指定の旧ディバインゲート風操作を機能面で再現。配置済みパネルを持ち同一フィールド内の別位置へ移動すると順序を入れ替えられるようにする。暫定仕様はドラッグ中に隣接位置を横切るごと… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L301)
- 各5フィールド直上に成立した攻撃の属性別発数をリアルタイム表示。パネル枚数ではなく実際に発動する味方の通常/強攻撃等の攻撃イベントを集計し、回復は別記号。未成立は空表示。並べ替え・追加・変換・取消で即更新。既存判定が順序非依存ならその事実を報告し、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L302)
- UIは敵を上部に大きく、中央に視認性の高い残秒、敵HP/次行動/戦闘数、5列の攻撃予告とフィールド、手札、下部に味方HP・4体の固有技状態を整理。ドラッグ候補と成立攻撃の発光、属性色と記号、必要に応じて攻撃軌跡を独自CSSで表現。既存自作素材・世界… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L303)
- 320/390pxタッチで同枠内交換・連続交換・満杯・高速・取消・時間切れ・誤配置、攻撃予告と実処理の属性別発数、回復・複数味方・強攻撃・連撃・種族・属性・長押し・リキャスト・連戦引継ぎ・旧セーブ・報酬を回帰試験。可能ならWebKit。画面スクリー… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L304)
- AG訂正指示（戦闘UI・前回寸法を上書き）：最優先は敵キャラ描画と5フィールド・手札パネルの最大化。味方4体とHP表示の占有高さを最小化する。味方アイコン36〜44 CSS px、横長HPバー高さ6〜8pxを暫定目安とし、HP数値は小さくバー内また… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L306)
- AG追加訂正：5つのパネル投入フィールドは従来の正方形を維持（縦長化禁止）。各枠を横幅に合わせて正方形のまま最大化し、既存の内部パネル配置・容量を維持。手札パネルも従来形状を維持。空いた高さは敵描画に配分。TASK-039の他の操作・予告・小型味方… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L308)
- AG最新指示（旧4体編成・味方UI要件を上書き）：5体編成（リーダー1＋一般4）へ変更。味方UIは上段「HPバー｜キャラ1｜キャラ2」、下段「リーダー｜キャラ3｜キャラ4」の3列2段。顔中心の小型アイコン、薄いHPバー、属性・リキャスト表示、44p… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L310)
- 5体化に伴う敵難度再調整をTASK-039の操作/UI実装後に別コミットで実施（従来の難度数値変更禁止をこの範囲で解除）。通常・旧イベント・降臨を比較し低難度は初期編成で攻略可能、最高難度絶級は高レア・最大育成・種族シナジー・適切な操作が揃ってよう… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L311)

## TASK-040 — 召喚演出刷新

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L364)、[`aae8f0d`](https://github.com/AGgameboy/astral-code/commit/aae8f0d)、[`50f4f83`](https://github.com/AGgameboy/astral-code/commit/50f4f83)、[`9f63268`](https://github.com/AGgameboy/astral-code/commit/9f63268)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.25-test。単発・10連の抽選、星石、天井、所持数、初獲得、開封状態を同じプレイヤーのセーブにまとめた。抽選・付与は開始時の1回。演出中に離脱・再読み込みした場合は召喚画面の「召喚結果を再開」から保存済み結果へ戻る。保存失敗時はそ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L366)
- 10連は任意順で個別開封できる。未開封の紋章、星数と開封演出、人物詳細、結果格子の順に切り替わる。★6は専用の光と効果音を使い、表示ボタンを押すまで人物名・画像を出さない。一括開封で演出をスキップできる。演出の角度は抽選と別の乱数を使用。CSSの回… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L367)
- 初獲得はNEWを付け、既存大型絵を優先。大型絵のないキャラは「既存カード画像を拡大表示」と明記。同一10連内で10枚同じキャラを引いた試験でもNEWは最初の抽選分だけだった。新規画像生成0回。参照動画は作業環境で未確認のため、指示書の機能・テンポの… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L368)
- 320×568・390×844のChromiumで、旧セーブ、単発と10連、天井99→★6、重複、開始連打と一括開封連打、個別開封・任意順、星表示と人物の分離、途中再読み込み、戻る・再開、保存失敗の注入、効果音呼び出しと演出軽減を確認。初期確認で3… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L369)
- 回帰は5枠編成・攻撃予告、降臨・旧セーブと報酬、既存大型絵8体、タッチ連結と配置（各幅成功40/40・拒否50/50）、タイマー、キャッシュ0.1.24-test→0.1.25-test。WebKit・実機の音声と描画性能、複数タブでの同時操作は未… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L370)
- 画面：[320px未開封](art-direction/reviews/task-040/grid-320.png)・[390px未開封](art-direction/reviews/task-040/grid-390.png)・[★6星数表示](… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L371)

指示の要求

- AG添付32.63秒の旧ディバインゲート参考動画では未開封の格子、幾何学的な光の開封、レアリティ星の演出、キャラ詳細一枚絵、結果格子への復帰を確認。機能・テンポを参考に独自素材で実装。動画そのもののCodex共有は未確認。第三者素材転載禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L316)
- 単発・10連の抽選を演出開始前に一度だけ確定し、通貨・天井・所持・初獲得フラグと未開封結果を整合して保存。再読込・中断・連打・スキップで再抽選や二重消費・付与が起きない。排出率・無料通貨・天井・既存IDを維持。10連は任意順の個別開封と一括開封、レ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L317)
- CSS/Canvas等でカード反転、光、粒子、慣性・減衰・ばねを用いた動き、効果音設定連動、スキップ、低負荷・動き軽減設定を試験。320/390px、旧セーブ、抽選・天井・中断復帰・二重操作・戦闘回帰を検証。WORK_REPORT.mdに結果と未検… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L318)
- 長期方針：既存キャラデザインを変更せず、まず2Dの奥行き・視差・呼吸・髪布の揺れ、次にレイヤー分割とメッシュ変形による2.5Dを検討。真の3Dモデル化は別途承認。今回はキャラ素材変更・新規画像生成・外部有料依存追加禁止。TASK-039試験版0.1… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L319)
- 監督確認：TASK-039の報告と共有コードを確認済み。TASK-040着手可。召喚演出の個別開封、★6正体の秘匿、初獲得の大型表示、復帰・スキップを優先。抽選結果を変更しない演出専用乱数を分離し、保存失敗時は安全に停止。単発・10連・同一キャラ重… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L321)

## TASK-041 — 戦闘演出・物理ベースの動きの試験実装

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L373)、[`b005f19`](https://github.com/AGgameboy/astral-code/commit/b005f19)、[`6387087`](https://github.com/AGgameboy/astral-code/commit/6387087)、[`6d54990`](https://github.com/AGgameboy/astral-code/commit/6d54990)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.26-test。予告と共通の攻撃判定から、実際に発動した属性・枠・通常/強攻撃のイベントを渡し、枠から敵への軌跡、着弾粒子・衝撃波を描画。固定追撃・毒は追加の攻撃人数に含めず、別色の着弾として表現。固有技は味方カードを起点とし、ブレス… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L375)
- 指追従・枠判定・確定は従来どおり。リリース後の吸着・交換・戻りは減衰振動270ms。粒子に速度・重力・減衰を適用し、積分時間差は最大32ms。Canvasは入力を透過し、96粒子を上限とする。描画期限は560msで、実測では次の描画コールバックで終… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L376)
- Chromium 156 headless、Linux Debian環境、AMD EPYC 9V74、DPR 1、モバイルタッチ模擬。下表は各条件の1サンプル。フレーム間隔は描画コールバックの差、処理時間はCanvasコールバック内のJS計測（GP… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L377)
- 固定シードで0.1.25-testと演出あり・軽減のHP、敵HP、手札、ターン、ログ、戦闘乱数消費を照合。勝利・敗北、5/25攻撃イベント、回復、固有技、敵ブレス、背景移行、降臨連戦・中断、五枠・長押し・リキャスト・タイマー、旧セーブと報酬、単発・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L388)
- 複数タブの召喚は別コミット `99e32be`。修正前は2タブの結果IDが5と16に分かれ、保存は後者に上書きされた。セーブごとのWeb Locksで召喚と開封を排他し、保存が更新済みのタブからの書き込みを拒否。再読込後は確定結果を開封できる。2タ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L389)
- 画像生成0回。既存画像と戦闘数値は維持。WebKit・iPhone実機、実機GPU負荷、長時間連戦は未検証。main反映・正式公開なし。[320px着弾・回復](art-direction/reviews/task-041/attack-320.p… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L390)

指示の要求

- 0.1.25-testを基準に共有ブランチで実施。5体編成・正方形5枠・小型味方UI・攻撃予告・5秒タイマー・既存画像を維持。実際の戦闘イベントから演出を生成し、各フィールドから敵へ属性別の攻撃軌跡、着弾光・粒子・衝撃波、敵の短い反動、ダメージ数字… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L326)
- パネルの指追従は遅延させず、離した後の吸着・交換・戻りにばねと減衰、粒子に速度・重力・減衰等の軽量な物理ベース処理を用いる。固定時間ステップまたは時間差の上限を設け、低FPSでもゲーム判定に影響させない。描画レイヤーは入力を遮らず、タイマー・長押し… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L327)
- 320/390px Chromiumで攻撃イベント数と表示、HP・勝敗・乱数の演出有無一致、連続攻撃・回復・固有技・連戦・タイマー・パネル操作・長押し・召喚・旧セーブ・キャッシュを回帰検証。各幅の配置40回・拒否50回を再確認。通常/多粒子/軽減時… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L328)

## TASK-042 — リーダースキル試験実装

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L392)、[`0184568`](https://github.com/AGgameboy/astral-code/commit/0184568)、[`6f2826b`](https://github.com/AGgameboy/astral-code/commit/6f2826b)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.27-test。全30体の属性・暫定種族・レアリティ・既存能力を照合し、枠0の1体だけに暫定スキルを設定。属性・種族・混成条件付き攻撃、最大HP、回復パネルの候補を用意。編成画面に発動状態と編成HP、図鑑と長押し詳細に効果・条件を表示… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L394)
- Chromium 320×568・390×844で、旧セーブの先頭維持、枠0の変更と再読込、空リーダー、混成条件、種族と未分類の境界を確認。最大HPは編成・出撃・次戦で1,426、連戦で現在HPを保持。固定条件の2発はリーダーなし440／あり484… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L395)
- 14編成・6難度・4条件・9シードの3,024試行と、絶級代替編成の144試行を比較。高レア混成は補正なし4/9から最大6/9、別高レアは6/9から最大7/9。簡易操作は今回の絶級比較で全敗。主要候補IDを外した代替の勝利も確認。敵数値・報酬は据え… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L396)
- 回帰は5体と正方形枠、配置各幅40/40・拒否50/50、長押し・リキャスト・5秒タイマー、予告、連戦・中断・報酬、既存画像、キャッシュ0.1.26-test→0.1.27-test、召喚の開始・復帰・保存失敗・2タブ排他を確認。最初の320px試… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L397)
- WebKitと実機は未検証。Web Locksがない環境では従来どおり召喚の更新を拒否し、星石を消費しないことをChromeの非対応模擬で確認。新規画像生成0回。原画変更・main反映・正式公開なし。[320px編成](art-direction/… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L398)

指示の要求

- 0.1.26-testを基準に共有ブランチのみで実施。全30体の既存属性・種族候補・能力・レアリティを照合し、リーダースキルを個別に設計して根拠と一覧をBATTLE_DESIGN.mdに記録。枠0のリーダーのみ発動、空枠は無効、他4体のリーダースキ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L333)
- HPは出撃時に一度算出し連戦で維持。通常攻撃・強攻撃・属性相性・種族補正との計算順、丸め、対象範囲を明記し固定ダメージ・固有技への意図しない適用を防止。編成画面・図鑑・長押し詳細に効果、対象、発動状態を表示。編成時のHPと戦闘時の一致、旧セーブの先… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L334)
- 同一編成でリーダーのみ変更または効果無効の比較を行い、初期・中間・最大育成、低高レア、同種・混成、有利属性、標準・簡易操作を複数シードで比較。絶級が最大育成高レア・シナジー・操作を要求する方針を維持し、特定一体必須や安定圧勝を避ける。敵数値は今回変… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L335)

## TASK-043 — ヴァルガス第三形態・特殊ギミック試験

- 指示時点の状態　試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L400)、[`d097922`](https://github.com/AGgameboy/astral-code/commit/d097922)、[`f954a72`](https://github.com/AGgameboy/astral-code/commit/f954a72)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.28-test。神級・絶級の最終戦にHP20%以下の第三形態「炎獄臨界」。第二段階50%、予告ブレス、連戦、敵HP・攻撃倍率と報酬を維持。既存画像にCSSを追加。新規画像生成0回。形態の逆戻り、HP回復、閾値を一撃でまたいだ場合の行動… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L402)
- 1枠を予告して1ターン封印し、4ターン周期で次の枠へ進む。水属性攻撃で解除できる一度限りの属性障壁は最大2ターンで消滅。封印枠に置こうとしても手札とタイマーを維持。予告・残りは敵の長押しで確認できる。攻撃頻度を上げた単独案では絶級の代替編成が2/9… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L403)
- 共通9シードで5候補3,060試行、追加36シードで4,896試行。採用案の絶級は高レア混成13/36、別高レア27/36で旧方式と同数。ID5なし31/36、ID6なし6/36、ID25なし5/36。高レア混成の障壁解除は発動19回中11回。勝利… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L404)
- 旧イベント6はTASK-039/042両方の試験で未解放のまま開始して前の戦闘結果を拾っていた。旧イベント進行5を設定し、開始直後にモード・ステージ・未終了を確認して両コミットを再試験。初期5体は両版9/9。既往表を訂正し、ゲーム側の旧イベント進行… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L405)
- Chromium 320×568・390×844で50%/20%閾値、撃破、初級〜超級側の既存動作、封印へのタップ・ドラッグ、残る枠への配置、予告、障壁の解除・自然終了、長押し、演出軽減を確認。封印ボタンはアクセシビリティ上無効であるため、テストの… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L406)
- WebKit、実機、長期難度は未検証。正式公開・main反映・第三者素材追加なし。[320px第三形態](art-direction/reviews/task-043/phase-three-320.png)・[390px第三形態](art-dir… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L407)

指示の要求

- 0.1.27-testを基準に共有ブランチのみ。既存ヴァルガス第二形態・予告ブレス・連戦を保全し、神級・絶級の最終戦に第三形態を試験追加。暫定閾値は既存第二形態HP50%以下、第三形態20%以下。HP全回復なし、段階逆戻りなし、閾値を一撃で跨ぐ場合… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L340)
- 特殊ギミック候補は予告付き1枠封印（次の1ターン、連続封印なし、残り4枠を操作可能）、属性障壁（予告された有利属性攻撃で解除可能、永久無敵禁止）、第三形態の攻撃頻度変化。まず個別に試し、組合せは実測で採用判断。全難度で基本5秒を維持し時間短縮は保留… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L341)
- TASK-042の編成・乱数条件を再利用し、旧版・各ギミック単独・採用組合せを比較。標準/簡易操作、初期/中間/最大、低高レア、同種/混成、リーダー有無、主要キャラを外した代替編成で勝率・勝利時残HP・ターン・解除率を報告。9シードに加え可能なら独… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L342)

## TASK-044 — 既存キャラクター2.5Dアニメーション技術試験

- 指示時点の状態　試験実装完了・全体展開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L409)、[`a984fd8`](https://github.com/AGgameboy/astral-code/commit/a984fd8)、[`ec9ae3a`](https://github.com/AGgameboy/astral-code/commit/ec9ae3a)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.29-test。対象はイグニス（ID 3）とアステル（ID 15）の図鑑詳細および初獲得時の召喚詳細。既存大型絵をCanvasで再描画し、全体の均一な呼吸スケール（最大+0.6%）と周辺の微光粒子5点を重ねる。戦闘と図鑑一覧のカードは… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L411)
- 各原画の髪・布・背景に対し、露出している内側だけを座標マスクで指定。各マスクを4三角形に分け、境界を固定して中心点だけを別位相で変形し、既存画素を合成。全体呼吸と異なり、これらは局所のメッシュ変形。背景の視差は露出区画に限定し、キャラの裏側や輪郭外… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L412)
- 演出軽減、OS低モーション、スクロールで画面外、背景タブ、低描画頻度で元のimgに戻る。描画間隔が65ms超の状態が8回蓄積した試験では、その表示中は静止を維持。離脱・ダイアログ終了時にRAF・監視を解除しCanvasを削除、描画バッファ寸法を0に… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L413)
- 静止比較は320/390px、両キャラで0.1.28-testの図鑑と画素差0。初回は画像とラッパーで角丸が二重にかかり56画素に差が出たため、ラッパーの角丸を外して再確認。アニメーションの連続フレームを目視し、顔・輪郭に破綻は見つからなかった。背… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L414)
- Chromium 156 headless、Linux、モバイル模擬、DPR 1、32秒以上の連続表示。JSの描画コールバック計測でGPUを除く。320pxは1,092フレームで間隔中央値33.3ms、最大229.4ms、描画中央値0.2ms、最大… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L415)
- 320/390pxで配置40/40・拒否50/50、5秒、長押し、リキャスト、連戦、第三形態、旧セーブ、単発・10連・復帰と召喚排他を確認。初獲得試験では抽選乱数の呼び出し2回を確認。0.1.28-test→0.1.29-testのキャッシュ移行も… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L416)
- 30体への展開費用の概算は、既存大型絵が利用可能な1体につきマスク作成と2幅の確認で30〜60分。全30体なら15〜30時間相当で、今回は上限の見積もりに大型絵の追加制作を含めていない。現行の大型絵は8体分。残り22体には採用済みの高解像度原本の有… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L417)
- [イグニス静止比較](art-direction/reviews/task-044/compare-3.png)・[連続4フレーム](art-direction/reviews/task-044/motion-3.gif)／[アステル静止比較](a… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L418)

指示の要求

- 0.1.28-testを基準に共有ブランチのみ。既存大型絵のイグニス(ID3)とアステル(ID15)を暫定試験対象とし、原画・顔・衣装・配色・体型・構図・カードを変更しない。まず既存画像の微小な呼吸・奥行き視差・光粒子を実装し、次に原画から分離可能… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L347)
- 図鑑詳細と初獲得召喚の大型絵で試験。操作を遮らず、演出軽減・画面離脱・背景移行・再表示・低負荷時の静止画フォールバックを実装。戦闘の小型顔アイコンは静止維持。既存戦闘・召喚の結果、乱数、保存、難度、報酬を変更しない。320/390pxで原画との静止… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L348)
- WORK_REPORT.mdに実装した動きと未実装を区別し、静止比較画像と可能なら短い動画または連続フレーム、実測、未検証、全30体への展開費用・素材要件を記録。共有ブランチへcommit/push/remote照合。全体展開・新キャラ・形態別新規… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L349)

## TASK-045 — ヴァルガス形態別イラスト制作・切替試験

- 指示時点の状態　試験実装完了・AG画風承認済み（正式公開保留）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L420)、[`d684e9d`](https://github.com/AGgameboy/astral-code/commit/d684e9d)、[`f018b8e`](https://github.com/AGgameboy/astral-code/commit/f018b8e)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.30-test。現行の第一形態 `art/raids/valgas.webp`（741×768、204,440バイト）とTASK-033原本を照合。画像生成機能を確認し、第二形態1回、第三形態1回、計2回。再生成・追加生成0回。第二は… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L422)
- 第二は左へ身を乗り出す姿勢で、橙色の胸部三条と翼の付け根の発光を強調。第三は正面で、黒い層状肩装甲を突き出し、三条を白熱した臨界核に集約。両方とも長い吻、黒い湾曲した節角2本、翼膜、熔岩の亀裂が読める。角の鎖は第二には見えるが、第三には目立つ描写が… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L423)
- 第二・第三の原本は各1903×826、3,173,062／3,044,891バイト。生成ツール出力とバイト一致。配信用WebPは各1280×556、253,830／251,534バイト。確認JPEGは各1024×445、198,326／198,41… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L424)
- HP50%以下で第二、神級・絶級の最終戦の20%以下で第三。連戦・再挑戦で画像状態を初期化。切替中は第一形態を残し、候補のロード成功で切替。候補ロードを強制失敗させた場合も第一形態が表示され、次の挑戦で再取得できた。切替は候補表示ごとの短いフェード… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L425)
- 320×568・390×844のChromiumで50%/20%境界、一撃で両閾値を通過、撃破、超級では第三を表示しないこと、各形態の実画面、再挑戦、連戦、ロード失敗、演出軽減、封印・障壁、長押し、リキャスト、旧セーブ、単発・10連、召喚排他を確認… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L426)
- 成果物：[第二原本](art-direction/reviews/task-045/phase-2-original.png)・[第二JPEG](art-direction/reviews/task-045/phase-2-preview.jpg)… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L427)
- 戦闘画面：[320px第一](art-direction/reviews/task-045/battle-320-1.png)・[第二](art-direction/reviews/task-045/battle-320-2.png)・[第三](a… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L428)

指示の要求

- 0.1.29-testを基準に共有ブランチのみ。既存の自作ヴァルガス原画・設定・実際の画像パスと戦闘表示を確認し、第一形態は既存原画を維持。第二形態（HP50%以下）と第三形態「炎獄臨界」（神級・絶級HP20%以下）の専用イラスト各1枚を制作候補と… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L354)
- 原画を上書きせず別ファイルで管理。各形態の比較画像、320/390pxの実際の戦闘画面、輪郭・顔・角・翼・構図・解像度・容量の確認結果を提出。候補を試験版で切替表示し、形態閾値・撃破・一撃での閾値通過・再挑戦・連戦・画像ロード失敗時の原画フォールバ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L355)
- 320/390pxの配置40/40・拒否50/50、封印・障壁・長押し・リキャスト・連戦・旧セーブ・召喚排他・キャッシュを回帰検証。WORK_REPORT.mdに生成実績、使用素材、比較、失敗、未検証を記録し共有ブランチへcommit/push/r… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L356)

## TASK-046 — ヴァルガス降臨専用前哨敵の制作・試験実装

- 指示時点の状態　試験実装完了・AG画風承認済み（正式公開保留）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L430)、[`c7d5704`](https://github.com/AGgameboy/astral-code/commit/c7d5704)、[`8c226bd`](https://github.com/AGgameboy/astral-code/commit/8c226bd)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.31-test。旧前哨戦の通常素材・属性・HP式・攻撃式・行動を照合。炎の紅蓮獣を「熔岩の幼竜」、風の嵐翼竜を「竜門の守護竜」、闇の影獣と無の機神の守護者を「炎獄の装甲獣」に置き換えた。装甲獣は同一絵で闇・無の両配置に登場し、戦闘・長… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L432)
- 既存の自作 `art/raids/valgas.webp` のみを各回の実画像参照に使用し、3種を各1回、計3回生成。追加生成0回。原本は生成出力とバイト一致。幼竜は大きな目と巻き尾で岩場から跳躍、装甲獣は牙と低い四足シルエット、守護竜は細い首と翼… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L433)
- 原本は各1902×827。幼竜2,404,533、装甲獣3,057,969、守護竜2,593,064バイト。配信用WebPは各1280×557で150,822／227,280／167,244バイト。確認JPEGは長辺1024pxで137,384／1… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L434)
- Chromium 320×568・390×844で全6難度22戦の順・固有画像・属性、敵長押し、再挑戦、読込失敗、通常と旧イベントの旧画像を確認。旧版と試験版の14編成×9シナリオ（通常1・45、旧イベント6、降臨6難度）×9シードを照合。各版1,… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L435)
- 配置は各幅40/40・拒否50/50。5秒、封印・障壁、形態閾値、リキャスト、旧セーブ・旧報酬、召喚排他と復帰、2.5Dの静止比較・再表示、キャッシュ0.1.30-test→0.1.31-testと新規3素材の事前取得を確認。WebKit・実機・長… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L436)
- [比較JPEG](art-direction/reviews/task-046/comparison.jpg)・[参照順](art-direction/reviews/task-046/references.txt)。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L437)
- 熔岩の幼竜 [原本](art-direction/reviews/task-046/hatchling-original.png)・[確認JPEG](art-direction/reviews/task-046/hatchling-preview.… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L438)
- 炎獄の装甲獣 [原本](art-direction/reviews/task-046/armoured-beast-original.png)・[確認JPEG](art-direction/reviews/task-046/armoured-bea… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L439)
- 竜門の守護竜 [原本](art-direction/reviews/task-046/gate-guardian-original.png)・[確認JPEG](art-direction/reviews/task-046/gate-guardian… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L440)

指示の要求

- 0.1.30-testを基準に共有ブランチのみ。既存の降臨前哨戦の敵・画像・属性・数値・行動を調査し、通常クエスト素材の流用を解消する。暫定候補は熔岩の幼竜、炎獄の装甲獣、竜門の守護竜の3種。ヴァルガスと同じ世界観の独自デザインで、シルエット・姿勢… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L361)
- 初級2、中級3、上級3、超級4、神級5、絶級5戦を維持し、前哨戦を専用敵に置換。高難度では同一専用敵の再登場を許容。今回は既存各戦の属性・HP・攻撃・行動・報酬を維持し、見た目と名称のみ変更。新ギミックや数値調整は後続。通常・旧イベントの敵と画像を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L362)
- 320/390pxで全6難度の敵順・画像・表示範囲、顔や輪郭の視認性、既存戦闘結果の固定シード一致、配置40/40・拒否50/50、5秒、封印・障壁、リキャスト、旧セーブ、召喚排他、2.5Dを回帰検証。WORK_REPORT.mdに生成回数、実画面… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L363)

## TASK-047 — プレイアブル60体への拡充・第一段階

- 指示時点の状態　試験実装完了・AG画風承認済み（正式公開保留）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L442)、[`4856293`](https://github.com/AGgameboy/astral-code/commit/4856293)、[`819ca70`](https://github.com/AGgameboy/astral-code/commit/819ca70)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 試験版0.1.32-test。既存30体を実コードから棚卸しし、追加30体のID・能力・数値・取得候補を[設計表](ROSTER_DESIGN.md)に記録。今回は各属性1体、計6体（ID 30〜35）のみ試験召喚に追加。既存IDと既存未分類6体を… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L444)
- イグニス・アステル・ノクティス・ゼロの既存自作絵から、各回に2点を実画像入力。新規生成6回、追加生成0回。原本は各1024×1536。配信用大型絵は長辺1024px、同一原本から顔カード320×320を作成。各確認JPEGは長辺1024px、500… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L445)
- レア別確率・天井回数・星石消費・排他は維持。同レア内の個別通常確率は★3 8.81667→6.6125%、★4 4.375→3.5%、★5 1.5→1.33333%、★6 0.0125→0.01111%。天井時の★6内個別は12.5→約11.111… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L446)
- 既存14編成×9シナリオ×9シードで旧版と各1,134試行の記録が一致。新規混成の絶級は7編成×補正有無×9シード。ルミナ先頭の既存混成は3/9、全新規混成と機械4体は0/9。[試験条件・勝敗・残HP・ターン](ROSTER_DESIGN.md#試… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L447)
- Chromium 320×568・390×844で旧セーブ、6体の図鑑・召喚画像・NEW、天井、育成上限、5体編成、リーダー、種族・強攻撃予告・固有技、召喚排他、配置各幅40/40・拒否50/50、降臨・第三形態、2.5D、キャッシュ移行を確認。検… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L448)

指示の要求

- 0.1.31-testを基準に共有ブランチのみ。既存30体のID・属性・レア・種族候補・能力・画像・進化・排出設定を実コードから棚卸しし、新規30体の設計表を作る。各属性5体追加を暫定目標とし、既存分布を踏まえて★3〜6を配分。竜・神・魔・精霊・獣… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L368)
- 今回は30体の設計と各属性1体の計6体の試験制作・実装まで。6体のレアは既存分布に基づき選定し、種族とポーズを多様化（正面・左向き・右向き・俯瞰等、同一方向偏重を避ける）。既存ASTRAL CODEの自作画風を維持し、既存キャラ原画を変更しない。各… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L369)
- 試験版の6体は既存無料召喚のレア別確率・天井・保存排他を維持して追加し、同レア内の個別確率変化を報告。限定報酬用の候補は通常召喚に混ぜない。既存30体の性能・敵数値・報酬を変更しない。旧セーブ、図鑑、5体編成、全種族補正、リーダー、攻撃予告、技、育… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L370)

## TASK-048 — 召喚確率監査・残り24体制作準備

- 指示時点の状態　監査完了・確率変更未承認
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L450)、[`3c5505b`](https://github.com/AGgameboy/astral-code/commit/3c5505b)、[`7e41c71`](https://github.com/AGgameboy/astral-code/commit/7e41c71)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.32-testを監査。初期公開履歴の★6 3%が da23d26（2026-11-29 08:15:54 UTC）で0.1%に変わり、★3が50→52.9%になった。変更理由・承認記録は確認できず。100回天井と自然当選時のリセットを確認。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L452)
- 打切り幾何分布と天井カウンターの確率遷移で比較。★6までの期待回数は0.1%で95.208回、3%で31.748回。初期星石3,000の30回で★6が出る確率は2.96%／59.90%。通常45面と旧イベント6面を各1勝しても、初期分と合計で84回… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L453)
- [監査テスト](tests/summon_audit.py)を320×568・390×844のChromiumで実行。抽選区間1,000中点、境界8点、画面表示と排出一覧、36体、99→100回の天井、自然★6、10連途中の天井、100／1,000… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L454)
- 残24体の属性・レア・種族の設計表との一致、自作参照ファイル、限定候補6体の除外計画を確認。[4バッチの制作計画](ROSTER_PRODUCTION_PLAN.md)に各IDのポーズ・大型絵とカード構図・プロンプト草案・参照順、進化未実装・HP成… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L455)

指示の要求

- 0.1.32-testを基準に共有ブランチのみ。現行★6通常0.1%と当初設計案3%の差をgit履歴・設計書・コード・画面から調査し、変更時期・根拠・天井回数・星石入手量を確認。不明は不明と記録。現行0.1%と候補3%（★3 50%、★4 35%、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L375)
- ROSTER_DESIGN.mdの残り24体について種族・属性・レア・役割・ポーズ・大型絵とカードの構図を精査し、6体ずつの4バッチ制作計画とプロンプト草案を作成。限定候補6体は通常召喚から除外する設計を維持。先行6体の比較画像は監督目視済みだがA… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L376)
- 既存コードの変更は監査用テストと文書のみ。WORK_REPORT.mdに根拠・計算式・実測・未確認・制作計画を記録し共有ブランチへcommit/push/remote照合。main反映・正式公開・第三者素材転載禁止。TASK-045/046/047… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L377)

## TASK-049 — 排出率固定・育成素材・クエスト拡充設計

- 指示時点の状態　設計・固定確率検証完了
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L457)、[`b6c8041`](https://github.com/AGgameboy/astral-code/commit/b6c8041)、[`92ce348`](https://github.com/AGgameboy/astral-code/commit/92ce348)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- AG追加方針（main 8f327f0）を反映。通常の★6 0.1%・★5 12%・★4 35%・★3 52.9%と100回天井を固定。0.1.32-testの運用ファイルに3%設定は見つからず、TASK-048の比較値は履歴資料として保全。監査テ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L459)
- [育成設計](GROWTH_DESIGN.md)に200G・Lv50上限・攻撃+12/段階・HP固定・進化未実装を記録。属性鉱・共通素材・進化専用素材、無料採取の初級〜上級、費用3案、既存レベルを維持する移行と排他を設計。独立計算では候補AのLv1… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L460)
- [拡充設計](QUEST_EXPANSION.md)に通常150面・通常イベント60面・降臨12×6難度の3段階、属性・戦闘形式、初回と復刻の受領規則を記録。比較用の新規初回供給は累計28,500星石。期間課題の全消化例は26回/月で、0から★6保… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L461)
- 320×568・390×844のChromiumで確率境界・表示、単発・10連・天井、既存セーブ・召喚排他、降臨・旧イベント報酬・長押し・リキャスト、配置各幅40/40・拒否50/50を確認。WebKit・実機・長期バランスは未検証。運用コード・敵… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L462)

指示の要求

- AG明示指示により通常召喚の★6 0.1%、★5 12%、★4 35%、★3 52.9%、100回天井を固定。3%復元候補の実装・試験指示を撤回。既に候補を作成済みなら通常設定への適用を禁止し、候補設定を除去または無効化して報告。確率・表示・天井の… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L382)
- 現行の強化・HP成長・進化を棚卸しし、GROWTH_DESIGN.mdにゴールドと強化素材を併用する設計を記録。属性別素材、全属性共通素材、進化素材の区別、必要数・ドロップ・周回負担・旧セーブ移行を比較。既存育成済みレベルを下げない。素材採取専用ク… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L383)
- QUEST_EXPANSION.mdにノーマル150面、通常イベント60面、降臨12ボス各6難度を暫定目標として段階計画を作る。現行報酬を実コードで棚卸しし、初回クリア星石、イベント再開催、繰り返し無料入手の候補、総供給・月間召喚数・天井到達期間を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L384)
- 320/390pxで既存召喚・保存・戦闘、配置40/40拒否50/50を回帰確認。WORK_REPORT.mdに実測・未検証を記録し共有ブランチへcommit/push/remote照合。新規画像生成0回。TASK-050の残24体制作は承認済みで… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L385)

## TASK-050 — 残り24体の制作・試験実装

- 指示時点の状態　60体試験実装完了・公開保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L464)、[`2a4a416`](https://github.com/AGgameboy/astral-code/commit/2a4a416)、[`2d6cf85`](https://github.com/AGgameboy/astral-code/commit/2d6cf85)、[`6d2ae46`](https://github.com/AGgameboy/astral-code/commit/6d2ae46)、[`2762925`](https://github.com/AGgameboy/astral-code/commit/2762925)、[`86ffbe1`](https://github.com/AGgameboy/astral-code/commit/86ffbe1)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- A（0.1.33-test、ID 36/40/44/48/52/56）：6回生成、作り直し0。42体／通常42体。既存自作素材2点ずつを参照し、原本・確認JPEG・比較・カード・使用プロンプトと順序を保存。ID 40/52/56は草案より装飾が多い… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L466)
- B（0.1.34-test、ID 37/41/45/49/53/57）：6回生成、作り直し0。48体／通常47体。限定候補57は図鑑で入手不可を明示し、通常・天井から除外。ID 41/57は装飾が草案より多め。320/390pxで旧セーブ、図鑑・召… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L467)
- C（0.1.35-test、ID 38/42/46/50/54/58）：6回生成、作り直し0。54体／通常50体。限定候補38・42・54を除外。42の顔は人型でポンプと可動装甲を併用、58は正面と星核をカードに残す。320/390pxで図鑑・限定… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L468)
- D（0.1.36-test、ID 39/43/47/51/55/59）：6回生成、作り直し0。60体／通常54体。47・51を追加除外し、限定6体を通常・天井双方から外した。55は実顔と手の覆面をカードに収めた。320/390pxで図鑑、既存セーブ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L469)
- 4バッチ累計24回、追加生成0回。各原本は生成出力とバイト一致。各確認JPEGは長辺1024pxで500KB未満、同原本由来の顔カード320×320。各バッチに実プロンプト・自作参照順・比較JPEG・320/390px編成／戦闘キャプチャを保存。既… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L470)
- 最終回帰で既存14編成×9シナリオ×9シードの1,134試行が0.1.32-testと一致。最終60体の配置は各幅40/40・拒否50/50、5秒・連続タップを確認。新規7編成×神絶2難度×リーダー有無×9シードの252試行では、神級で獣5が9/9… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L471)
- 実機・WebKit、手動の全編成と長期バランスは未検証。星石報酬、育成コード、TASK-049の未承認数値、main、公開設定は変更なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L472)

指示の要求

- ROSTER_PRODUCTION_PLAN.mdとROSTER_DESIGN.mdに従いID36〜59を6体ずつ4バッチで制作。各バッチで大型絵と同一原画由来の顔カード、比較JPEG、生成記録、能力・種族・リーダー・固有技、旧セーブ互換を確認しc… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L393)
- 各バッチで320/390pxの図鑑・編成・召喚・NEW・育成・戦闘・排他・キャッシュを検証。最終60体で配置40/40拒否50/50、既存編成固定シード比較、新規種族編成の神絶級試験、個別排出率を報告。TASK-049の確率・育成候補を無断で本適用… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L394)

## TASK-051 — 素材採取クエスト・強化システム試験実装

- 指示時点の状態　試験実装完了・報酬正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L474)、[`a60f5bc`](https://github.com/AGgameboy/astral-code/commit/a60f5bc)、[`873d342`](https://github.com/AGgameboy/astral-code/commit/873d342)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.37-test。6属性鉱と星塵をセーブに追加。既存レベル・所持・通貨・天井を維持し、旧セーブの素材は空。素材採取は属性6×初級・中級・上級の18通り、通常STAGE 5／20／40で解放。既存敵素材を再利用し、最終戦勝利時だけ素材とGを付与… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L476)
- 200G/段階、Lv50、攻撃+12を維持。鉱・高Lvの星塵を併用し、強化画面に単回／複数段階費用・不足と採取導線を表示。召喚と同じセーブ単位の排他を利用し、受領ID／素材／Gまたは強化Lvを一括確定。保存失敗で残高・Lvは変わらず、採取結果には未… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L477)
- 案Aの鉱94・星塵45／体は維持し、保証報酬を2/1/180G、3/2/300G、5/3/550Gに増やす試験案を採用。初期G1,500から各難度だけで1体を最大にする場合は47／32／19勝。5体別属性では264／160／95勝。初級の5体育成は… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L478)
- 9シード×3編成×3難度の81試行。属性はシードを6で割った余り（未出の属性選択は画面試験）。Lv1は4体ID0/4/8/12、Lv25は30/31/32/33/35、Lv50は43/6/7/25/41。各ターン最大7配置・既存技を利用する操作モデ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L479)
- Chromium 320/390pxで全18選択、解放境界、連戦、報酬、一括強化、Lv50、不足、再読込、二重通知と連打、保存失敗、2タブ同時強化・同時採取受領を確認。固定召喚率と100回天井、限定6体除外、60体図鑑、降臨第三形態、通常・旧イベン… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L487)
- 新規画像生成0回、既存画像・敵数値・星石報酬は維持。進化・分類変更はTASK-052の後続課題。main反映・正式公開なし。[採取320px](art-direction/reviews/task-051/gather-320.png)・[390p… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L488)

指示の要求

- 0.1.36-testを基準にGROWTH_DESIGN.mdを参照。6属性鉱と共通星塵の所持・表示、対象属性選択×初級中級上級の無料反復採取クエストを試験実装。解放候補は通常5/20/40、1/2/2〜3戦。既存敵素材を暫定利用し新規画像生成なし… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L407)
- 強化はGと対象属性鉱、上位Lvで星塵を消費。現行200G/段階、Lv50、攻撃+12を維持。候補Aの94鉱45星塵と採取報酬を比較基準とし、上級採取のみで1体最大強化15〜20勝程度を暫定目標に保証ドロップ増加案を比較し、5体の育成負担・通常進行・… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L408)
- 旧セーブのLv・所持・通貨維持、素材未定義は空、遡及請求なし。採取報酬と強化は既存保存排他を利用し残高・Lv・受領を一括確定。二重勝利通知、連打、複数タブ、保存失敗、再読込、上限、素材不足を検証。召喚★6 0.1%、★5 12%、★4 35%、★3… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L409)
- 320/390pxで全18採取選択、解放・報酬・強化・旧セーブ・召喚排他・60体図鑑・戦闘・配置40/40拒否50/50・キャッシュを回帰検証。初期/中間/最大編成で採取勝率とターン数、可能なら手動所要時間を測定。WORK_REPORT.mdに比較… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L410)

## TASK-052 — 人型・非人型分類と既存キャラ進化設計

- 指示時点の状態　設計完了・詳細承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L490)、[`27b07a4`](https://github.com/AGgameboy/astral-code/commit/27b07a4)、[`c57f80a`](https://github.com/AGgameboy/astral-code/commit/c57f80a)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 状態：設計・現行版の回帰検証完了。実装と新規制作はAG承認待ち。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L492)
- [EVOLUTION_DESIGN.md](EVOLUTION_DESIGN.md) にカード60体と専用大型絵38体をコードと照合した分類表を記録。人型55体、指定非人型5体（36・38・45・48・58）、造形の要確認0体。コード上の種族未分類… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L493)
- 旧限定6体のうち人型5体を召喚候補、38を素材候補とした。提案の★3/4/5/6は12/15/14/14体で空プールなし。100回天井と固定率を維持する個別率・初期配布例外・旧所持保全を記載。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L494)
- 各属性1体（3・7・11・15・19・23）に進化前候補を指定し、既存原画を進化後に使う同一ID案とLv50維持・Lv70比較を提示。通常ルートの素材周回は並行抽選で期待6.17勝、最大10勝。実測値ではなく提案値からの計算。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L495)
- Chromiumの320px・390px両幅で★6 0.1%・★5 12%・★4 35%・★3 52.9%、100回天井、10連途中の天井、旧セーブの継続、採取18選択、同時受領・同時強化の排他、保存失敗と再読込を確認。タッチ配置は各幅とも成功40… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L496)
- 要承認は用途・召喚区分、初期配布例外、先行候補と段階差、素材レシピ・保証、旧非人型の任意変換。画像生成0回。原画・稼働コード・抽選・報酬を維持。共有ブランチは `task/001-water-art-study`。main反映・正式公開なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L497)

指示の要求

- 0.1.37-testを基準に全60体の実画像とコードを照合し、ID・名称・属性・レア・種族・人型/非人型/要確認・現行入手経路・変更候補をEVOLUTION_DESIGN.mdに記録。AG指定36,48,45,58,38は非人型進化素材へ。人型は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L427)
- 既存人型原画を進化後として活用し進化前を追加する対応表を作成。全員一律ではなく原画と設定に応じた候補を提示。同一ID内形態管理を第一候補に、召喚時形態、既存所持者の強制退化禁止、非人型の既存所持/育成/編成の保全と任意変換補償案、図鑑・編成・種族補… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L428)
- 進化前先行制作候補を各属性1体まで選び、既存原画との顔・髪・武器・設定の連続性、装備の段階差、背景分布を設計。ID40/56はAGの好みとして記録するが模倣指示なし、原画維持。紫遺構・星空偏重を避け、森林/海底/火山/砂漠/街/工房/雪原/天空、時… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L429)
- 今回は分類・設計・独立計算のみ。抽選プール・所持データ・運用コード・敵数値・報酬変更禁止。320/390pxで固定率・天井・旧セーブ・採取/強化排他・配置40/40拒否50/50を回帰検証。WORK_REPORT.mdに分類集計、比較、承認事項、未… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L430)

## TASK-053 — 進化システム試験実装・進化前6体制作

- 指示時点の状態　試験実装完了・原画正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L499)、[`7e01683`](https://github.com/AGgameboy/astral-code/commit/7e01683)、[`dc2291f`](https://github.com/AGgameboy/astral-code/commit/dc2291f)、[`76a3e35`](https://github.com/AGgameboy/astral-code/commit/76a3e35)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 共有試験版 0.1.38-test。人型55体を召喚対象とし、旧限定の人型42・47・51・54・57も対象に追加。★3/4/5/6の候補は12/15/14/14体、固定率52.9%/35%/12%/0.1%、100回天井。非人型36・38・45・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L501)
- 先行6体（3・7・11・15・19・23）を初取得時は進化前とし、同じIDでLv50から進化。既存所持は既存形態から利用する。レア・技・リーダーの定義は従来どおり。Lv50で進化前はHP522／攻撃788、進化後はHP550／攻撃799。上限50の… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L502)
- 通常の進化片は25%／5勝目、イベントは35%／4勝目、降臨は50%／3勝目。属性印と種族印はクエスト画面で選択でき、40%／4勝目と50%／3勝目。素材と従来報酬、勝利受領、保証を同一保存にまとめた。進化片2個はID順で消費し、進化画面に消費対象… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L503)
- 神絶級をセレス・リネ・カイ・ネリオ・ラキの5体で固定9シード試走。他4体はLv50固定、各ターン最大7配置、上限60ターン。セレス進化前Lv50／進化後Lv50／進化後Lv70のいずれも1/9勝。同一勝利シードで18ターン、残HPは1372／140… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L504)
- 画像生成は各1回、計6回。再生成0回。各キャラの既存大型絵を対応する1枚だけ実画像で入力した。新規原本は1024×1536のPNG（約2.46〜3.17MB）、確認JPEGは長辺1024px（約184〜304KB）。同一原本からカード320×320… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L505)
- Chromium 320/390pxで旧所持・未開封・初取得・重複、固定率・天井・空プール停止、進化素材の確定救済、進化不足・成功・保存失敗・連打・別タブ、図鑑60体・編成・戦闘時の詳細、採取18選択、配置成功40/40・拒否50/50・誤配置0を… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L506)
- 共有ブランチ `task/001-water-art-study`。正式採用・main反映・公開は保留。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L507)

指示の要求

- EVOLUTION_DESIGN.mdの人型55/非人型5、旧限定人型42/47/51/54/57の召喚移行、初期4体配布例外、旧非人型所持維持を承認後に試験適用。★6 0.1%、★5 12%、★4 35%、★3 52.9%、100回天井を絶対維持… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L435)
- ID3/7/11/15/19/23の進化前を各1回計6回まで生成する候補。既存原画を実画像参照し同一人物・武器・顔・髪を維持、背景は設計書の街/海岸/森林/雪原/砂漠/工房を分散。原画上書き禁止、同一原本からカード、大型WebP、比較JPEG、生成… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L436)
- 同一ID形態管理、旧所持は既存形態、新規初取得は進化前、重複で退化しない。試験候補はLv50で進化、進化後上限70、既存Lv50能力を維持しLv51以降の費用・HP/攻撃成長を独立比較してから試験適用。Lv50維持案も比較し、進化前95%案と段階差… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L437)
- 320/390pxで旧セーブ移行、未開封召喚、全レア・天井、素材ドロップ保証、進化不足/成功/再読込/連打/複数タブ/保存失敗、図鑑・編成・長押し・戦闘、採取18、配置40/40拒否50/50、キャッシュを検証。神絶級の進化前後を比較。WORK_R… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L438)
- ### TASK-053 AG承認・実行開始（2026-11-30） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L441)
- 人型55体の召喚対象化（旧限定人型5体を含む）、非人型5体の進化素材化、進化前6体（ID3/7/11/15/19/23）の制作、Lv50進化・進化後Lv70上限の試験、設計書のドロップ率と確定救済の試験、既存所持キャラの形態・Lv・編成保全をAGが… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L442)
- 通常25%/5勝目、イベント35%/4勝目、降臨50%/3勝目の候補を検証。既存初期配布は維持し、旧非人型の強制変換は禁止。任意変換は別承認待ち。固定召喚率・100回天井・既存星石報酬を維持。正式採用・mainへのゲーム反映・公開は保留。試験結果と… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L443)

## TASK-054 — ノーマルクエスト拡充（45→75→110→150面）

- 指示時点の状態　試験実装完了・報酬正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L509)、[`4aa0178`](https://github.com/AGgameboy/astral-code/commit/4aa0178)、[`fee1bd8`](https://github.com/AGgameboy/astral-code/commit/fee1bd8)、[`3674f78`](https://github.com/AGgameboy/astral-code/commit/3674f78)、[`2c246c8`](https://github.com/AGgameboy/astral-code/commit/2c246c8)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 75面（3674f78）、110面（fee1bd8）、150面（0.1.41-test）の3段階を別コミットで追加。各段階で実コードから全ステージ定義を検査し、既存45面の敵データの一致、画像参照、追加初回星石の累計3,000／6,500／10,5… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L511)
- 新規面は初回星石100、毎勝利にG・最終敵属性の鉱・星塵。正式採用は保留。全105面を1勝ずつでG28,850・鉱285・星塵145。1体をLv1→50→70にする上級採取負担は採取のみ35勝、全追加通常を先に勝った場合24〜27勝（進化片・印は別… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L512)
- 固定9シード、最大60ターン、各ターン最大7配置の自動操作。初期Lv1は0/4/8/12、中間Lv25は30/31/32/33/35、高レアLv50は43/6/7/25/41、進化Lv70は7/3/11/15/19。各セルは勝数/9・勝利ターン中央… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L513)
- Chromium 320/390pxで章・解放・報酬表示、旧Lvと天井、別タブ・二重受領・敗北・離脱・保存失敗・再読込、105面分の連続解放・初回台帳・反復を確認。召喚固定率・100回天井・55体、進化と採取18、キャッシュとオフライン図鑑、配置各… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L526)
- 採取・強化の2タブ回帰は一括試験の初回に390pxの最終残高検証が失敗した。単独再実行では320/390pxとも成功。今回追加した通常勝利の2タブ受領試験は両幅で成功。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L527)

指示の要求

- 0.1.38-testとQUEST_EXPANSION.mdを基準に既存45面のID・解放・敵・星石100/G150の反復報酬・進化素材ルートを維持。直接ステージ選択→戦闘→報酬のまま、新規105面を75/110/150面の3段階で追加し各段階を別… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L448)
- 通常進行で強化素材を得られる追加報酬案を比較。Lv1→50→70の174鉱105星塵17800Gと進化片等を基準に、採取だけの負担と通常併用を比較。進化素材の既存率・保証・受領を維持。新規報酬は保存排他と一括確定、初回重複・連打・別タブ・敗北離脱・… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L449)
- 章別UI・進捗・解放・報酬表示を320/390pxで確認。初期/中間/高レア最大/進化Lv70編成で各章境界と最終面の勝率・ターンを比較し、既存45面と神絶級は数値変更禁止。全150面の到達可能性・ID重複・報酬・画像参照を検査。採取18、進化、旧… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L450)

## TASK-055 — イベントクエスト拡充（6→18→36→60面）

- 指示時点の状態　試験実装完了・報酬正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L529)、[`4764391`](https://github.com/AGgameboy/astral-code/commit/4764391)、[`8b22f7d`](https://github.com/AGgameboy/astral-code/commit/8b22f7d)、[`db8071c`](https://github.com/AGgameboy/astral-code/commit/db8071c)、[`c3a43cb`](https://github.com/AGgameboy/astral-code/commit/c3a43cb)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- TASK-054の初回失敗は、390pxで他の回帰を並行実行中に採取後の2タブ残高一致アサーションが失敗したもの。当時の実残高は未出力のため原因未特定。同じ操作で、320px・390px各12回を連続実行。強化後1300G・炎鉱8、採取後1480G… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L531)
- 18面（db8071c）、36面（8b22f7d）、60面（0.1.44-test）を別コミットで追加。段階ごとに旧6面の敵定義一致、新規ID、戦数・画像パス、初回合計1,800／4,500／8,100星石を静的検証。旧反復150星石・300Gと進… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L532)
- 通常45→46の難度逆転を記録。前回モデルでは高レアLv50の勝利ターン中央値が7→3、中間Lv25は6/9勝→9/9勝。既存通常・降臨の敵数値は維持し、総合調整は後続。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L533)
- 固定9シード、最大60ターンの戦闘試走。編成はTASK-054と同じ。表内は勝数と勝利ターン中央値、順に「種族補正あり・最大7配置」「種族補正なし・最大7配置」「種族補正あり・最大4配置」。リーダー効果は3条件で共通。試走は境界面のみで、全54面の… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L534)
- Chromium 320/390pxでテーマ選択、旧イベント再勝利、追加54面の連続解放・初回星石8,100、前衛のみの突破・敗北・撤退で無付与、二重通知、再読込、交換の保存失敗・別タブ・連打を確認。受領試験は勝利処理を直接呼び出した。通常150面… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L549)

指示の要求

- 0.1.41-testとQUEST_EXPANSION.mdを基準。先にTASK-054の390px採取/強化2タブ残高試験の初回失敗を調査し、再現条件・ログ・原因を記録。両幅で連続10回以上の競合試験、保存失敗・古いタブ・二重受領を検証。実バグな… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L455)
- 既存イベント6面のID・敵・反復星石150/G300・進化素材経路を維持。追加54面を18/36/60面の3段階で別commit。テーマ別イベント群、属性・敵編成・連戦・特殊行動・ボスを分散し、通常との差別化。初回星石150（追加合計8100）、反… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L456)
- 初期/中間/高レアLv50/進化Lv70編成、種族補正ありなし、操作モデル差で各イベント境界を比較。通常45→46の難度逆転は記録し既存通常・降臨数値は変更せず後続総合調整へ。イベント上位は通常より戦略性を持たせるが絶級相当を全イベントに要求しない… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L457)

## TASK-056 — 降臨12ボス・72難度への試験拡充

- 指示時点の状態　試験実装完了・専用原画承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L551)、[`6f3ce2a`](https://github.com/AGgameboy/astral-code/commit/6f3ce2a)、[`26b9459`](https://github.com/AGgameboy/astral-code/commit/26b9459)、[`eb4e9ea`](https://github.com/AGgameboy/astral-code/commit/eb4e9ea)、[`820f999`](https://github.com/AGgameboy/astral-code/commit/820f999)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 着手時は共有ブランチにTASK-056の実装・報告がなく、0.1.44-testから開始。3ボス18難度（eb4e9ea）→7ボス42難度（26b9459）→12ボス72難度（0.1.47-test）。各段階でヴァルガスの6難度の全戦データが変更前… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L553)
- 追加11ボスは属性アイコンと仮表示で試験実装。ボス3形態と前衛4体の専用原画候補は計77枚。制作草案、種族、弱点、覚醒、対処法、専用前衛、反復報酬と残響核案を記録。新規生成0回。既存の進化素材経路・レシピを維持し、正式素材・報酬と新規制作は承認待ち… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L554)
- 自動戦闘は固定5シードで各ボス初級・絶級の計1,800試行、特定ID入れ替えを4難度で80試行。中間・低レア最大を含む5編成、種族補正の有無、最大4／7配置で勝率・残HP・ターンを比較。ソマ絶級は高レアLv50が4/5、進化Lv70が5/5（種族補… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L555)
- Chromiumの320／390pxで全72難度の勝利処理を直接呼び、旧6難度と追加66難度の解放・初回台帳・反復・途中戦での無付与、連戦HPとリキャスト、仮表示・覚醒障壁、敗北・途中離脱・再読込・保存失敗・二重通知・別タブを確認。通常150／イベ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L556)
- 並行負荷で採取・強化を各幅12回。再読込後は全24回で両タブとも1480G・炎鉱10・星塵5。直後の残高も24回一致したが、320pxの8回目だけ採取受領IDが両タブで異なった（先頭481816490と2462067862）。直後の2タブ比較は23… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L557)

指示の要求

- 0.1.44-testとQUEST_EXPANSION.mdを基準に既存ヴァルガス6難度・専用敵・3形態・報酬・進化素材経路を維持。追加11ボスを3/7/12ボス（18/42/72難度）の段階に分ける。6属性各2ボスを設計候補とし、固有名・種族・外… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L462)
- 各ボス初級〜絶級、戦数2/3/3/4/5/5を基準に固有ギミックと上位形態を設計。既存の属性障壁・予告・封印・形態変化を活用し、回避・対処可能な新規行動を限定的に試験。5秒操作と既存UIを維持し、不可避即死・特定1体必須・無限回復を避ける。最高難度… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L463)
- 新規66難度の初回星石150（合計9900）を試験し、反復G・強化素材・希少進化素材の候補を比較。既存報酬削減禁止。非人型5体の素材経路と保証を維持し、追加ボス固有素材は設計候補のみ、既存進化レシピを無断変更しない。報酬・保証・初回台帳を保存排他で… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L464)
- 320/390pxで全72難度の定義・解放・画像参照・受領、連戦HP/リキャスト、形態・ギミック、通常150/イベント60/採取18/進化/旧セーブ/召喚/配置40/40拒否50/50/キャッシュを回帰。直接勝利処理と実戦を区別。TASK-054の… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L465)

## TASK-056A — 保存競合の原因特定・修正と降臨原画先行制作予約

- 指示時点の状態　保存修正・先行原画2枚試験完了。原画正式採用と追加制作はAG承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L559)、[`fb98a6d`](https://github.com/AGgameboy/astral-code/commit/fb98a6d)、[`35ee87d`](https://github.com/AGgameboy/astral-code/commit/35ee87d)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- TASK-056の320px不一致は、残高1480G・炎鉱10・星塵5が同じで、再読込前だけ受領IDが異なった。TASK-054の390pxは当時の残高ログなし。0.1.47-testに対して、後発タブで旧スナップショットを読む条件を注入して両幅で… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L561)
- 保存修正を別コミット（35ee87d）に分離。旧localStorageを読めるようにし、保存先はスロット別IndexedDB。リビジョン比較と全セーブの書込みを単一readwriteトランザクションで実行し、完了後にメモリ状態を更新する。旧loc… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L562)
- Chromium 320px・390pxで各32回、計64回の競合。各幅に旧リビジョンの強制操作8回と異種操作16回を含む。召喚・採取・強化・進化・通常・イベント・降臨・交換で、取得・解放、メモリ、受領ID、storage通知、書込み結果を時系列で… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L563)
- 承認済みの深鐘鯨オルバ・裂帆の山猫ゼフィラの通常形態を各1回、計2回生成。既存自作ヴァルガスの画像を各1枚の画風参照として入力。原本2枚は1536×1024、JPEGは長辺1024・各500KB未満。通常形態のみを「先行試作」と表示し、覚醒後と他の… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L564)
- 採取18選択と上限・報酬・保存中断を両幅で再確認。旧版用の障害注入（localStorageだけを失敗させる試験）は、互換コピーが失敗しても新版の保存が完了するため、旧期待値のままでは失敗した。IndexedDBの書込み中断に変更した再試験は両幅合… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L565)

指示の要求

- 0.1.47-testでTASK-056の320px並行負荷8回目の受領ID不一致（481816490/2462067862）とTASK-054の390px残高失敗を調査。実際の永続保存・各タブのメモリ状態・受領ID生成・ロック取得/解放・stor… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L470)
- RAID_TRIAL_DESIGN.mdの77枚（ボス33・前衛44）は全体候補。先行オルバ/ゼフィラの通常形態各1枚、計2枚の生成をAGが2026-11-30に承認。制作実行可。各1回、既存自作ヴァルガス等の画風参照、固有シルエット・深海/昼の谷… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L471)
- 通常150/イベント60/降臨72/採取18/進化/55体/固定率/100回天井/配置40/40拒否50/50/キャッシュを回帰。WORK_REPORT.mdに実行結果・未解決・未検証を記録し共有push/remote照合。正式公開・mainゲーム… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L472)

## TASK-056B — 降臨先行原画の表示修正・保存移行検証・追加制作予約

- 指示時点の状態　試験実装・保存移行検証・追加12枚制作完了。追加12枚はAG正式採用済み（2026-11-30）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L567)、[`01a87a2`](https://github.com/AGgameboy/astral-code/commit/01a87a2)、[`39eff6e`](https://github.com/AGgameboy/astral-code/commit/39eff6e)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.49-test。承認済みのオルバ・ゼフィラ通常原画を維持し、先行試作ラベルを解除。オルバ通常は戦闘の既存領域内で余白付きの全体表示に変更し、320pxの吻の見切れを解消。全体表示と引き換えに横方向の余白が増える。ゼフィラとヴァルガスのフィッ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L569)
- 追加生成はオルバ・ゼフィラそれぞれ覚醒と最終、専用前衛4体を各1回、計12回。再生成0回。各ボスの承認済み通常原画を直接1枚参照した。12枚とも1536×1024の原本で、確認用JPEGは長辺1024・各500KB未満。共通の舞台と形を維持した一方… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L570)
- Chromium 320/390pxでオルバ・ゼフィラの全12難度の前衛、通常・覚醒・最終の画像読込、パネルサイズ、ヴァルガス既存画像、キャッシュ14点を確認。72難度の戦闘データ、追加66難度の報酬、固定召喚率を前版と静的に照合した。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L571)
- 移行はIndexedDB導入前の0.1.47-test実コードと旧形式の試験セーブで両幅合格。所持・Lv・編成・星石・G・天井・未開封・素材・受領台帳を比較。旧版をキャッシュからオフラインで起動した後、オンライン更新し、初回2タブで1回だけ永続化。… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L572)
- 保存競合は各幅32回、計64回を再試験し、全件で永続リビジョン1増。通常150・イベント60・降臨72・採取18・進化・召喚55体・固定率・100回天井、配置両幅40/40・拒否50/50を回帰。素材組み込み前の進化キャッシュ試験は事前配信待ちでタ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L573)

指示の要求

- 0.1.48-testを基準。オルバ320pxの吻上端切れを画像の再生成なしで修正。敵画像の表示領域・object-fit/位置を調整し、320/390pxで顔・核・主要輪郭を確認。ゼフィラと既存ヴァルガスの表示・パネル領域を維持。比較JPEGを保… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L477)
- IndexedDB移行を旧公開版相当のセーブから検証。所持・Lv・編成・星石・G・天井・未開封・素材・受領台帳を比較し、初回移行の2タブ競合、DB失敗/容量不足、旧localStorageコピー失敗、再起動、旧キャッシュ混在を試験。旧版同時実行/ダ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L478)
- 2026-11-30にAGが先行2枚の正式採用と追加12枚を承認済み。オルバ/ゼフィラ各覚醒・最終2枚と専用前衛4枚、計12枚を各1回生成。承認済み通常原画を実画像参照し同一個体の顔・核・体格を維持、色替えだけでなく輪郭・姿勢・覚醒差を明確にする。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L479)
- WORK_REPORT.mdに実行結果・未検証を記録し共有push/remote照合。正式公開・mainゲーム反映禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L480)

## TASK-056C — 降臨表示改善と第2バッチ原画制作予約

- 指示時点の状態　表示改善・第2バッチ28枚試験実装完了。AG正式採用済み（2026-11-30）
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L575)、[`144dc30`](https://github.com/AGgameboy/astral-code/commit/144dc30)、[`b82f329`](https://github.com/AGgameboy/astral-code/commit/b82f329)、[`d2265bf`](https://github.com/AGgameboy/astral-code/commit/d2265bf)、[`a600652`](https://github.com/AGgameboy/astral-code/commit/a600652)、[`7735584`](https://github.com/AGgameboy/astral-code/commit/7735584)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.50-test。オルバの通常原画は変更せず、右寄せ・縦14%を焦点とする拡大表示に変更。既存の全体表示、中央拡大、焦点指定を、同じ初級・第2戦・通常形態・手札で比較。320pxの表示枠は292×106.7pxで、画像実寸は約142×94.7… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L577)
- カグロ（7735584）、ネーヴァ（d2265bf）、エルディア（b82f329）、モルヴァ（a600652）の各7枚をボス別コミットで追加。通常・覚醒・最終12枚と専用前衛16枚、全28枚を各1回生成。通常は既存の自作ヴァルガスを画風参照とし、覚… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L578)
- 目視では、カグロは覚醒の爪が開く一方、通常と最終の構図が近い。ネーヴァは氷杭で差が出るが、一部前衛が氷竜に寄りワカサギの輪郭が弱い。エルディアの最終は片脚を上げて角が広がる一方、塩湖カモは鳥として読み取りにくい。モルヴァは最終の斜め飛翔と幼虫・機械… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L579)
- Chromium 320／390pxで新規4ボスの各6難度と全前衛・形態切替、最終版の専用画像42点のキャッシュ、パネル寸法を確認。72難度の戦闘数値と追加66難度の報酬、固定率を前版と静的照合。通常150・イベント60・降臨72・採取18・進化・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L580)

指示の要求

- 0.1.49-test基準。TASK-056Bの比較JPEGで320pxオルバ全体表示が小さすぎる。原画を変えず、既存戦闘領域内で最大限の表示面積を確保する案を比較（焦点指定トリミング、背景余白利用等）。顔・吻・核を維持し、パネル・HP・5秒操作を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L485)
- 2026-11-30にAGが第2バッチ28枚の制作を承認済み。RAID_TRIAL_DESIGN.mdのID3〜6（炉脈蟹カグロ、氷杭蛇ネーヴァ、鏡冠鹿エルディア、蝕蔵蛾モルヴァ）の各通常・覚醒・最終3枚＋専用前衛4枚、計28枚を制作。各1回、4ボ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L486)
- 既存原画・敵数値・報酬・固定排出率・天井・所持データを維持。通常150/イベント60/降臨72/採取18/進化/召喚55体/保存移行・競合/配置40/40拒否50/50/キャッシュを回帰。WebKitと実機の未検証を維持し、WORK_REPORT.… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L487)

## TASK-056D — 降臨第3バッチ35枚制作予約・視認性監査

- 指示時点の状態　35枚制作・視認性監査・2D試作完了。第3バッチ正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L582)、[`d7fd79a`](https://github.com/AGgameboy/astral-code/commit/d7fd79a)、[`2616e00`](https://github.com/AGgameboy/astral-code/commit/2616e00)、[`4ac11a4`](https://github.com/AGgameboy/astral-code/commit/4ac11a4)、[`658bb8a`](https://github.com/AGgameboy/astral-code/commit/658bb8a)、[`a5a9a7e`](https://github.com/AGgameboy/astral-code/commit/a5a9a7e)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.51-test。前回作業で既存42枚を320px／390px、同じ絶級・表示条件で再確認。カグロの通常・最終の構図類似、ネーヴァ前衛の氷竜に寄った輪郭、エルディアの塩湖カモの鳥形不足、モルヴァの飛行前衛の類似、灯貝と泡帆エイの類似を確認。オ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L584)
- アルクス、ルゥナ、ルシオン、ネブラ、ソマの各7枚、計35枚を各1回生成し、ボス別5コミットに保存。通常は自作ヴァルガス、覚醒・最終と前衛は対応する通常原画を実画像入力。原本・長辺1024px／500KB以下の確認JPEG・実プロンプト・実参照・両幅… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L585)
- 両幅でヴァルガスを含む全72難度、前衛、通常・覚醒・最終の表示を検証。専用素材の割り当てと読込を確認し、試験仮表示の残存なし。専用画像77点は20,245,614バイト（約20.25MB、ヴァルガス既存素材とゲーム共通分は別）。既存戦闘数値・報酬・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L586)
- 今回の再開で、保存済みの試作結果とログを確認し、比較画像と作業報告を追記。オルバ・ゼフィラの5連戦で背景付き原画と独立レイヤーの仮マスクを比較。既存の戦闘入力、HP・パネル寸法、5.00秒表示、低モーションを両幅で確認。短い連続フレーム間隔は16.… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L587)
- 共有ブランチのみ。mainへの反映・正式公開なし。 [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L588)

指示の要求

- 0.1.50-test基準。既存42枚の320/390px表示を同条件で監査。カグロ通常/最終の類似、ネーヴァ前衛の氷竜化、エルディア塩湖カモの鳥形不足、モルヴァ飛行前衛の類似を記録。オルバの焦点指定を維持。無断再生成禁止。必要なら修正候補を別途提… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L492)
- 2026-11-30にAGが第3バッチ35枚の制作を承認済み。RAID_TRIAL_DESIGN.mdのID7〜11（零軸巨機アルクス、風環クラゲルゥナ、暁籠の獅子ルシオン、影綴の多腕獣ネブラ、無響の回廊龍ソマ）各3形態＋専用前衛4体、計35枚を各… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L493)
- 全72難度の画像参照・前衛・形態切替・仮表示残存・キャッシュ77点と配信容量を確認。既存戦闘数値・報酬・固定率・100回天井・所持データを維持。通常150/イベント60/採取18/進化/召喚55体/保存移行・競合/配置40/40拒否50/50を両幅… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L494)

## TASK-056E — 正面視点2D戦闘フィールドの素材分離・実装準備

- 指示時点の状態　試作・配信比較完了。正式素材制作はAG承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L590)、[`4ea6f0b`](https://github.com/AGgameboy/astral-code/commit/4ea6f0b)、[`86e32fb`](https://github.com/AGgameboy/astral-code/commit/86e32fb)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.51-testを基準に、オルバ・ゼフィラの各5戦で既存合成原画と独立レイヤーの仮マスクを比較。独立案は床・壁・遠景、浮遊／接地影、薄い霧をCSSで分離し、既存戦間操作で230msの到着演出。マスク内には原画背景が残るため、完成素材としては扱… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L592)
- Chromium 320／390pxでパネル寸法・HP表示・連戦HPとリキャスト・5.00秒表示と開始・タッチ配置・低モーション・既存表示への切替・離脱時のレイヤー／CSSアニメーション消去に合格。両幅・両ボスの5戦をGIFに保存。短い描画サンプル… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L593)
- 現行一括取得は専用77点20,245,614バイト。試験用サービスワーカーのボス単位取得は初回専用0点、オルバ選択後7点1,757,606バイト。オフラインは一括で取得済みの両ボス、遅延案では取得済みオルバのみ表示。未取得分は失敗時表示。1枚を強制… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L594)
- 共用背景＋段階差分と各戦専用背景の容量・制作工数を実ファイル単位で比較。先行承認案はオルバ通常の透過前景1枚＋深鐘の聖域の背景1枚、配信目安計560 KiB・5〜9時間。第3バッチの正式採用と原画差し替えは保留。ルシオン・ネブラ・アルクス前衛の造形… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L595)
- 通常150・イベント60・降臨72・採取18・進化・召喚55体、固定率と100回天井、旧保存移行と競合64回、タッチ配置各幅40/40・拒否50/50、77点キャッシュを回帰。実機・WebKitは未検証（WebKit実行ファイルなし）。正式公開・m… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L596)

指示の要求

- 0.1.51-testとTASK-056Dのfield試作・設計を確認。オルバ・ゼフィラの各5連戦を対象に、独立した敵前景・背景・接地/浮遊影・UIの構成を設計。既存原画は保全。仮マスクに背景が残る問題を明示し、正式透過素材と背景補完の必要枚数・容… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L515)
- 既存素材・CSS/Canvasのみで検証用の独立レイヤー表示、正面視点、床壁遠景、自然な影、入口から最深部への短い前進遷移を改善。仮素材は明示し正式完成と扱わない。過剰粒子・3D・探索操作を追加しない。320/390pxで同条件比較JPEGと短い動… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L516)
- 新規77枚約20.25MBの配信とキャッシュを監査し、初回全素材取得とボス単位遅延取得を比較。オフライン挙動と読込失敗時の表示を明示。既存画像の無断変更禁止。第3バッチの正式採用はAG確認待ち。ルシオン・ネブラ・アルクス前衛の造形差を修正候補として… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L517)
- 固定召喚率★6 0.1%/★5 12%/★4 35%/★3 52.9%、100回天井、報酬、敵数値、既存所持維持。通常150/イベント60/降臨72/採取18/進化/召喚55/保存移行・競合64/配置各幅40/40拒否50/50/キャッシュ回帰。W… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L518)

## TASK-056F — オルバ独立戦闘素材の先行制作予約

- 指示時点の状態　先行2枚制作・試験実装完了。正式採用・全体展開はAG承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L598)、[`8861bd3`](https://github.com/AGgameboy/astral-code/commit/8861bd3)、[`4ce2156`](https://github.com/AGgameboy/astral-code/commit/4ce2156)、[`3fcb8f3`](https://github.com/AGgameboy/astral-code/commit/3fcb8f3)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.52-test。AG承認済みのオルバ通常前景と深鐘の聖域の背景のみ、既存自作原画を実画像入力として各1回の生成編集。既存原画・専用77枚を保全し、再生成なし。前景は吻・目・胸の鐘・尾と鰭を保持し、細部に生成編集による差がある。灰色の下地で海… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L600)
- URLの `?orbaField=1` で通常形態のオルバだけ試験描画。両層が読み込めない間は従来原画を表示。前景は約152×101px／340×227px。320pxでは従来の寄り画面より顔・鐘が小さくなるが、浮遊影と前景全体・床の遠近が確認でき… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L601)
- 両幅でHP、前戦のリキャスト、パネル寸法・位置、5.00秒の表示と開始、タッチ、低モーション、前景・背景それぞれの強制失敗、覚醒後の既存表示、オフライン時の2点を確認。初回の計時コマンドは外部 time がなく起動できなかったため、シェルの tim… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L602)
- 配信方式は従来の一括取得を維持し、先行2枚を同じキャッシュへ追加。キャッシュ更新と既存セーブ移行を両幅で回帰。希望者の全取得とボス単位の遅延取得は設計候補。通常150・イベント60・降臨72・採取18・進化・召喚55体、固定率、100回天井、競合6… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L603)

指示の要求

- TASK-056EのPLAN.mdに従い、オルバ通常形態の透過前景1枚と深鐘の聖域の独立背景1枚のみを先行候補とする。承認後に実行。元原画を上書きせず吻・目・胸の鐘・鰭を維持。半透明端と背景残留を検査し、敵で隠れていた背景を補完。配信用合計560K… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L523)
- 承認後、320/390pxの実ゲーム試験で独立表示と既存表示を比較。敵の大きさ・輪郭・自然な浮遊影・背景遠近・5秒操作・HP・パネル寸法・連戦リキャスト・低モーション・読込失敗フォールバックを検証。原画と比較JPEG、短いGIF、容量、制作時間、未… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L524)
- ボス単位遅延取得の導入設計と更新時キャッシュ互換性を検証可。既存オフライン機能を無断で削らず、任意の全素材取得案も比較。ゲーム配信方式の変更は別承認。固定率・100回天井・報酬・敵数値・所持維持。通常150/イベント60/降臨72/採取18/進化/… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L525)
- AG承認記録（2026-11-30）：オルバの透過画像1枚と専用背景1枚の制作、および新素材を使用した戦闘画面の試験実装を許可。上記承認条件はこの2枚と試験実装に限り充足。追加素材・他ボス展開・既存原画上書き・配信方式変更・正式公開は承認対象外。第… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L527)

## TASK-056G — 独立戦闘画面の敵サイズ・空間演出調整

- 指示時点の状態　サイズ調整・動作試験完了。全5戦展開はAG承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L605)、[`0a23533`](https://github.com/AGgameboy/astral-code/commit/0a23533)、[`9a1dbea`](https://github.com/AGgameboy/astral-code/commit/9a1dbea)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.53-test。承認済み2素材を維持し、`?orbaField=1` の初級第2戦・通常形態で比較。320pxの敵領域は292×106.7px。全体表示151.5×101.1pxに対し70%は204.4×136.3px（下端29.6px）、… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L607)
- 前景だけに浮遊（4秒周期・最大2px）、前進（210ms）、被弾（180ms）。浮遊影と背景は固定し、試験素材の準備後は親領域の従来の拡大動作を停止する。前景・背景の片方が失敗したときは既存画像と従来動作を維持。低モーションとゲーム内の演出軽減で前… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L608)
- 両幅で5.00秒とパネル操作、HP・前戦リキャスト、パネル位置と寸法、素材個別失敗、低モーション、離脱後の前景アニメーション消去、覚醒後の既存表示、オフラインを確認。通常150／イベント60／降臨72／採取18／進化／召喚55体、固定率・100回天… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L609)
- オルバ5戦の追加前景6点＋背景4点を計画。共用・差分案は追加2,140 KiB・15〜30時間、専用背景案は2,880 KiB・24〜44時間。いずれも試算・別承認待ち。画像生成0回、原画加工なし。現行配信と既存素材を維持、第3バッチ正式採用は保留… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L610)

指示の要求

- 0.1.52-testのorbaField=1を基準。comparison.jpgの320pxで敵が小さく顔と鐘の視認性が低下、390pxでは全体と空間が良好。320pxは現行152×101pxを基準に横幅70/80/90%程度の焦点指定拡大を比較… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L532)
- 既存2素材とCSS/Canvasのみで浮遊の微動、影、攻撃時の短い前進・被弾反応を試験。背景固定、過剰発光なし、既存戦闘演出との二重化なし、低モーション対応、入力や5秒計時を阻害しない。静止比較と短いGIF、描画サンプル条件・フレーム間隔を記録。実… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L533)
- オルバ全5戦展開の追加素材候補（前景6枚、背景差分4枚を暫定候補）と各戦専用背景案を比較し、最深部背景から入口への連続性、必要枚数・容量・工数を提示。制作は別承認まで禁止。既存77枚・第3バッチ保留・配信方式維持。固定召喚率★6 0.1%/★5 1… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L534)
- 320/390pxで5秒、HP、リキャスト、パネル配置各40/40拒否50/50、画像失敗時旧表示、低モーション、離脱後処理、通常150/イベント60/降臨72/採取18/進化/召喚55/保存競合64/キャッシュを回帰。WORK_REPORT.md… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L535)

## TASK-056H — オルバ全5戦の独立戦闘画面展開予約

- 指示時点の状態　追加10素材・全6難度試験実装完了。正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L612)、[`195a95b`](https://github.com/AGgameboy/astral-code/commit/195a95b)、[`a29b6bd`](https://github.com/AGgameboy/astral-code/commit/a29b6bd)、[`4cab0a4`](https://github.com/AGgameboy/astral-code/commit/4cab0a4)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.54-test。承認枠の透過前景6点と、共用背景に重ねる透明差分4点を各1回生成（計10回）。既存のオルバ原画と聖域背景原本を対応する生成に直接入力。新規原本、長辺1024px以下の確認JPEG、実プロンプト全文、参照ファイル名、アルファ・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L614)
- `?orbaField=1` でオルバ全6難度に限定し、難度順に2／3／3／4／5／5戦、前衛と通常・覚醒・最終を表示。前衛戦で進行に応じた背景差分を重ね、ボス戦では共用の聖域背景を使用する。第2戦以降の最初の描画で230msの前進演出を適用し、形… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L615)
- 追加配信用WebPは1,737,884バイト（約1,697 KiB、目安2,140 KiB）。前景は1024×683、背景差分は768×512。既存77点と試験用2点を維持し、現行の一括キャッシュに追加。生成の最初と最後の結果受領間は約358秒、配… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L616)
- 同じ編成・手札で従来画像とレイヤー表示を比較し、絶級5戦のJPEG・GIF、覚醒・最終の画面、前景動作GIFを両幅で保存。320pxでは前景と背景の間に空間が出て輪郭を拾いやすい。前景4の透過端には淡い霞が残る。覚醒・最終は攻撃姿勢が変わるものの輪… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L617)
- Chromiumの320px・390pxで両幅とも合格。全6難度の戦数・前衛・各形態、HP・リキャスト・5.00秒操作・パネル、前進・浮遊・攻撃・被弾・離脱・低モーション、前景／共用背景／差分それぞれの失敗時の復帰、12点のキャッシュとオフライン表… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L618)

指示の要求

- 0.1.53-testとart-direction/reviews/task-056g/PLAN.mdを基準。承認後のみ既存原画を実参照し、潮孔魚・深泥アンコウ・灯貝・泡帆エイ・オルバ覚醒・最終の透過前景6点、海底遺跡入口・水没回廊・深海神殿・最深… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L540)
- 承認後、オルバ全6難度の実際の戦闘順に対応し、2/3/3/4/5/5連戦と形態切替を試験設定内で実装。各個体のサイズ・焦点・接地/浮遊影を調整し、320pxは80%案を基準に顔・核優先、390pxは全体表示を基準とする。230ms前進、待機・攻撃・… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L541)
- 今回の承認範囲内で制作・試験実装を実行可。固定召喚率★6 0.1%/★5 12%/★4 35%/★3 52.9%、100回天井、報酬、敵数値、所持、既存77枚、配信方式を維持。通常150/イベント60/降臨72/採取18/進化/召喚55/保存競合6… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L542)
- AG承認記録（2026-11-30）：敵透過画像6枚、背景共用＋差分方式の背景素材4枚、オルバ全6難度への独立戦闘画面の試験実装を許可。上記の承認条件はこの範囲に限り充足。追加10点を超える制作、他ボス展開、原画上書き、配信方式変更、正式公開、第3… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L544)

## TASK-056I — 背景差別化・配信最適化の検証と展開設計

- 指示時点の状態　背景改善・隔離配信検証完了。正式導入はAG承認待ち
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L620)、[`e7f18af`](https://github.com/AGgameboy/astral-code/commit/e7f18af)、[`37f2eff`](https://github.com/AGgameboy/astral-code/commit/37f2eff)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.55-test。オルバの試験表示で、390pxの差分を `cover` から枠に合わせた表示へ変更。以前は左右が各約73px切れ、中心の透過領域から共用背景が強く見えていた。描画順と差分の不透明度は維持し、場面ごとに共用背景の焦点・明るさを… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L622)
- 320px第2戦は幅80%→65%と上方向の焦点調整で、敵本体の下端を枠内に収めた。第1戦の下側の霞はCSSマスクで弱めたが、胴付近の半透明部分は残る。両幅とも同じ絶級の5戦＋覚醒・最終の前後比較JPEG/GIFを保存。画像生成0回、原画・既存77… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L623)
- 隔離したChromium試験の初回キャッシュ本文量は一括36,959,100バイト、遅延13,296,774バイト。遅延側の初戦で4件・703,986バイトを取得、残るオルバ画像は15件・3,215,182バイト。両方式とも再訪の画像通信0件。Se… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L624)
- 隔離試験で未取得ボスのオフライン不可、任意全取得後の全12ボス画像のオフライン取得、404の再試行、書込容量エラー注入時のオンライン応答継続、2タブでの同一画像の重複通信抑制を確認。更新失敗時は旧キャッシュを利用でき、正常更新時は旧キャッシュから新… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L625)
- 実定義から独立前景83点、背景本体12点、段階差分48点を算出。オルバ既存12点を除く追加131点、共用背景案で約28.0 MiB。次の候補はゼフィラで、制作・実装は別承認。[必要数と段階導入案](art-direction/reviews/tas… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L626)
- Chromium 320／390pxで全6難度・形態切替・低モーション・230ms前進・5秒操作・HP・リキャスト・パネル・素材失敗時復帰・オフラインを確認。通常150／イベント60／降臨72／採取18／進化／召喚55／固定率・100回天井／保存移… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L627)

指示の要求

- 0.1.54-testを基準。five-waves-320/390.jpgの目視で390pxの5背景がほぼ同じに見え、320px第2戦の敵下部が大きく見切れ、第1戦に霞が残る。既存12素材とCSSのみで入口・回廊・神殿・門・聖域の遠近、画角、明暗、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L549)
- 現行一括キャッシュとボス単位遅延取得＋任意全取得を隔離試験で比較。初回通信量、初戦待ち時間、再訪、オフライン、更新中断、旧キャッシュ移行、404、容量不足、複数タブを検証。実ゲームの配信方式は変更せず、試験用のみ。12ボス展開時の前景・背景必要数を… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L550)
- 5秒操作、HP、リキャスト、パネル、低モーション、素材失敗時復帰、前進演出を維持。固定率★6 0.1%/★5 12%/★4 35%/★3 52.9%、100回天井、報酬、敵数値、所持を変更禁止。通常150/イベント60/降臨72/採取18/進化/召… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L551)

## TASK-056J — ゼフィラ展開・配信方式試験導入の予約

- 指示時点の状態　ゼフィラ12素材・全6難度・新配信方式試験完了。正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L629)、[`02004ee`](https://github.com/AGgameboy/astral-code/commit/02004ee)、[`2c7808b`](https://github.com/AGgameboy/astral-code/commit/2c7808b)、[`5256b96`](https://github.com/AGgameboy/astral-code/commit/5256b96)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.56-test。既存のゼフィラ自作原画を実画像入力として透過前景7点、峡谷共用背景1点、段階差分4点を各1回、計12回生成。既存原画、オルバ12点、降臨77点のファイルは保全。生成処理の結果通知が中断した7点は、保存済みPNGを絵柄と制作順… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L631)
- 新規配信用WebPは合計2,414,894バイト（約2,358 KiB）。生成結果PNGの最初と最後の作成時刻の差は約485秒、配信用変換・検査は9.57秒。生成開始前の待ち時間を含む全体時間は未計測。差分4点の中心アルファは0。通常と最終は同じ山… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L632)
- `?zephyraField=1` でゼフィラ全6難度を試験表示。峡谷入口、狭間、懸橋基部、門、風の聖域を切り替える。従来合成画像を背面に用意し、必要な透過前景と背景が読み込めた時点で表示。必要なレイヤーが失敗した場合は従来画像を維持。通常・覚醒・… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L633)
- `?raidDelivery=lazy` は別の試験設定。現在の波を優先して読み、次戦またはボス形態の画像を先読みする。SHA-256付きの107点マニフェストで一致する旧画像を再利用し、全取得を任意で開始できる。失敗分は再試行可能。旧版キャッシュ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L634)
- Chromiumの320px・390pxで、ゼフィラ全6難度の2／3／3／4／5／5戦、全形態、5.00秒、HP・リキャスト持ち越し、パネル寸法、230ms前進、低モーション、背景・差分・前景それぞれの失敗時復帰、離脱後処理を確認。比較では切り立つ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L635)
- 通常150・イベント60・降臨72・採取18・進化・召喚55体・固定率・100回天井・旧保存移行・競合64回・配置各幅40/40と拒否50/50・既存77点キャッシュを回帰。報酬、戦闘数値、召喚率、所持のゲームロジックは維持。WebKitは実行ファ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L636)
- 45msの応答遅延と32KiBごと18msの待機を降臨画像の各HTTP応答に追加し、一括と遅延を各3回測定。降臨画像の初回通信量は一括26,077,220バイト／遅延0バイト。制御開始までの中央値は7,156ms／705ms、制御後の初戦レイヤー表… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L637)
- 次戦のキャッシュ保存、404再試行、Chromiumの実クォータ制限下の配信と保存失敗、2タブからの同時要求が1通信になること、107点全取得後のオフライン戦闘、一括取得への復帰を検証。旧版からの切替をスクリプト404で失敗させた際は旧キャッシュ、… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L638)

指示の要求

- 0.1.55-testとtask-056i/PLAN.mdを基準。承認後、ゼフィラの既存原画を実参照し透過前景7点、峡谷共用背景1点、段階差分4点の計12点のみ制作し全6難度へ試験組込。入口から最深部の形状差を優先し、共用方式で不足なら追加生成せず… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L556)
- 配信方式の試験導入は独立承認後のみ。初戦優先・次戦先読み・任意全取得、バージョン付きマニフェストと同一画像の検証再利用、更新失敗時旧版維持、容量不足・404・複数タブ・オフライン・旧保存保全。隔離試験で通信制限下の複数回測定を先行可。実ゲーム試験は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L557)
- 320/390px全6難度・各形態・比較JPEG/GIF・容量・制作時間・5秒操作・HP・リキャスト・パネル・低モーション・素材失敗復帰を検証。通常150/イベント60/降臨72/採取18/進化/召喚55/保存競合64/配置各40/40拒否50/5… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L558)
- AG承認記録（2026-11-30）：ゼフィラの敵透過画像7枚、共用背景1枚と差分4枚、全6難度への独立戦闘画面の試験実装、ボス単位の遅延取得と任意全素材取得機能の試験導入を許可。上記承認条件はこの範囲に限り充足。旧キャッシュ保全・復帰手段・既存保… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L560)

## TASK-056K — 独立戦闘画面の第1展開バッチ予約

- 指示時点の状態　3ボス35素材・全18難度試験組込・遅延取得対応完了。正式採用保留
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L640)、[`c9c3f5f`](https://github.com/AGgameboy/astral-code/commit/c9c3f5f)、[`7d82d06`](https://github.com/AGgameboy/astral-code/commit/7d82d06)、[`66da759`](https://github.com/AGgameboy/astral-code/commit/66da759)、[`95004de`](https://github.com/AGgameboy/astral-code/commit/95004de)、[`b353756`](https://github.com/AGgameboy/astral-code/commit/b353756)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.57-test。ヴァルガス11点、カグロ12点、ネーヴァ12点を既存の自作画像を直接入力し、各1回、計35回生成。前景20・共用背景3・差分12。再生成0回。ヴァルガス3形態は既存配信用のWebPを直接入力し、前衛とカグロ・ネーヴァは保管済… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L642)
- 新規配信用WebP計6,173,342バイト。内訳はヴァルガス1,683,068、カグロ2,023,686、ネーヴァ2,466,588バイト。変換とアルファ検査の合計23.13秒。生成ジョブ記録作成から最後の結果PNGまで約1,486秒、結果PNG… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L643)
- `?raidFieldBatch=1` で対象3ボス全18難度の独立表示を有効化。ヴァルガスは3種の前衛を既存順で再利用し、背景は敵種と独立に戦闘位置で切替。既存の形態条件・戦闘・報酬・所持を維持する。レイヤーが揃うまで従来表示を残し、現戦のクラシ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L644)
- ヴァルガスは翼・首の向き、カグロは爪の開閉と最終の斜め姿勢で形態を識別できる。ネーヴァは覚醒の氷杭と最終の巻き姿勢に差があるが、覚醒と最終は青い輪郭が近い。霜ワカサギも元の前衛デザインから蛇竜に近い形が残る。火山の祭壇と竜門、炉の圧力設備と隔壁、氷… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L645)
- Chromiumの320px・390pxで3ボス全18難度、2／3／3／4／5／5戦、前衛と各形態、最終形態の難度条件、HP・リキャスト持ち越し、5秒入力、パネル寸法、低モーション、230ms前進、3種類の素材別失敗からの従来表示、画面離脱後処理を… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L646)
- 通常150・イベント60・降臨72・採取18・進化・召喚55体・固定率と100回天井・旧保存移行と競合64回・配置両幅の成功40/40と拒否50/50・既存77点のキャッシュ・オルバとゼフィラの独立表示を回帰。WebKitの実行ファイルは未導入、実… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L647)
- 隔離環境では次戦の先読み、142点の任意全取得とオフライン戦闘、一括取得への復帰、旧画像のSHA-256照合・再利用、破損画像の再取得、更新失敗時の旧キャッシュ・ゲームセーブ保持、404再試行、Chromiumの容量上限、2タブの同時取得を検証した… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L648)
- 同時回帰を外したローカルHTTPの通信制限試験を各方式3回実施。降臨画像への応答遅延45msと32KiBごと18msの待機を加えた。初回の降臨画像通信は一括32,250,562バイト、遅延0バイト。起動からWorker制御までの中央値は一括8,52… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L649)

指示の要求

- 0.1.56-testを基準。次は炎獄竜ヴァルガス、炉脈蟹カグロ、氷杭蛇ネーヴァの3ボス。承認後のみ既存自作原画を実参照し、ヴァルガス前景6点、カグロ・ネーヴァ各7点、各ボス共用背景1点＋差分4点、合計35点（前景20、背景3、差分12）を各1回制… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L565)
- 承認後3ボス全18難度に試験設定内で独立表示を追加。ヴァルガスの前衛再使用と形態条件は実定義を維持。遅延取得マニフェストに追加し、一括取得への復帰・旧キャッシュ再利用・任意全取得・404・容量不足・2タブ・オフライン・更新失敗を回帰。新配信方式の既… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L566)
- 今回の承認範囲内で制作・試験実装を実行可。320/390pxで全18難度、全前衛/形態、比較JPEG/GIF、5秒、HP、リキャスト、パネル、低モーション、230ms前進、読込失敗復帰、離脱後処理を検証。通常150/イベント60/降臨72/採取18… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L567)
- AG承認記録（2026-12-01）：ヴァルガス敵透過6枚＋背景関連5枚、カグロ敵透過7枚＋背景関連5枚、ネーヴァ敵透過7枚＋背景関連5枚、合計35枚の制作、および3ボス全18難度への独立戦闘画面の試験実装と遅延取得対応を許可。上記承認条件はこの範… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L569)

## TASK-056L — 独立戦闘画面の第2展開バッチ予約

- 指示時点の状態　AG指示により延期。追加制作・他ボス組込は禁止
- 実装・制作の根拠　AG指示で延期
- 実機判定　実機合格の独立記録なし

指示の要求

- 0.1.57-test基準。鏡冠鹿エルディア、暁籠の獅子ルシオン、蝕蔵蛾モルヴァ、影綴の多腕獣ネブラの4ボス。承認後のみ既存自作原画を直接参照し各前景7点・共用背景1点・差分4点、計48点（前景28、背景4、差分16）を各1回制作。ボス別コミット。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L574)
- 承認後4ボス全24難度を試験設定内で独立表示、遅延取得マニフェストに追加（190点予定、実定義照合）。既定一括維持、任意全取得・先読み・旧画像再利用・破損・404・容量不足・2タブ・オフライン・更新失敗・復帰を回帰。既存5ボス保全。ネーヴァの背景と… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L575)
- 承認待ち中は画像なしの設計・監査のみ。320/390px全24難度・全前衛/形態・比較JPEG/GIF、5秒、HP、リキャスト、パネル、低モーション、230ms前進、失敗復帰、離脱後処理を検証。通常150/イベント60/降臨72/採取18/進化/召… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L576)

## TASK-057P — テストプレイ優先・初限定★7と2.5D設計

- 指示時点の状態　設計・技術試験・60000戦監査完了。敵追加制作は延期継続。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L651)、[`2faa506`](https://github.com/AGgameboy/astral-code/commit/2faa506)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- 0.1.57-test基準。無属性の人型「零界の創世神アストレイア」（仮）を提案。通常召喚と100回天井から分離した無料クエスト確定受領、性能の比較方針、進化・重複・保存互換を設計した。名称・性別・設定・入手方式は未承認。ゲーム本体、所持・報酬・戦… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L653)
- 進化イグニスの既存1画像で呼吸、簡易閉じ目、髪と衣装、天体環、召喚発光を独立した表示レイヤーとして確認した。320／390／768pxのChromiumで入力継続、低モーション、静止切替、画面外・非表示タブ・取得失敗時の停止を確認。各180フレーム… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L654)
- 通常150／イベント60／降臨72／採取18を、5編成・4条件・固定5／追加5シードで計60,000戦監査。通常の隣接区間に勝数が逆転する候補があり、ヴァルガス以外の絶級11体は高レアLv50と進化Lv70の2編成で少なくとも1勝。ヴァルガス絶級は… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L655)
- 配信用284ファイルをローカルで抽出し、同じChromiumプロファイルの2オリジンでService Workerのスコープ、IndexedDB、ローカルストレージ、Cache Storage、オフライン再読込の分離を確認。初回の分離試験はInde… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L656)

指示の要求

- 0.1.57-test基準。初の限定★7、無属性、人型、圧倒的な美貌と威厳を持つキャラを設計。暫定案は零界の創世神アストレイア、女性型、銀白髪、白銀黒金の神装、天体環。名称・性別・設定は未承認。既存自作画風を維持し、顔・シルエットを優先。既存素材で… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L581)
- ★7は既存通常召喚と100回天井から完全分離。★6 0.1%/★5 12%/★4 35%/★3 52.9%を絶対維持。無料限定入手方式、性能、進化、重複、保存互換を設計し承認まで実装しない。既存55召喚・所持・報酬維持。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L582)
- 並行して総合難易度の監査を開始。通常150、イベント60、降臨72、採取18の難度逆転、初期/中級/高レア/進化/種族/リーダー/操作差を固定種と追加種で比較。素材周回負担、石供給、最高難度の複数編成成立を検証。数値変更は案と根拠を報告後承認。限定… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L583)
- 実機試験用の隔離公開手順を設計。既存公開版とセーブを分離し、試験URL・復帰手順・iPhone/iPad Safari/WebKit確認項目、5秒操作、長押し、保存、召喚、キャッシュ、オフライン、音、2.5D負荷を準備。実機未検証を明記。公開操作は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L584)

## TASK-057Q — 限定★7制作予約・難易度比較・試験公開準備

- 指示時点の状態　最新最優先。数値比較と公開準備は実行可。新規画像制作・入手方式実装・数値採用・外部配備は個別承認待ち。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L658)、[`dd5aa03`](https://github.com/AGgameboy/astral-code/commit/dd5aa03)、[`b166d34`](https://github.com/AGgameboy/astral-code/commit/b166d34)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- アストレイア（仮）の静止原画を承認範囲の1回だけ生成。自作イオネとイグニスを実画像入力に使用した。原本1024×1536、2,356,664バイト。確認JPEG長辺1024px、202,023バイト。銀白髪、白銀・墨黒の礼装、古金の留め具、開いた手… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L660)
- ゲーム内星石を使う限定バナーの2案を比較。天井・期間・復刻引継ぎ・副排出・保存失敗・貸出の方式を設計し、通常召喚55体、★6 0.1%／★5 12%／★4 35%／★3 52.9%、100回天井を維持した。限定側の値、入手方式、開催期間は実装してい… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L661)
- 通常33件・イベント5件の逆転候補を再集計。通常は章またぎ4、同章29。イベントは章またぎ1、同章4。全38件で最終敵の属性が異なる。イベント60面の比較では最初の15面が全案同一だった。Lv25の終盤51〜60面は現行2,000/2,000勝、段… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L662)
- 絶級は各ボス2編成、候補選択36シード、独立評価固定100・追加100シード。HP増加を使わず、通常攻撃、強撃、間隔・周期、予告対処を比較。指定の15〜20%を両編成で満たした最良候補は0/12。ヴァルガスは水耐久の2編成で現行強撃199/200勝… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L663)
- 隔離プレビューは0.1.57-testの配信用284点を基準。GitHub管理権限は確認済みだが既存の本番オリジンは使用せず、Sitesの所有済みプロジェクトとCloudflare用接続情報は見つからなかった。配布可能な外部URLは未確保。Chro… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L664)

指示の要求

- task-057p/DESIGN.md基準。AG承認後のみアストレイア（仮）の静止完成原画1点を先行制作し目視承認を求める。承認後に残り9点（背景、人物本体、前髪、後髪、衣装可動部、両目閉じ差分、天体環前後、召喚演出）を制作する段階案。合計10点、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L589)
- BALANCE.mdの60000戦を基準に通常33・イベント5の逆転候補を章境界と属性差で分類。ヴァルガスは水耐久・防御温存を先に試し、強撃0.90/0.85倍を比較。その他絶級11体は進化Lv70が全10勝なので複数編成で辛勝する候補を比較、HP… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L590)
- テストプレイを制作完了まで待たせない。0.1.57-testの隔離プレビューを先行候補として配布許可リスト、別オリジン、アクセス制限、実際に利用可能なホスト・権限・URL候補・復帰手順を確認。外部配備やアカウント作成は承認まで禁止。WebKit利用… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L591)
- 固定通常率★6 0.1%/★5 12%/★4 35%/★3 52.9%、100回天井、55体、所持、報酬を維持。敵追加制作禁止。WORK_REPORT.mdに比較・未検証・ブロッカーを記録し共有push/remote照合。正式公開・mainゲーム反… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L592)
- ### TASK-057Q 方針更新（AG指定・2026-12-01） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L595)
- 通常召喚とは別に星石消費の限定召喚を設ける方針を採用。無料配布や確定クエストを主入手方式としない。通常率★6 0.1%/★5 12%/★4 35%/★3 52.9%と100回天井を絶対維持。限定★7率・限定天井・副排出枠・開催期間・天井引継ぎは比較… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L596)
- イベント難易度を現行より引き上げる。序盤の入口は維持し、中後半で属性・編成・育成・操作を要求する候補を比較。既存報酬削減禁止。絶級12ボスは最大育成の適正編成・熟練操作相当で勝率15〜20%をAG指定目標とする。各ボス複数の適正編成（★7なし）を使… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L597)
- 先行テスト公開準備を継続し、敵追加制作は延期。限定原画1枚の制作承認は今回の発言から推定しない。既存の画像制作・外部配備の承認条件を維持。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L598)
- ### TASK-057Q AG追加承認・方針（2026-12-01） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L600)
- アストレイア（仮）、限定★7・無属性・人型の完成原画1枚のみ制作を承認。先行制作を実行可。残り9素材は原画確認後の別承認まで禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L601)
- 通常召喚とは別の限定キャラ排出ガチャを設計。ゲーム内星石を使用する通常の別バナー方式を第一候補とし、将来の複数ガチャフェスに対応可能な設計とする。通常排出率と100回天井は固定維持。限定側の率・天井・実装は別承認。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L602)
- イベント難度を引き上げる比較案を優先。絶級は十分に育成した複数の適正編成・熟練操作の自動試験で勝率15〜20%を目標とする（実プレイヤー勝率とは区別）。追加シードで検証し、★7必須・特定1編成必須・単純HP膨張を避ける。数値採用は別承認。その他05… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L603)

## TASK-057R — 先行試遊配備の解決・絶級再調整・限定2.5D予約

- 指示時点の状態　最新最優先。難易度比較・配備準備は実行可。原画採用・残り9素材・限定召喚実装・外部公開は承認待ち。
- 実装・制作の根拠　TASK-057Sを優先。数値比較の正式採用なし
- 実機判定　実機合格の独立記録なし

指示の要求

- 057Qの原画1枚を保全。AGが原画採用と9素材制作を明示承認した場合のみ制作し、人物下地・両目・髪衣装境界・環の前後・静止復帰を検証。無断再生成禁止。限定バナーはB案（★7 0.6%、★6 0.4%、★5 12%、★4 35%、★3 52%、10… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L608)
- 057Qで絶級0/12目標達成。回復量・回復頻度・防御稼働率・被弾・スキル・敵行動の戦闘ログを分析し、過剰な回復ループ等の原因を特定。全体弱体化は避け、ボス固有の予告対処、段階的な回復制約、攻撃周期などを比較。イベント中後半も強化候補を再試験。絶級… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L609)
- 試遊を最優先。別オリジン外部ホストの確保に必要な具体的ユーザー操作と権限を最短手順で提示。Sitesの新規独立サイト可否、独立ホスト代替、同一GitHub Pagesオリジンのサブパスを使わないこと。承認前の外部配備・アカウント作成禁止。現行0.1… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L610)

## TASK-057S — 最優先・残作業枠28%で現状Pushと試遊公開

- 指示時点の状態　AG明示承認済み（2026-12-01）。057Rより優先。新規制作・難易度探索・限定実装を停止し、現状の試遊公開に集中。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L666)、[`a19ae09`](https://github.com/AGgameboy/astral-code/commit/a19ae09)、[`91cf140`](https://github.com/AGgameboy/astral-code/commit/91cf140)
- 実機判定　実機合格の独立記録なし

当時の実施結果

- GitHub Pagesの試遊URLは https://aggameboy.github.io/astral-code/playtest-057s/ 。配信コミット `91cf140a8f0f635cad7a091cbe95e7a5719c5e13… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L668)
- 公開前の本番は0.1.20。復帰基準は `18589bfb588119671e2674d36c47aadeee9b0922`。同コミットのバックアップtarを作成し、SHA-256は `6e8265d835274adb823127191b81c87… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L669)
- 別オリジンを即時確保できる既存配信先を確認できなかったため、Pagesの同一オリジン内で試遊用IndexedDB、localStorage（セーブ・設定）、保存ロック、Cache Storageの名前を分離。Workerのスコープは `/astra… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L670)
- 最小スモークは起動、保存再読込、55召喚と固定率、99からの100回天井、パネル設置と5秒開始、通常／イベント／降臨／採取の入口、進化の消費と成立、5ボス独立表示。試遊の初回はオンラインで開く。復帰は本番URL https://aggameboy.… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L671)
- 試遊フラグは `?orbaField=1&zephyraField=1&raidFieldBatch=1&raidDelivery=lazy`。一括取得へ戻す場合は `?raidDelivery=eager` をオンラインで開く。各降臨の開放はゲー… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L672)
- 次回用として、アストレイアの素体保持、荘厳さと威圧感の強化案を記録。限定★7率0.06〜0.1%と★6 0.4%はAG希望。0.06／0.4／12／35／52.54%は暫定提案、限定天井は未決定。通常固定率・100回天井は維持。絶級15〜20%とイ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L673)
- 公開後の実URLはHTTP 200。試遊の9ファイル（入口、Worker、CSS、保存コード、画像マニフェスト、パネルと降臨画像）をローカルSHA-256と照合し、本番4ファイル（入口、Worker、CSS、音声コード）は復帰基準と一致。クラウドの… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L674)

指示の要求

- 作業ブランチの完成済み成果を確認し、未コミット成果を整理してpush、remote照合。原画・監査・参考資料は配信対象外。0.1.57-testの配信用284点許可リストを基準に実行ファイルと必要素材のみ配備。既存本番のバックアップと復帰コミットを… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L615)
- AGは試遊公開を明示許可。別オリジンが既存権限で直ちに確保できるなら優先。できない場合は既存GitHub Pagesでの試験版公開を検討し、同一オリジンではIndexedDB・localStorage・Cache Storage・Worker更新と… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L616)
- 公開前に起動、保存再読込、通常召喚固定率と天井、パネル5秒、通常戦・イベント・降臨・採取・進化の最低限スモーク試験。公開後実URLのHTTP・配信版・必要素材・起動を確認し、URL、コミット、保存分離方式、復帰手順、未検証事項を報告。5ボス独立表示… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L617)
- 次回用方針: アストレイア素体保全、荘厳さ・威圧感を強化する案を別途提示。限定★7率0.06〜0.1%、★6 0.4%をAG希望として記録。0.06/0.4/12/35/52.54%は暫定提案、限定天井未決定。通常固定率と100回天井は絶対維持。絶… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L618)
- WORK_REPORT.mdに完了/未完了/ブロッカーを記録し、作業枠が尽きる前にpush。試遊確認項目: 起動/読み込み、5秒/ドラッグ/並べ替え/長押し、5人編成/スキル/HP/属性、通常/イベント/降臨/採取、強化/進化/素材、召喚/天井/再… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L619)

## TASK-058 — AG実機試遊フィードバック・アストレイア技能設計

- 指示時点の状態　作業指示登録。057Sの成果を保全し、独立試験版で改善。正式採用・公開上書き禁止。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L676)、[`f0e9cf2`](https://github.com/AGgameboy/astral-code/commit/f0e9cf2)、[`43c4999`](https://github.com/AGgameboy/astral-code/commit/43c4999)、[`96cad62`](https://github.com/AGgameboy/astral-code/commit/96cad62)、[`23f95d5`](https://github.com/AGgameboy/astral-code/commit/23f95d5)、[`f8676aa`](https://github.com/AGgameboy/astral-code/commit/f8676aa)
- 実機判定　AG実機指摘あり。自動試験後もTASK-064で差分修正

当時の実施結果

- P0 `23f95d5`。同一枠のパネル交換ではドラッグ開始時の配列からプレビューと確定を同じ計算で行う。別枠、枠内の空白、キャンセル、時間切れでは確定しない。パネル画像と名称を枠内に収め、通常クエスト名の折り返し、アプリとダイアログのセーフエリア… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L678)
- P1 `96cad62`。敵からのHP損失が0のターンは補充済みの手札を持ち越し、被弾時だけ全再抽選。既存の明示的なパネル変換と新階層の初期手札を維持する。操作中は5秒自動確定、計時前のみ「パス」。階層は680msの前進表示後に自動進行し、低モーシ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L679)
- P2 `43c4999`。図鑑と強化を分離し、図鑑は所持／未所持と属性で絞り込み、図鑑順・レア度・レベルでソート。強化は所持ユニットを対象。ホームの編成キャラはスワイプと前後ボタンで切替。既存のホーム画像に重ねていたぼかしとフェードを外した。既存の… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L680)
- アストレイアの5ターンの抽選効果は、既存パネルを変換せず、新規補充時だけ適用する前提で比較設計。継続、重複、再使用、ターン消費、階層初期手札を整理した。技能拡充、世界観、全キャラクター再監修の順序とA〜D分類を記録。個別採用と効果値、限定召喚の実装… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L681)
- ChromiumとLinux WebKitの320／390／768pxで交換、予告一致、タイマー、開封・保存復帰、自動進行、ホーム、図鑑・強化を確認。Chromiumではタッチ交換の確定とキャンセルも確認。旧監査が手動階層待ち、図鑑からの育成を前提… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L682)
- 0.1.58-testは共有ブランチのローカル試験候補。候補URLは `http://127.0.0.1:8058/`（チェックアウト直下から `python -m http.server 8058 --bind 127.0.0.1` で起動）。外… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L683)
- 既存回帰はChromium 320／390pxで通常150、イベント60、降臨72、採取18、進化、召喚率・天井、保存移行、競合64回、タッチ成功各40/40・拒否各50/50を確認。降臨の遅延／一括、旧画像の再利用、404と容量不足、複数タブ、オ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L684)

指示の要求

- P0: 同一フィールド内ドラッグ交換を修正し、消失・重複・予測不一致を防止。パネル画像の見切れと枠への貼付感を解消し一体描画。ノーマルクエスト文字切れ、全画面のセーフエリア、5人編成を確認。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L624)
- P1: 敵から攻撃を受けないターンは前回のパネル種類を引き継ぎ再抽選しない。無効化・バリア・階層境界の扱いは比較案を報告。確定ボタンの役割を調査し不要なら除去、5秒自動確定維持。敵撃破後は確認なしで次階層へ自動進行し奥へ進む演出を追加。HP・リキャ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L625)
- P1: 召喚カードは1タップで即開封。追加確認と召喚へ戻るボタンを廃止し、演出スキップ・確認完了のみ。NEW、途中復帰、二重消費・付与防止を維持。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L626)
- P2: 図鑑と強化を分離、所持・未所持を明示、ソート・フィルターを追加。ホームは編成中キャラを表示し左右スワイプで切替。画面上部のぼやけと低解像度素材を調査、無断生成・原画変更禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L627)
- アストレイアの技能候補（AG提案）：5ターンの間、無属性パネルが落ちやすくなる。新規生成時のみ適用し既存パネルの強制変換なし。出現率・リキャスト・重複・ターン消費・階層継続は比較設計し、引き継ぎルールとの整合性を検証。50%や10ターン等は未承認、… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L628)
- 未確認の難易度・育成・報酬・演出・長時間負荷・通信復帰は不合格とみなさず追加試験。通常召喚固定率・天井・既存セーブ・報酬を維持。絶級15〜20%目標は維持し、今回のUI修正と数値調整を分離。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L629)
- P0→P1→P2の順にコミット分離。既存合格機能を回帰し、320/390px・iPad相当、可能ならWebKitを検証。実機未検証は明記。WORK_REPORT.mdに結果・未実施・コミット・試験版候補URLを記録し共有push/remote照合。… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L630)
- ### TASK-058 将来のスキル拡張方針 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L633)
- AG希望：今後スキルの種類を増やし、リキャストを個別調整する。今回は方針記録のみ。既存数値・実装を変更しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L634)
- 将来、攻撃・回復・防御・強化・弱体・パネル変換・出現率操作・操作時間延長・行動遅延・リキャスト短縮・解除・復活等を候補として設計する。現行戦闘仕様との適合を確認し、未承認の効果は実装しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L635)
- 効果量、持続、初回発動、再使用、重複、階層継続を個別設定可能な設計を検討。永久ループ・特定キャラ必須を避け、複数編成で検証する。数値採用はAG承認後。TASK-058の操作修正を優先。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L636)
- ### TASK-058 将来の敵キャラクター世界観・造形方針 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L639)
- AG指摘：硬質・尖った造形への偏りを見直し、敵の世界観を確立する。地球の神話・伝承・伝説を着想源として使用可。今回は方針記録のみ、既存素材の変更・追加生成・延期中の敵制作再開は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L640)
- 星・天体・神話・高度文明の既存世界観を維持し、敵ごとに起源、生態または存在理由、所属、地域、物語上の役割、能力、戦闘ギミックを先に設計する。神族・神獣・精霊・妖異・古代文明の守護者・災厄等は分類候補であり未確定。地球の神話をそのまま移植せず、文化的… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L641)
- 硬質装甲・棘・発光・結晶に依存せず、有機的な体、羽毛、毛皮、布、流体、植物、霊体、異形、優美・神聖・不気味等の多様な造形とシルエットを比較する。属性・レア度を単純な装飾量で表現しない。通常・覚醒・最終形態は物語と能力の変化を反映する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L642)
- 将来の制作再開前に既存12ボスと前衛の設定・造形の偏りを監査し、世界観の体系案と個体別改善案を文章で提出する。既存原画・59点の独立素材を保全し、採用・再生成・実装はAGの別承認後。TASK-058の操作改善を優先する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L643)
- ### TASK-058 将来の全キャラクター総合再監修（敵限定方針の対象拡張） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L646)
- AG希望：最終的には味方・召喚・進化・限定・敵前衛・全ボスと各形態を含む全キャラクターを見直す。背景のないキャラも対象。直前の敵世界観方針を全体へ拡張する。今回は方針記録のみ。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L647)
- 制作再開前に全キャラ・形態・原画・配信用素材を棚卸しし、設定、神話・文明との関係、造形、背景の有無と適合性、画質、構図、進化差、スキル、希少性、演出を個別監査する。背景なしが用途上意図的な透過素材か、完成イラストの不足かを区別する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L648)
- 個体ごとに現状維持／部分修正／背景追加／全面再設計の候補と根拠、優先度、工数を提示する。既存の良質な素体・個性・原画・設定を保全し、一律再生成しない。世界観体系と監修基準を先にAGへ提出する。正式採用・画像生成・設定変更・ゲーム反映は別承認。TAS… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L649)
- ### 全キャラクター総合再監修 — AG承認（2026-12-01） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L652)
- AGは全キャラクター再監修方針、改訂ロードマップ、A〜D分類を承認。A: 完成度が高い・現状維持、B: 素体は良い・背景/構図/画質改善、C: 個性が弱い・衣装/武器/設定の部分修正、D: 世界観に合わない・全面再設計。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L653)
- 順序：操作性/UI改善→再試遊→独自神話・世界観確立→全キャラ個別監査→スキル拡充・リキャスト→戦闘/育成バランス→アストレイア/限定召喚→残りボス→全キャラグラフィック再監修→演出/音響→総合検証→正式公開。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L654)
- 個体ID、形態、素材、背景の有無・用途、分類、評価根拠、改善案、優先度、工数を記録し、原画を保全する。分類の個別確定・画像生成・設定変更・正式採用・実装は別承認。今回の承認は方針と分類基準のみで、TASK-058の操作改善を優先する。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L655)

## TASK-059 — 0.1.58-test 再試遊公開準備

- 指示時点の状態　最新最優先・実行待ち。TASK-058のP0/P1/P2実装と自動試験報告を確認済み。外部配備はAG別承認待ち。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L686)、[`03137c2`](https://github.com/AGgameboy/astral-code/commit/03137c2)、[`f5b8649`](https://github.com/AGgameboy/astral-code/commit/f5b8649)
- 実機判定　iPhone 17 Proの057S発熱申告あり。058の実機試験は未実施

当時の実施結果

- 共有基準 f0e9cf2（P0 23f95d5／P1 96cad62／P2 43c4999）を照合。Chrome／Linux WebKitの320・390・768pxで交換確定と取消、被弾0の手札、階層初期手札、パスと5秒、召喚1タップ、図鑑・強化… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L688)
- 配備候補を専用フォルダーとして作成。実行12・配信用画像272の計284点を個別SHA-256で照合。一括／遅延Workerの参照276件を検査した。原画、監査、参照、試験ログを配信アーカイブから除外。候補URLは https://aggamebo… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L689)
- 058専用のIndexedDB、localStorage、ロック、Cache Storage、Workerスコープを用意。旧057Sのプレイヤーを選択し空の新枠へ手動でコピー。上書き、別タブでの二重書込、ソースへの変更を防止。3幅のChromium… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L690)
- iPhone 17 Proで約20分後に発熱が気になったとのAG報告を記録。温度警告、性能低下、原因は未確認。隔離環境で測定し、停止漏れや性能改善は承認前にゲームへ適用していない。画像生成0回。スキル・難易度、公開済み素材、既存セーブ形式の変更なし… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L691)
- 057S／058の通常・軽量をChromiumで各30分実行し、5・10・20・30分地点を記録。30分のレンダラー累積CPUは057Sで通常138.23秒・軽量112.35秒、058で通常138.15秒・軽量113.46秒。各1走の同時実行。音無… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L692)

指示の要求

- 共有作業ブランチの0.1.58-test（P0 23f95d5、P1 96cad62、P2 43c4999）とWORK_REPORT.mdを基準に、実際のHEAD・差分・配信用許可リスト・依存素材を照合。TASK-058の各要求と実装の差を監査。特… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L660)
- 057Sの公開版と本番0.1.20を保全し、別パス /astral-code/playtest-058/ を候補として配備用成果物を準備する。057S試遊セーブを引き継げる安全な方式を設計・隔離検証し、本番セーブ・旧試遊セーブを上書きしない。Wor… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L661)
- Chromium/WebKit 320/390/768pxでTASK-058の主要操作と既存回帰を再確認し、比較画面・検証結果・未実施項目・配備候補URL・復帰手順・コミットをWORK_REPORT.mdに記録。実機未検証を明記。共有作業ブランチへ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L662)
- ### TASK-059 追加：長時間負荷・発熱監査（2026-12-01） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L665)
- AG実機報告：前回057S試遊時、iPhone 17 Proで約20分のプレイ後に発熱が気になった。熱暴走・温度警告・性能低下・原因は未確認。異常と断定しない。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L666)
- 058試遊公開準備に長時間負荷監査を追加。可能な環境で5/10/20/30分の連続戦闘・ホーム・召喚・画面遷移を再現し、CPU時間、フレーム間隔、メモリ推移、画像展開/保持、通信、タイマー・requestAnimationFrame・アニメーション… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L667)
- 057Sと058の同条件比較を可能な範囲で行い、再現手順、環境、測定値、原因候補、改善案をWORK_REPORT.mdに記録。実機温度や電池消費をデスクトップ測定から推定しない。画質低下や仕様変更は無断実施せず、明確な停止漏れ等も修正案を報告して承… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L668)

## TASK-060 — 省電力試験実装・再試遊準備更新

- 指示時点の状態　最新最優先。059の公開準備と長時間監査報告を確認。独立試験実装のみ実行可、正式採用・外部配備は別承認。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L694)、[`2997f31`](https://github.com/AGgameboy/astral-code/commit/2997f31)、[`8bbf05c`](https://github.com/AGgameboy/astral-code/commit/8bbf05c)、[`d8e542b`](https://github.com/AGgameboy/astral-code/commit/d8e542b)、[`c932920`](https://github.com/AGgameboy/astral-code/commit/c932920)、[`d6d204c`](https://github.com/AGgameboy/astral-code/commit/d6d204c)
- 実機判定　実機の発熱・電力は未計測

当時の実施結果

- 省電力試験候補0.1.60-test。配置中は変更した枠、予告、手札と操作状態を更新し、敵・味方の画像ノードを再作成しない。攻撃・敵形態・階層切替の描画は既存処理。戦闘Canvasは軌跡・輪・粒子が尽きた時点で描画を終了。BGMは固定80ms間隔か… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L696)
- ChromiumとLinux WebKitの320・390・768pxで058主要操作、両プレイヤーの057Sセーブコピー、別タブ競合、更新中断と再試行、旧版への復帰を確認。本番・057S・058の保存を隔離。Chromiumのオフライン再読込と、… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L697)
- 058候補を保持し、同じ許可リスト284点で060候補を作成。配信用画像272点のハッシュは058と一致。個別SHA-256、独立保存と復帰手順を記録。外部配備・正式採用はAG別承認待ち。[配備と復帰](art-direction/reviews/… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L698)
- Chromiumの個別プロファイルは各設定で2回。5枚配置の画像ノード追加25→0、通常の戦闘Canvas clearRect 33→23–24、ホームBGMコールバック63→21–22回／5秒。全体のCPU比較は完了済みの無音5分を対象とした。温… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L699)
- 無音5分のレンダラーCPUは通常演出で17.39→16.73秒（3.8%減）、軽量で12.60→12.44秒（1.3%減）。各条件1走で、フレームp95は全条件16.7ms。暫定目安20%には未達。AGの指示で実行中の長時間計測と完走待ちの処理を停… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L700)

指示の要求

- task-059/PERFORMANCE.mdを基準に、盤面DOM再描画、Canvas、画像参照、音楽80msスケジューラを個別プロファイルし、支配的な処理を特定する。停止漏れは現試験では確認されていないため断定しない。差分描画、不要な描画予約の削… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L673)
- 058通常/軽量と改善候補を同一条件で比較。並行回帰を避け、順次複数回の測定、5/10/20/30分のCPU・フレーム・ヒープ・DOM・リスナーを記録。音あり/なしを区別。実際の非表示試験が不能なら明記。CPU削減20%を暫定探索目安とし、未達でも… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L674)
- Chromium/WebKitで058操作・保存コピー・既存回帰を確認し、改善候補の版番号、配信用許可リスト、復帰手順を更新。059の配備候補を保全。WORK_REPORT.mdに測定条件・比較・差分・失敗・未検証を記録し共有push/remote… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L675)

## TASK-061 — 0.1.60-test 実機再試遊への移行

- 指示時点の状態　最新最優先。060試験実装完了、CPU20%探索目安未達、長時間測定中断。外部配備はAGの明示承認待ち。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L702)、[`3f5903a`](https://github.com/AGgameboy/astral-code/commit/3f5903a)、[`8ca4e67`](https://github.com/AGgameboy/astral-code/commit/8ca4e67)
- 実機判定　実機確認は配備後

当時の実施結果

- 実装コミット `1390872fb9ebd89cc59b6f1d50a4e59cb730dc45` と共有ブランチの実装4ファイルを照合。060アーカイブ全284ファイル（実行12・画像272）を個別SHA-256でマニフェストと照合し、ループバッ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L704)
- 候補URLは https://aggameboy.github.io/astral-code/playtest-060/ 。HTTP 404を確認し、外部配備・正式採用はAGの明示承認待ち。復帰は使っていた本番または057SのURLを開く。サイトデ… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L705)
- iPhone 17 Proでの確認は配備後。通常・軽量を同程度の輝度、音量、充電状態で比較し、5／10／20分を目安に温かさ、操作性、電池残量、輝度低下を任意で記録。熱い場合は中止。実機の温度と電力は未測定。追加の長時間自動計測、ゲーム実装変更、画… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L706)
- 短時間再確認はChromiumとLinux WebKitの320・390・768pxで起動、Workerスコープ、057S両プレイヤーのコピー、上書き・二重コピー防止、更新中断と再試行、復帰に合格。本番・057S・058の保存とキャッシュの保全も確… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L707)

指示の要求

- 060候補を優先し、task-060/DEPLOY.mdとdeploy-manifest.jsonの実装コミット・284点・ハッシュ・保存分離を最終照合。既存本番、057S、058候補を保全。追加長時間自動測定や新機能・画像制作は行わない。承認前は… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L680)
- AGが明示承認した場合のみ /astral-code/playtest-060/ を新規配備。既存公開版を上書きせず、実URLのHTTP、版、主要素材、Workerスコープ、保存コピー、旧版起動を確認。安全性未確認なら配備停止。公開コミットと復帰手… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L681)
- 実機試遊はiPhone 17 Proで通常/軽量、同程度の輝度・音量・充電状態を比較し、5/10/20分を目安に発熱、操作性、電池残量、輝度低下を任意記録。熱い場合は中止し、無理な再現を要求しない。実機温度・電力は未測定と区別。次の世界観設計は再試… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L682)

## TASK-062 — 060試遊公開承認待ち・配備実行予約

- 指示時点の状態　061公開前検証完了。AGの明示公開承認待ち。承認前の追加試験・実装・配備は禁止。
- 実装・制作の根拠　[当時の作業報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L709)、[`64c821a`](https://github.com/AGgameboy/astral-code/commit/64c821a)、[`2831c70`](https://github.com/AGgameboy/astral-code/commit/2831c70)、[`64c2f10`](https://github.com/AGgameboy/astral-code/commit/64c2f10)
- 実機判定　実URLのChromium合格。iPhone未確認

当時の実施結果

- AGの明示承認を確認し、公開コミット `2831c708c1a6034457716cd9da3b02ce31b9842b` で `playtest-060/` の284ファイルのみ追加した。実装基準は `1390872fb9ebd89cc59b6f… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L711)
- 最初の確認窓ではPagesの配信待ちでHTTP 404。反映後に実URLはHTTP 200。入口、Worker、CSS、音声、保存、戦闘演出と主要画像2点の配信ハッシュがマニフェストと一致。本番0.1.20と057Sの公開入口もHTTP 200で、… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L712)
- 実URLでChromium 390pxの起動を確認。各版のWorkerスコープ、060の5秒入力、057Sからの空き枠コピー、再読込後の引継ぎ、再コピー拒否、旧セーブの保全、本番と057Sへの復帰に合格。検証は使い捨てのブラウザー領域で実施。iPh… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L713)
- 初回はオンラインで開く。057Sのセーブを引き継ぐ場合はホームの設定から「057Sからコピー」を選ぶ。復帰時は利用していた [057S](https://aggameboy.github.io/astral-code/playtest-057s/)… [報告](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L714)

指示の要求

- AGが0.1.60-testの試遊公開を明示承認した場合のみ、061で照合済みの実装1390872fb9ebd89cc59b6f1d50a4e59cb730dc45、284点の配備物を /astral-code/playtest-060/ に新規配… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L687)
- 承認がない場合は待機し、同じ検証を繰り返さない。実機試遊結果を受けて次の世界観設計へ進む。正式採用・本番上書き・追加画像・難易度変更は禁止。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L688)
- ### TASK-062 AG公開承認（2026-12-01） [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L691)
- AGが0.1.60-testの試遊公開を明示承認。TASK-062の配備を直ちに実行可。新規 /astral-code/playtest-060/ のみ配備し、本番・057S・058候補を保全。公開後の実URL・版・主要素材・Worker・保存コピ… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L692)

## TASK-063 — 060実機再試遊・フィードバック待ち

- 指示時点の状態　062公開完了報告確認。公開コミット2831c708c1a6034457716cd9da3b02ce31b9842b。AG実機試遊待ち。
- 実装・制作の根拠　AG実機待ち。TASK-064で操作面の指示追加
- 実機判定　AG試遊結果待ち

指示の要求

- 公開URL https://aggameboy.github.io/astral-code/playtest-060/ 。AGの操作性・画質・音・保存・発熱の確認結果を待つ。未確認を不合格扱いしない。熱い場合は試遊中止。実機結果を受けて優先度と修正… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L697)
- 待機中は既存公開・保存・原画を保全し、追加自動試験、画像生成、ゲーム変更、再配備を行わない。実機結果確認後に承認済みロードマップの独自神話・世界観設計へ移行する。正式採用・本番反映は別承認。 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L698)

## TASK-064 — 実機要求差分修正

- 指示時点の状態　個別追記参照
- 実装・制作の根拠　今回の実装と短時間試験は作業報告のTASK-064参照
- 実機判定　AG実機指摘を反映。新候補の実機判定待ち

指示の要求

- P0: 同一フィールド左右交換の実タッチ再現。手札・配置済み枠の隣接/非隣接交換、取消、5秒境界、予告一致を検証。参考動画約5.6秒の移動とカウントダウンを参照（指位置・全ルール未確定、転載禁止）。パネル自体の一体描画、見切れ・貼付感解消を比較画面… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L702)
- P1: 召喚はめくるだけ、自動拡大なし、開封済みタップで詳細。全開封後に続けて引くと確認完了。残高・二重消費・復帰・NEW維持。ソート再表示修正、編成ソート追加。編成・強化・図鑑は正方形アイコン、編成・強化長押し詳細、図鑑タップ詳細。ホームは上部R… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L703)
- P2: 100回毎★6確定（途中★6で周期リセットなしを推奨）、重複は召喚専用ポイント、アイテム・選択★6交換、限定★7交換不可。今回は設計と現行監査のみ。通常率維持、既存カウンタ移行、100回目置換/追加、限定バナー、既存重複、ポイント量・価格・… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L704)
- 過去TASKS/WORK_REPORT全件の要求別実装状況、根拠コミット、実機結果を一覧化。自動合格と実機合格を分離。短時間タッチ回帰・比較画面を報告、共有push/remote照合。060公開・セーブ保全。UI完了判定撤回、世界観は再試遊後。画像… [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L705)
- ### TASK-064 P0仕様確定 — AG確認 [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L708)
- 同一フィールド内の左右交換はドロップ先との単発交換ではない。パネルを保持したまま左右へ移動し、隣接パネルを通過するたびに即時交換する。連続通過では経路順に交換し、逆方向も同様。例 A B C D E のAをD位置まで保持移動すると B C D A … [指示本文](https://github.com/AGgameboy/astral-code/blob/f6950576f8a56b5e64cd85039275a7788fb0ced7/TASKS.md#L709)

## TASK番号のない作業報告

- [報告テンプレート](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L5)
- [初期状態](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L15)
- [チャット制作分のアーカイブ — セフィラ、ネリカ、オルネア](https://github.com/AGgameboy/astral-code/blob/64c821a2cc0cd85daa5e12a8e33b2f5bb0e5e8b6/WORK_REPORT.md#L142)
