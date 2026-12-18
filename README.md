# 57cho-annotator — 文節帖（Bunsetsu-chō）v0.6

日本語の文節分割・仮名変換・五七調分析ツール。ビルド不要の静的サイト（`index.html` 1ファイル）と、近代文語UniDic で解析する小さな Python サーバ（`server.py`）からなります。

- オンライン版：https://idiig.github.io/57cho-annotator/ （近代文語UniDic は試験公開中の解析サーバ https://mac-mini-2026.tail36c8f0.ts.net/ を使用。サーバ停止時は Kuromoji で解析）

## 機能

- 文単位の解析（改行・。！？に加え、読点の前が終止形・命令形・終助詞・係り結びの結びなら文末とみなす）・モーラ数列の Excel 出力（結合後・結合前・読み対照の3シート。拍数列は1文1セルで「5/8/4」の形式）
- 読みは原文の上に表示。Excel では同一セルの改行で表現
- 結合アルゴリズム：動的計画法（DP、既定）・貪欲法から選択可能。Excel ファイル名にアルゴリズムを記録
- 区分の得点：5・7拍 +5、字余り +4、6・8拍 +3、4拍 +1、9拍 0、3拍以下・10拍以上 −2。DP は合計点を最大化（同点なら5・7拍の区分が多い方、次に結合が少ない方）
- 字余り：6・8拍の区分で、2語目以降の語が母音（あいうお）で始まる場合は母音融合とみなし5・7拍に数える（年の内に → 5拍）
- 五七調パターン：文内の 5-7-5-7-7・5-7-5・5-7・7-5・7-7・5-5 を色線で表示。出現数と最大連鎖（パターンを繰り返して続く区分数）、区分 2・3・5-gram のうち全区分が5・7拍の割合を集計し、Excel にも出力
- 字形統一：旧字体・異体字を新字体に統一して解析（出力も統一／原文の字形を保持／統一しない を選択）
- 歴史的仮名遣いの送り仮名補正：商ひ・言ふ・問はず等を解析時のみ現代仮名遣いで辞書照合（読みは原文の仮名を保持）
- 踊り字展開：青空文庫のくの字点（／＼・／″＼）と ゝゞヽヾ を展開して解析
- ユーザー辞書：文節境界と読みを人手で指定。辞書は各自のブラウザに保存し、サーバには送信しない。ファイルとしてダウンロード・読み込みが可能。`example-dict.txt` は『たけくらべ』冒頭用の例（初回はこれを読み込む）
- 推奨区切り（五七調の結合後）を表示し、境界（クリック・ドラッグ）・読み（クリック）・文の区切り（境界を Shift+クリックで分割、文番号クリックで前の文と結合）を手動調整。調整はユーザー辞書に自動で書き込み、再計算する

## プライバシー

Kuromoji モードでは辞書（[Kuromoji.js](https://github.com/takuyaa/kuromoji.js) / IPADIC）を jsDelivr CDN から取得し、入力本文はブラウザ内で処理します。近代文語UniDic モードでは本文を解析サーバ（ローカル版は 127.0.0.1、オンライン版は上記サーバ）に送信します。サーバは本文を保存しません。

## ローカルで動かす

### 近代文語UniDic を使う（推奨）

旧字体・歴史的仮名遣い・文語活用をそのまま解析できます。辞書が約 2.5GB あるため、ブラウザではなくローカルの Python サーバで解析します。

```sh
# 1. 辞書（国立国語研究所 近代文語UniDic, CC BY-NC-SA 4.0）を取得・展開
mkdir -p ~/.local/share/unidic/kindai-bungo-v202512
curl -LO https://clrd.ninjal.ac.jp/unidic_archive/2512/unidic-kindai-bungo-v202512.zip
unzip unidic-kindai-bungo-v202512.zip -d ~/.local/share/unidic/kindai-bungo-v202512

# 2. 依存（MeCab 同梱の fugashi）
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 3. 起動 → http://127.0.0.1:2718/
.venv/bin/python server.py            # --dict PATH / --port N で変更可
```

辞書はリポジトリに含めません（非営利ライセンスのため）。入力本文は 127.0.0.1 のサーバにのみ送信されます。

### 静的ファイルのみ（Kuromoji・現代語辞書）

```sh
python3 -m http.server 2718
```

### オンライン版の構成

- フロントエンド：このリポジトリの `main` を GitHub Pages で配信。`index.html` の `REMOTE_API` に解析サーバの URL を設定する（`?api=URL` で一時的に上書き可）。
- 解析サーバ（任意）：`space/` の Dockerfile と README を Hugging Face Space（Docker SDK、PRO が必要）などに置き、`REMOTE_API` に URL を設定する。ビルド時に近代文語UniDic を国立国語研究所から取得し、`server.py --cors https://idiig.github.io` で起動する。

## ライセンス

近代文語UniDic（国立国語研究所「通時コーパス」プロジェクト、実装：小木曽智信）は [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) です。本リポジトリには辞書を含めず、解析サーバでは配布形式のまま使用します。UniDic モードの利用は非営利目的に限られます。
