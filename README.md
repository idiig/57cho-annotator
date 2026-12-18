# 57cho-annotator — 文節帖（Bunsetsu-chō）v0.6

日本語の文節分割・仮名変換・五七調分析ツール。ビルド不要の静的サイト（`index.html` 1ファイル）と、近代文語UniDic で解析する小さな Python サーバ（`server.py`）からなります。

- オンライン版：https://idiig-57cho-annotator.hf.space/ （Hugging Face Space：画面と近代文語UniDic 解析サーバ）
- GitHub Pages 版：https://idiig.github.io/57cho-annotator/ （上記の解析サーバを利用）
  （近代文語UniDic は Hugging Face Space 上の解析サーバを使用。サーバ休止中は起動まで1〜2分かかり、その間は Kuromoji で解析できます）

## 機能

- 文単位の解析（改行・。！？に加え、読点の前が終止形・命令形・終助詞・係り結びの結びなら文末とみなす）・モーラ数列の Excel 出力（結合後・結合前・読み対照の3シート）
- 読みは原文の上に表示。Excel では同一セルの改行で表現
- 結合アルゴリズム：動的計画法（DP、既定）・貪欲法から選択可能。Excel ファイル名にアルゴリズムを記録
- 字形統一：旧字体・異体字を新字体に統一して解析（出力も統一／原文の字形を保持／統一しない を選択）
- 歴史的仮名遣いの送り仮名補正：商ひ・言ふ・問はず等を解析時のみ現代仮名遣いで辞書照合（読みは原文の仮名を保持）
- 踊り字展開：青空文庫のくの字点（／＼・／″＼）と ゝゞヽヾ を展開して解析
- ユーザー辞書（`user-dict.txt`）：文節境界と読みを人手で指定。画面の「05 ユーザー辞書」で編集・保存（server.py 起動時）
- 推奨区切り（五七調の結合後）を表示し、境界（クリック・ドラッグ）と読み（クリック）を手動調整。調整は user-dict.txt に自動で書き込み、再計算する（オンライン版ではブラウザ内に保存し、「ダウンロード」で user-dict.txt として取得）

## プライバシー

Kuromoji モードでは辞書（[Kuromoji.js](https://github.com/takuyaa/kuromoji.js) / IPADIC）を jsDelivr CDN から取得し、入力本文はブラウザ内で処理します。近代文語UniDic モードでは本文を解析サーバ（ローカル版は 127.0.0.1、オンライン版は Hugging Face Space）に送信します。サーバは本文を保存しません。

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
- 解析サーバ：`space/` の Dockerfile と README を Hugging Face Space（Docker SDK）に置く。ビルド時に近代文語UniDic を国立国語研究所から取得し、`server.py --read-only --cors https://idiig.github.io` で起動する。

## ライセンス

近代文語UniDic（国立国語研究所「通時コーパス」プロジェクト、実装：小木曽智信）は [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) です。本リポジトリには辞書を含めず、解析サーバでは配布形式のまま使用します。UniDic モードの利用は非営利目的に限られます。
