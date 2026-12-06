# スキルの一覧と、直接頼む言い方

ced-skills には 5 つのスキルがあります。ふだんは最初の `ced-explain` に頼めば、必要な子スキルが呼ばれます。

| スキル | 受け持つこと | 直接頼む言い方の例 |
|---|---|---|
| `ced-explain` | 入口。依頼を聞き、案内・子スキルの呼び出し・一括の作成に振り分ける | 「この URL を解説して」「何ができますか？」 |
| `ced-url-to-md` | URL・ファイル（html・pdf・docx・xlsx・pptx）・YouTube を Markdown にする。フォルダ・ZIP は 1 件ずつに分ける | 「この URL を Markdown にして」「この pptx を md に」「動画の文字起こしを md に」 |
| `ced-pdf-to-md-ja` | PDF を、表と図を保ったまま Markdown にする。数値が読み取れる図は SVG で再現する | 「この PDF を Markdown にして。図も含めて」 |
| `ced-craft-explanation-docs` | Markdown から、解説メモ一式（README・本文の複製・解説メモ・FAQ・LLM 用プロンプト）を作る | 「この MD の解説メモを作って」「FAQ とガイド用プロンプトも作って」 |
| `ced-websearch-slide-ja` | スライド（Markdown と HTML）を作る。Web 検索で集めた情報や、解説メモから作れる。スライド MD と HTML の相互変換もできる | 「この解説メモをスライドにして」「このスライド MD を HTML にして」 |

## 使い分け

- **変換だけ**ほしい → `ced-url-to-md`（PDF の図や表を保ちたいときは `ced-pdf-to-md-ja`）
- **解説メモだけ**ほしい → `ced-craft-explanation-docs`（元が URL やファイルなら、先に Markdown にする）
- **スライドだけ**ほしい → `ced-websearch-slide-ja`
- **全部まとめて**ほしい → `ced-explain`

子スキルの名前を指定して頼んでもかまいません。名前を指定しない「Markdown にして」「スライドにして」といった依頼は、まず `ced-explain` が受け、適切な子スキルに振り分けます。

## 対象外

- GLOBIS 学び放題の講座フォルダの深掘りは、別のスキル（`globis-course-deepdive`）の担当です。
- スライドを伴わない Web ページや PDF の変換だけの依頼は、`ced-websearch-slide-ja` ではなく `ced-url-to-md`・`ced-pdf-to-md-ja` の担当です。
