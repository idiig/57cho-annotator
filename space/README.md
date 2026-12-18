---
title: 57cho-annotator UniDic API
emoji: 📜
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
license: cc-by-nc-sa-4.0
---

近代文語UniDic による形態素解析 API。フロントエンドは
[GitHub Pages 版](https://idiig.github.io/57cho-annotator/)・[Space 上の画面](https://idiig-57cho-annotator.hf.space/)
（ソース：[idiig/57cho-annotator](https://github.com/idiig/57cho-annotator)）。

- `GET /api/health` / `POST /api/unidic {"texts": [...]}`
- 辞書：近代文語UniDic ver. 2025.12（国立国語研究所「通時コーパス」プロジェクト, CC BY-NC-SA 4.0）。
  ビルド時に国立国語研究所の配布サイトから取得し、形式は変更していません。非営利の利用に限ります。
- 入力本文は解析にのみ使い、保存しません。
