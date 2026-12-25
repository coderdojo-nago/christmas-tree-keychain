# クリスマスツリーのキーホルダー 🎄

CoderDojo名護のロゴマークが入った、3Dプリンター用のキーホルダーです。印刷の様子を描いたCG動画と、その元データも入っています。

CoderDojo名護が管理しています。動画はCoderDojo名護とCoderDojo恩納@OISTの合同名義です。

*A 3D-printable Christmas tree keychain by CoderDojo Nago (Okinawa, Japan), with a Blender animation of it being printed.*

![印刷の様子](images/printing.gif)

[動画を見る（約25秒・音楽つき）](video/christmas-tree-keychain.mp4)

## 印刷する

使うファイル: [`stl/christmas-tree-keychain.stl`](stl/christmas-tree-keychain.stl)

| 項目 | 値 |
|---|---|
| 大きさ | 約52 × 69 × 3.2 mm |
| 土台の厚さ | 2.0 mm |
| マーク・星・飾りの高さ | 土台から1.2 mm |
| サポート材 | 不要 |
| 想定ノズル | 0.4 mm |

### 2色にする方法

1色だけ使えるプリンターでも、途中でフィラメントを替えれば2色になります。

1. 緑のフィラメントで印刷を始めます。
2. 高さ2.0 mmまで印刷したら、一時停止します。
3. 白のフィラメントに交換して、印刷を再開します。

1色のままでも、マークは凸凹で見えます。

> **注意**
> - このデータは、まだ試し刷りをしていません。「0」と「1」の線は約0.6 mmと細いので、最初の1個で出方を確認してください。
> - ノズルとベッドは高温になります。フィラメントの交換は大人が行うか、大人と一緒に行ってください。
> - 小さな部品なので、小さなお子さんの誤飲に気をつけてください。

## 中身

| フォルダ | 内容 |
|---|---|
| `stl/` | 印刷用データ |
| `blender/` | 動画の元データ（Blender 5.3で作成） |
| `scripts/` | 形とシーンを作るPythonスクリプト |
| `video/` | 完成した動画 |
| `images/` | このページの画像 |

動画に出てくるプリンターは、オリジナルのデザインです。実在の製品を再現したものではありません。

## 動画を作り直す

Python 3.13、ffmpeg、Noto Sans CJK JP フォントが必要です。Linuxで動作を確認しています。

```bash
pip install -r scripts/requirements.txt
python scripts/make_stl.py        # STL
python scripts/build_scene.py     # Blenderファイル
python scripts/render.py          # 全744コマを描画（--full で1920×1080・高画質）
python scripts/make_music.py      # 音楽
python scripts/make_captions.py   # 字幕
python scripts/finish_video.py    # MP4に仕上げる
```

描画には時間がかかります。GPUのない2コアの環境で、1コマあたり約5秒でした。`python scripts/render.py 1 75` のように範囲を指定すれば、一部だけ試せます。

形は `scripts/geo.py` で変えられます。

## 利用条件

- **STL・Blenderファイル・動画・画像:** [CC BY 4.0](LICENSE)。「CoderDojo名護」と書けば、改変も配布も自由です。
- **`scripts/` のコード:** [MIT License](scripts/LICENSE)
- **ロゴマークは対象外です。** CoderDojo名護の目印なので、別の活動や団体のマークとしては使わないでください。このキーホルダーをそのまま印刷して使うのは自由です。改変して配るときは、マークを外すか、ご自身のマークに替えてください。

音楽は「ジングルベル」（James Pierpont、1857年、著作権の保護期間は終了）を、スクリプトで演奏したものです。

## 制作

CoderDojo名護が、AIのClaude（Anthropic）と一緒に作りました。形・シーン・スクリプト・この説明文の作成にClaudeを使っています。
