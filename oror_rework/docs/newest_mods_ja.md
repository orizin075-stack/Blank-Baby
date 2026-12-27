# 最新のMODの演出を調べた記録（12月27日「最新のMODのエフェクトやムービーとかも調べてみて　桁違いだから」）

見られた物：検索で読める説明文、紹介動画の公開の表紙と自動フレーム、Photon（Low-Drag-MC、CC BY-NC-SA 4.0）の公開リポジトリの説明とファイル名。**コードも素材も写していない。** 公式サイトの本文と動画の本編は見ていない（この環境から開けない）。

## いちばん違った物：The Shooting Star［Demo］（rimuru_dev、2026年、CurseForgeで約80万回）
1つの武器の1発が、約18秒の一続きの映画になっている。
1. 地面に赤い光の印（軌道からの照準）
2. カメラが光をさかのぼり、地球→土星→太陽系→天の川の外まで、切れ目なく飛ぶ
3. 銀河の縁に浮かぶ砲が溜めて、撃つ
4. 光と一緒に地上へ戻る → 着弾。世界の柱が上から下まで消える
5. あとが残る：空の色が変わったまま、光る結晶、裂け目、浮いた大地
- 北斗七星が1つずつ落ちる技、大地を空へ持ち上げる技（立方体の格子と時空の網）、地球を囲って砕く技。
- 砲と黒い星は、画像ではなくその場の計算（シェーダー）で描く。字幕は細い書体で小さく、広い字間。飛ばすキーあり。

## ほかの流れ
- **Photon 2.2**（多くのMODの土台）：時間軸（Timeline）で光・音・カメラ・画面効果を並べる。画面効果は、にじむ光、被写界深度、周辺減光、色収差、乱れ、フィルムの粒、輪郭、色の調整など。粒ではなく立体の破片。まとめて描いて軽くする。
- **Impact Frames** 系（1.21.1用が今年いくつも出ている）：当たった瞬間に、絵を数コマだけ別の絵柄に替えて止める。
- **Ascendants Bosses**：空の裂け目から主が降りる場面を、戦う場所でそのまま見せる。
- **God Wand / Clover Craft**：技ごとの専用カット、Photonの光。

## いままでの自作に足りなかった物 → 作った物（r117）
| 足りなかった物 | 作った物 |
|---|---|
| 規模（舞台がその場だけ） | 星の舞台14種（黒い星、断たれる星、日食、銀河、星の炎、赤い月、果てのない広間、星の生まれる雲、雲上の雷、氷の光、光の大樹、深い海、合わせ鏡、光の道）。`tools/fx/cosmos/`、画像なし・計算だけ |
| 一続きのカメラ | 舞台ごとに1本の動き（始まりと終わりが速い）。`fx/client/Cosmos.eye` |
| 舞台から世界へ戻る場面 | 舞台がガラスのように割れ、破片の間から世界が見える（`oror_lay.fsh`） |
| あとに残る変化 | 着弾のあと、空そのものがその神の空になる。神が本気になったとき、国王が立ち上がったとき、七禍が1柱ずつ現れるときも |
| 領域の中が絵 | 生きた空（同じ計算を半球に。1コマに6分の1ずつ描くので軽い） |
| 字幕がゲームの文字 | 明朝体（Shippori Mincho、OFL）。1文字ずつ現れ、字間がゆっくり広がる |

## 守ること
- 時計・竜・骨などの飾りは使わない。ほかの作品の兵器・場面をまねない（見せ方だけ学ぶ）。
- 重さ：舞台は数秒だけ、画面より小さく描いて広げる。空は小分けに描く。画面効果の設定を0にすると出ない。
- 地形は壊さない（世界が消えるのは困る）。

出典：[CurseForge: The Shooting Star](https://www.curseforge.com/minecraft/mc-mods/the-shooting-star-demo)、[themodhunter](https://themodhunter.com/mods/the-shooting-star/)、[動画1](https://www.youtube.com/watch?v=JmGFgyy6hfw)、[動画2](https://www.youtube.com/watch?v=ikbHzCa-4ZI)、[Photon](https://github.com/Low-Drag-MC/Photon)、[Photon 2.2](https://www.curseforge.com/minecraft/mc-mods/photon/files/8480501)、[Simple Impact Frames](https://www.curseforge.com/minecraft/mc-mods/simple-impact-frames/files/8050199)、[Ascendants Bosses](https://www.9minecraft.net/ascendants-bosses-mod/)、[God Wand](https://www.curseforge.com/minecraft/mc-mods/god-wand)、[Clover Craft](https://www.curseforge.com/minecraft/mc-mods/clover-craft-black-clover)
