# 文節帖（Bunsetsu-chō）v0.5

日本語の文節分割・仮名変換・五七調分析ツール。ビルド不要の静的サイト（`index.html` 1ファイル）です。

## 機能

- 文単位の解析・モーラ数列の Excel 出力（結合後・結合前・読み対照の3シート）
- 読みは原文の上に表示。Excel では同一セルの改行で表現
- 結合アルゴリズム：動的計画法（DP、既定）・貪欲法から選択可能。Excel ファイル名にアルゴリズムを記録
- Excel 出力は自動解析結果を対象とし、手動編集は反映されません

## プライバシー

辞書（[Kuromoji.js](https://github.com/takuyaa/kuromoji.js) / IPADIC）は初回のみ jsDelivr CDN から取得します。入力本文はブラウザ内で処理し、外部に送信しません。

## ローカルで動かす

```sh
python3 -m http.server 8000
# → http://localhost:8000
```

## デプロイ（Netlify）

- **Netlify Drop**：このフォルダをそのままアップロード
- **Git 連携**：このリポジトリを Netlify に接続（`netlify.toml` 設定済み、ビルドコマンドなし、公開ディレクトリはルート）
