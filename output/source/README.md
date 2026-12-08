# わちゃの手帳ひとま 幕間動画 — 編集用データ

## Canva(デザインの修正はここで)
- 【幕間・編集用】わちゃの手帳ひとま … アイコン・文字・装飾が別々の要素のまま入った元デザイン (design id: DAHdHGiiyPo)
- 幕間アニメ素材(背景のみ) … 上のデザインからアイコンと文字を外した背景素材 (design id: DAHdHMlvrYA)

## 動画の作り直し手順
1. Canvaで上の2つを 1920×1080 PNG で書き出し、`layers/full.png`(完成形)と `layers/plate.png`(背景のみ)に置き換える
2. `python3 layers.py layers` → `python3 split.py layers`(アイコンと9文字を切り出し)
3. `python3 render.py layers`(60フレーム描画)、`python3 sfx.py`(効果音生成)
4. `ffmpeg -framerate 30 -i frames/f%03d.png -i sfx.wav -c:v libx264 -pix_fmt yuv420p -crf 16 -c:a aac -b:a 192k -shortest out.mp4`

タイミング(render.py / sfx.py 内):水色の丸ワイプ 0–0.34秒 / アイコン登場 0.12秒〜 /
文字 0.42秒〜1文字0.045秒ずつ / アイコンが弾む 1.05秒 / 閉じるワイプ 1.72–2.0秒
