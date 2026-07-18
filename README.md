# Py Icon Converter

画像ファイル（PNG / JPEG / BMP / GIF）を Windows 用の `.ico` ファイルへ変換するデスクトップツールです。

Python と Tkinter で実装されており、アイコン品質を重視した変換とプレビュー機能を備えています。

---

## 主な機能

- PNG / JPEG / BMP / GIF を ICO へ変換
- 複数サイズを 1 つの ICO に格納
  - 16×16
  - 32×32
  - 48×48
  - 64×64
  - 128×128
  - 256×256
- Windows API による ICO ファイルの自動検証
- サイズ別プレビュー表示
- 市松模様背景による透明部分の確認
- 高品質 Lanczos リサンプリング
- 正方形キャンバスへの自動配置
- RGBA（透明）画像対応
- サイズごとの画像最適化

---

## 動作環境

- Python 3.12 以上
- Windows 10 / Windows 11

---

## インストール

### リポジトリを取得

```bash
git clone https://github.com/tekku-taro/py-icon-converter.git

cd py-icon-converter
```

### 必要ライブラリ

```bash
pip install pillow
```

---

## 起動

```bash
python icon_converter.py
```

---

## 使い方

1. 「アイコンに変換」をクリック
2. 元画像を選択
3. 保存先フォルダを選択
4. ICO を生成
5. 自動検証
6. プレビュー表示

---

## アイコン生成処理

画像は以下の手順で処理されます。

```
元画像
    │
    ▼
RGBA化
    │
    ▼
正方形キャンバスへ中央配置
    │
    ▼
Lanczos リサンプリング
    │
    ▼
サイズ別画像生成
    │
    ├──16px
    ├──32px
    ├──48px
    ├──64px
    ├──128px
    └──256px
    │
    ▼
PNG形式 ICO 作成
```

---

## サイズ別最適化

サイズごとに異なる画像処理を適用できます。

例

|サイズ|処理|
|------:|----|
|256|加工なし|
|128|軽いシャープネス|
|64|軽い Unsharp Mask|
|48|やや強い Unsharp Mask|
|32|強い Unsharp Mask|
|16|最大のシャープネス|

設定は

```
icon_config.py
```

から変更できます。

---

## プレビュー

変換後に各サイズを一覧表示します。

- 16×16
- 32×32
- 48×48
- 64×64
- 128×128
- 256×256

背景は市松模様となっており、PNG の透明部分を確認できます。

---

## プロジェクト構成

```
.
├── icon_converter.py
├── icon_config.py
├── writers
│   ├── __init__.py
│   └── icon_writer.py
├── README.md
└── requirements.txt
```

---

## IconWriter

ICO ファイルは Pillow の ICO 保存機能を利用せず、自前の `IconWriter` クラスで生成しています。

特徴

- PNG 形式 ICO
- サイズ別画像を個別生成

---

## ライセンス

MIT License