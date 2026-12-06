# ced-skills の概要

**ced** は **C**raft **E**xplanation **D**ocs（解説の資料を作る）の頭文字です。URL・PDF・Word／Excel／PowerPoint・YouTube の動画・フォルダ・ZIP から、**解説メモ**と**解説スライド**を、1 回の指示で作るスキルのセットです。

## 何ができるか

- 資料を Markdown（見出しや表を書ける軽い文書の形式）にする
- Markdown から、解説メモ一式（5 つのファイル）を作る
- 解説をスライド（Markdown と、ブラウザで開く HTML）にする
- 上の 3 つを、1 度の指示でまとめて行う（`ced-explain` が入口）

## 流れ

```
入力（URL・PDF・動画・フォルダ・ZIP など）
      ↓  ced-explain に「解説して」と頼む
      ↓  ced-url-to-md（PDF は ced-pdf-to-md-ja）で Markdown にする
      ↓  ced-craft-explanation-docs で解説メモを作る
      ↓  ced-websearch-slide-ja でスライドを作る
出力（今いるフォルダの直下に YYMMDD_<名前>/）
```

## できあがるもの

| ファイル | 中身 |
|---|---|
| `README.md` | 下の 4 つの案内（入力の URL や題の記録） |
| `01_source.md` | 入力を Markdown にしたもの（元の本文は変えない） |
| `02_explanation_memo.md` | 解説メモ（内容の整理と解説） |
| `11_question_and_answer.md` | 内容を確かめる FAQ |
| `12_LLM_prompts_as_guide.md` | 続きを AI に聞くためのプロンプト集 |
| `docs/<名前>-slides.md`・`.html` | 解説スライド。`.md` は編集用、`.html` はブラウザで開く |
| `.work/` | 中間ファイル（使わなくてよい） |

フォルダ名は `YYMMDD_<名前>`（日付は、YouTube・Web は公開日、PDF・Office は作成日。取れないときは実行した日。名前は英小文字・数字・`-` で 40 文字以内）です。

## 一部だけ使う

全部を作らず、1 つの工程だけを頼むこともできます。

- 「この URL を Markdown にして」→ 変換だけ（`ced-url-to-md`）
- 「この PDF を md にして」→ PDF の変換だけ（`ced-pdf-to-md-ja`）
- 「この MD の解説メモだけ作って」→ 解説メモだけ（`ced-craft-explanation-docs`）
- 「この MD をスライドにして」→ スライドだけ（`ced-websearch-slide-ja`）

スキルごとの役割は `skills.md`、頼み方の詳細は `usage.md` を見てください。
