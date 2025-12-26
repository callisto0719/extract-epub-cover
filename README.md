# extract-epub-cover

Python 3 向けのコマンドラインツールで、指定ディレクトリ直下の EPUB から表紙画像 (`item/image/cover.jpg`) をまとめて抽出し、元ファイルと同じベース名の `.jpg` として保存します。アーキテクチャメモは `docs/implementation.md` を参照してください。

## セットアップ
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .  # pyproject 未整備なら不要
```

## 使い方
基本コマンド:
```bash
python3 src/extract_cover.py --source /path/to/epubs
```
またはモジュール経由で:
```bash
python3 -m extract_epub_cover --source /path/to/epubs
```

主なオプション:
- `--cover-path` (既定: `item/image/cover.jpg`): EPUB 内の表紙ファイルパスを変更します。
- `--overwrite`: 既存の `*.jpg` を上書きします (指定しない場合はスキップ)。
- `-v` / `--verbose`: INFO ログに加えて DEBUG ログも表示します。

## 実行フロー
1. `--source` で指定したディレクトリを検証し、直下にある `.epub` を列挙します。
2. 各 EPUB から表紙ファイルを抽出し、一時領域で `basename.jpg` にリネームしたうえで同じディレクトリに移動します。
3. 表紙が存在しない、もしくは出力ファイルが既にある場合はスキップしてログに記録します。
4. 処理後は成功・スキップ・エラーの件数を集計してログ出力し、エラーがあれば終了コード 1 を返します。

## 注意事項
- 表紙のパスが異なる EPUB のために `--cover-path` を個別指定できます。大量の差異がある場合は設定ファイル化を検討してください。
- `.jpg` の競合を避けたい場合は処理前に退避するか、別ディレクトリへコピーしてから処理してください。
- テストやダミー EPUB の準備方法など詳細は `docs/implementation.md` を参照してください。
