# ced-skills

## Craft Explanation Docs Skills
URL・PDF・Word／Excel／PowerPoint・YouTube の動画から、**解説メモ**と**解説スライド**を、Claude Code への 1 回の指示で作るプラグインです。

> **ced** は **C**raft **E**xplanation **D**ocs（解説の資料を作る）の頭文字です。

- Craft：手をかけて作る
- Explanation：解説（読んだ人が内容を理解できるようにする説明）
- Docs：資料（Documents）

このプラグインに入っているスキルは、どれも「解説の資料を作る」仕事の一部を受け持ちます。そのため、スキルの名前には `ced-` を付けています。同じ働きの元のスキル（`url-to-md` など）を別に入れていても、名前で見分けられるようにするためでもあります。

| スキル | 受け持つこと |
|---|---|
| `ced-explain` | **入口（最初のスキル）**。依頼を聞いて、案内・子スキルの呼び出し・解説メモとスライドの一括作成に振り分ける |
| `ced-url-to-md` | URL・ファイル・YouTube を Markdown（見出しや表を書ける軽い文書の形式）にする |
| `ced-pdf-to-md-ja` | PDF を、表と図を保ったまま Markdown にする |
| `ced-craft-explanation-docs` | Markdown から、解説メモ一式（5 つのファイル）を作る |
| `ced-websearch-slide-ja` | 解説をスライド（Markdown と HTML）にする |

**ふだん話しかけるのは `ced-explain` だけ**です。「この URL を解説して」と頼めば、残りの 4 つを順に呼んで、解説メモとスライドまで作ります。「この URL を Markdown にして」「解説メモだけ作って」のように一部だけ頼むと、該当する子スキルに振り分けます。

### 「何ができますか？」と聞く

`ced-explain` に「何ができますか？」「使い方を教えて」と聞くと、何も作らずに、同梱の文書をもとに案内します。その文書は `plugins/ced-explain/references/` にあります（この README より詳しい、正本です）。

| 文書 | 中身 |
|---|---|
| [overview.md](plugins/ced-explain/references/overview.md) | 何ができるか、流れ、できあがるもの |
| [skills.md](plugins/ced-explain/references/skills.md) | 5 つのスキルの役割と、直接頼む言い方 |
| [usage.md](plugins/ced-explain/references/usage.md) | 呼び方、入力の種類、オプション、注意 |
| [faq.md](plugins/ced-explain/references/faq.md) | よくある質問 |

## 何ができるか

```
入力（URL・PDF・動画など）
      ↓  ced-explain に「解説して」と頼む
出力（今いるフォルダの直下に作る。例：./261118_claude-code-plugin-guide/）
  ├── README.md／01_source.md／02_explanation_memo.md／11_question_and_answer.md／12_LLM_prompts_as_guide.md
  │                        解説メモ 5 つ（直下に置く）
  ├── docs/
  │   ├── <名前>-slides.md     解説スライド（編集用）
  │   └── <名前>-slides.html   解説スライド（ブラウザで開く）
  └── .work/               変換した Markdown などの中間ファイル（使わなくてよい）
```

フォルダ名は `YYMMDD_<名前>` です（日付は、YouTube・Web は公開日、PDF・Office は作成日。取れないときは実行した日。`<名前>` は英小文字・数字・`-` で、40 文字以内）。候補は 3 つから、最初の質問で選びます。同じ資料をもう一度実行すると、前のフォルダが候補の先頭に出て、続きから処理します。Web・YouTube は、今いるフォルダの `01_sources/` に取得してから名前を決めます。引数なしで実行したときは、解説済みの取得物を飛ばします。`<名前>`（スライドの名前）は日付を除いた部分です。終わりの報告に、作ったファイルのパスが出ます。入力を 2 件以上まとめて渡したときは、`YYMMDD_<名前>/` の中に `00_index.md`（一覧）と、入力ごとのフォルダ（1 件のときと同じ形）ができます。

| 出力 | 中身 |
|---|---|
| `01_source.md` | 入力を Markdown にしたもの（元の本文は変えない） |
| `02_explanation_memo.md` | 解説メモ（内容の整理と解説） |
| `11_question_and_answer.md` | 内容を確かめる FAQ（よくある質問と答え） |
| `12_LLM_prompts_as_guide.md` | 続きを AI に聞くためのプロンプト（質問の雛形）集 |
| `README.md` | 上の 4 つの案内 |
| スライド（`.md`・`.html`） | ブラウザで開けるスライド。`.md` は編集用 |

## 入力の種類

| 入力 | 例 | 作り方 |
|---|---|---|
| URL | `https://example.com/article` | Web ページを Markdown にする |
| PDF | `report.pdf` | 表と図を保って Markdown にする |
| Word・Excel・PowerPoint | `.docx`・`.xlsx`・`.pptx` | Markdown にする（旧形式の `.doc`・`.xls`・`.ppt` は LibreOffice が必要） |
| HTML | `page.html` | 本文を取り出して Markdown にする |
| YouTube | `https://www.youtube.com/watch?v=…` | 字幕（自動生成を含む）から作る |
| テキスト | `.txt`・`.csv`・字幕 `.vtt`・`.srt` など | Markdown に包む（字幕は時刻つきの本文にする） |
| コード | `.py`・`.js`・`.json` など | 言語名つきのコードブロックに包む |
| フォルダ | `./01_source/` | 中のファイルを 1 件ずつ処理する（秘密情報・隠しファイル・管理用のフォルダは読まない） |
| ZIP | `materials.zip` | 安全を確かめてから展開し、中のファイルを 1 件ずつ処理する |

入力が 2 件以上のときは、出力先に一覧（`00_index.md`）と、入力ごとのフォルダができます。上限（既定 5 件）を超えるときは、全件か先頭の上限までかを聞かれます（`--max-files` で変えられます）。質問を出さない実行（3 つの指定をすべて渡す）で上限を超えるときは、何も作らずに止まります。

## 必要なもの

| もの | 用途 | 必須か |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | このプラグインの実行 | 必須 |
| [uv](https://docs.astral.sh/uv/) | スキルの Python スクリプトの実行 | 必須 |
| Node.js（`npx` が使える版） | スライドの文法の検査（lint）と HTML の作成に使う `mdss-convert` を、`npx` が自動で取ってくる | スライドを作るときに必要 |
| Playwright | 作ったスライドを撮影して、見た目を確かめる | 任意（無ければ撮影を飛ばす） |

`uv` と Node.js は、それぞれの公式の手順で入れてください。`mdss-convert` は、自分で入れなくても `npx` が取ってきます。使えないときは、簡易な作り方に切り替わります。

## インストール

Claude Code を開き、次の 2 行を順に入力します（`/plugin` で始まる行は、Claude Code の入力欄に打つコマンドです）。

- カタログの登録
```
/plugin marketplace add sgtao/ced-skills
```

- プラグインのインストール
```
/plugin install ced-skills@ced-skills
```

- 1 行目：このリポジトリ（GitHub の `sgtao/ced-skills`）を、プラグインの配布元（marketplace）として登録する
- 2 行目：その中の `ced-skills` プラグインを入れる

入ったかどうかは、「何ができますか？」と聞いて `ced-explain` が答えれば確認できます（`/ced-skills:ced-explain` と入力して候補に出ても確認できます）。候補に出ないときは、`/plugin` で `ced-skills` が入っているか（有効か）を見て、それでも出なければ Claude Code を開き直してください。

手元にクローンしたフォルダから入れるときは、1 行目の `sgtao/ced-skills` を、そのフォルダのパスに替えてください。

### ツールごとの入れ方（Claude Code 以外）

入れ方は、ツールごとに違います。**5 つのスキル（入口の `ced-explain` と、`ced-url-to-md` など 4 つの子スキル）は、どのツールにも同じものが入ります。** 違うのは、入れる方法と、呼び方だけです。

- Claude Code：プラグインで入れ、話しかけるか `/ced-skills:ced-explain` で呼ぶ
- そのほかのツール：`install.sh` などで入れ、呼び方は対応ツールの表を見る（`$ced-explain`・`/ced-explain`）
- Claude.ai・Claude Desktop：スキルごとの ZIP（`install.sh --zip`）をアップロードする（下の「ZIP で入れる」）

「確認の状態」の読み方：**公式の文書で確認** は、コマンドの書き方を、そのツールの公式の文書で読んだ状態です（確認日 2026-11-19）。ced-skills そのものを、そのツールの実機で動かして確かめた、という意味ではありません。実機で動かしたものは、まだありません（対応ツールの表の「実機で確認済み」を見てください）。

| ツール | 入れ方（おすすめ） | 入るもの | 確認の状態 |
|---|---|---|---|
| Claude Code | プラグイン（上の 2 行） | 5 スキル | 検査済み（`plugin validate`・一時の設定での認識） |
| Copilot CLI | マーケットプレイス（下） | 5 スキル | コマンドは公式の文書で確認。ced-skills では未検証 |
| Gemini CLI | `gemini skills install`（下） | 5 スキル（`--path plugins`） | コマンドは公式の文書で確認。ced-skills では未検証 |
| Codex | `install.sh --target agents` | 5 スキル | 配置を検査済み。実機は未検証 |
| Antigravity | `install.sh --target antigravity` | 5 スキル | 配置と再読み込みの方法は公式の文書で確認。実機は未検証 |

**Copilot CLI**（マーケットプレイスから入れる）

```
copilot plugin marketplace add sgtao/ced-skills
copilot plugin install ced-skills@ced-skills
```

Copilot CLI は、マーケットプレイスの設定を `.claude-plugin/marketplace.json` からも読みます（公式の文書）。プラグインのスキルが Copilot で読まれるかは、実機で確かめていません（未検証）。読まれないときは、次のコマンドで直接入れます（入れた後は、新しいセッションを開きます）。

```bash
bash scripts/install.sh --target copilot --scope user
```

**Gemini CLI**（Git のリポジトリから入れる）

```
gemini skills install https://github.com/sgtao/ced-skills.git --path plugins
```

5 スキルが入ります。`--scope workspace` を付けると、今のプロジェクトだけに入ります。入れた後は、新しいセッションを開くか、`/skills reload` を入力します。クローンしたフォルダから入れるときは `bash scripts/install.sh --target agents --scope user` でも同じ場所（`~/.agents/skills`）に入ります。

**Codex**

```bash
bash scripts/install.sh --target agents --scope user
```

`~/.agents/skills` に入ります。Codex には `codex plugin marketplace add` というコマンドがありますが、ced-skills の `.claude-plugin/` の形式を、Codex の CLI が読むかどうかは、公式の文書から読み取れませんでした（未確認）。そのため、`install.sh` をおすすめします。表示されないときは、Codex を再起動します。呼び方は `$ced-explain` です。

**Antigravity**

```bash
bash scripts/install.sh --target antigravity --scope user
```

`~/.gemini/config/skills` に入ります（プロジェクトだけなら `--scope project` で `.agents/skills`）。入れた後は、`/skills reload` を入力します。`agy plugin install https://github.com/sgtao/ced-skills` は、リポジトリの直下に `plugin.json` がある場合の方法で、このリポジトリのプラグインは `plugins/` の下にあるため、この方法では入りません。

### プラグインを使わずに入れる（上級者向け）

プラグインが使えない環境では、スキルのフォルダへ直接コピーできます。

```bash
git clone https://github.com/sgtao/ced-skills.git
cd ced-skills
bash scripts/install.sh --scope user    # 既定は --target claude（~/.claude/skills へ入れる）
```

ツールごとの配置先は、`--target` で選びます（`bash scripts/install.sh --list-targets` で一覧）。

| `--target` | `--scope user` | `--scope project`（`--project-dir` の下） |
|---|---|---|
| `claude`（既定） | `~/.claude/skills` | `.claude/skills` |
| `agents`（別名 `codex`・`gemini`） | `~/.agents/skills` | `.agents/skills` |
| `copilot` | `~/.copilot/skills` | `.github/skills` |
| `antigravity` | `~/.gemini/config/skills` | `.agents/skills` |
| `all` | Claude・agents・antigravity の 3 か所（同じ場所は 1 回だけ） | `.claude/skills`・`.agents/skills` |

その他の指定：

```bash
bash scripts/install.sh --target all --scope project --project-dir <dir>   # 複数のツールへ、プロジェクトの下に入れる
bash scripts/install.sh --dir <フォルダ>                                  # 任意の配置先へ（単一の --target と使う。all とは使えない）
bash scripts/install.sh --scope user --dry-run                            # 何も書かず、行う操作だけ表示
bash scripts/install.sh --scope user -y                                   # 確認の問いを省く
bash scripts/install.sh --target copilot --scope user --uninstall         # ced- の 5 つだけ外す
```

プロジェクトの `.claude/skills` と `.agents/skills` の両方に入れると、Copilot CLI が両方を読むので、警告が出ます（どちらか一方にしてください）。

この方法でも、プラグインと同じ 5 つのスキルが入ります。`ced-explain` に話しかけて使います（例文は [docs/instructions.md](docs/instructions.md)）。

### ZIP で入れる（Claude.ai・Claude Desktop）

Claude.ai や Claude Desktop の「スキルをアップロード」には、スキルごとの ZIP を使います。`install.sh --zip` が、5 つのスキルの ZIP を作ります。

```bash
bash scripts/install.sh --zip                          # dist/ に ced-explain.zip など 5 つを作る
bash scripts/install.sh --zip --out ~/Downloads/ced    # 作る場所を指定する
bash scripts/install.sh --zip --dry-run                # 何も書かず、作る ZIP の名前だけ表示
```

- ZIP の直下は、スキルのフォルダ 1 つだけです（`ced-explain/SKILL.md` など）。`__pycache__`・`.pyc`・`.DS_Store` は入れません。
- `ced-explain` は子スキルを呼ぶので、**5 つとも**アップロードしてください。
- `--zip` は、スキルのフォルダへの配置（`--target`・`--scope`・`--dir`・`--uninstall`）とは併用できません。
- ZIP の中身はテストで確かめていますが、Claude.ai・Claude Desktop の実機では確かめていません（未検証）。スクリプトを動かす環境（Python・`uv`・Node.js・通信）がそちらにあるかにも依存します。

## 使い方

### 1. まず 1 回、動かしてみる

```
この URL を解説して： https://example.com/article
```

（Claude Code では `/ced-skills:ced-explain https://example.com/article` でも呼べます。）

`https://example.com/article` の部分は、解説したい URL か、手元のファイルのパス（例：`./report.pdf`。Claude Code を開いたフォルダが基準）に替えます。YouTube の URL も使えます。

1 件で数分かかり、Claude の利用枠（API なら費用）を使います。記録した例では、HTML の記事 1 件で約 4.5 分、約 50 ターンでした。

すると、足りない情報だけが、**最初にまとめて**聞かれます。

| 聞かれること | 既定の答え |
|---|---|
| フォルダ名 | 候補の 1 つ目（`YYMMDD_<名前>`） |
| スライドの枚数 | 6 枚 |
| 読み手 | 初めて読む人 |
| 入力の確認（未完了が 2 件以上、または参照元が 2 つあるとき） | 全件（上限の 5 件を超えるときは先頭 5 件だけ） |

答えると、変換 → 解説メモ → スライドの順に進み、最後に作ったファイルのパスが報告されます。

出力先に、前回の解説メモのフォルダが残っているときは、「続きから／別の名前で／やめる」のどれにするかを追加で聞かれます（上書きはされません）。

### 2. 質問を出さずに一気に動かす

答えを最初から渡すと、質問は出ません。

```
/ced-skills:ced-explain ./report.pdf --name report-guide --slides 8 --audience 実務で使う人
```

| 指定 | 意味 |
|---|---|
| `--name <フォルダ名>` | 出力のフォルダ名（`YYMMDD_` を除いた名前。例：`report-guide`） |
| `--out <親フォルダ>` | フォルダを作る場所（既定は今いるフォルダ） |
| `--slides <枚数>` | スライドの枚数 |
| `--audience <読み手>` | 読み手の想定（例：`初めて読む人`／`実務で使う人`／`専門家`） |

貼り付け用の例は [docs/instructions.md](docs/instructions.md) にあります。

### 3. 使うときの注意

- YouTube 動画は、字幕（日本語・英語。自動生成を含む）から解説を作ります。字幕が無い動画では、字幕が取れなかった理由が報告されます。その場合は、別の動画に差し替えて、もう一度実行してください。
- 作業用の中間ファイルは `.work/` にまとまっています。解説メモの 5 つとスライドだけを使えば足ります。
- 入力を Markdown にできなかったときは、理由を報告して止まります。
- スライドの `.md` や `.html` は、同じ名前のものがあると上書きされることがあります。残したいものは、先に別のフォルダへ移してください。

---

# 開発者向け

ここから先は、このリポジトリを直したり、テストしたりする人向けの説明です。使うだけなら読まなくて構いません。

## ファイル構成

```
ced-skills/
├── .claude-plugin/marketplace.json     リポジトリ自体を marketplace にする（プラグインの置き場は ./plugins）
├── plugins/                            プラグイン ced-skills の根（.claude-plugin/plugin.json がここにある）
│   ├── .claude-plugin/plugin.json
│   ├── ced-explain/                    入口のスキル（SKILL.md と、案内の文書 references/）
│   └── ced-url-to-md/  ced-pdf-to-md-ja/  ced-craft-explanation-docs/  ced-websearch-slide-ja/
├── CHANGELOG.md                        変更履歴（版ごとの追加・変更・修正と、未検証のこと）
├── docs/instructions.md                総合インストラクションの例（貼り付け用）
├── scripts/install.sh                  スキルを、ツールごとの skills フォルダへ直接入れる・外す
├── pyproject.toml・uv.lock              開発用の依存（pytest ほか。配布物には入らない）
└── tests/                              合格条件の検査
    ├── source/11・source/12            元のリポジトリから移したテスト（フォルダごとに別プロセスで走らせる）
    ├── run_all.sh                      全テストを走らせる
    └── check_standalone.sh             元の資料フォルダを置かない場所で、全テストが通ることを確かめる
```

## 既存の同名スキルを外す（重なりを避けるとき）

元の名前のスキル（`url-to-md`・`pdf-to-md-ja`・`craft-explanation-docs`・`websearch-slide-ja`）が `~/.claude/skills` に入っていると、同じ言葉に両方が反応します。`ced-` の接頭辞で名前は区別されますが、起動の言葉は同じです。

- 手で `~/.claude/skills/<名前>` のフォルダを消す

このリポジトリの `install.sh --uninstall` が消すのは `ced-` の 5 つだけで、元の名前のスキルには触りません。

## 開発の仕方

このリポジトリが、スキルの唯一の正です。直すときは `plugins/ced-*/` を直接直します。元のリポジトリ（11・12・13）の中身は、ここに移しました。以後の変更はこのリポジトリで行います。

- **直す場所**：`plugins/ced-*/`（スキル）、`plugins/ced-explain/SKILL.md`（入口。仕分けと一括の手順）と `plugins/ced-explain/references/`（「何ができますか？」の答えの正本。README と食い違わないように直す）
- **テストの走らせ方**：`bash tests/run_all.sh`。元のテスト（`tests/source/11`・`tests/source/12`）は、フォルダごとに別プロセスで走る（同じ名前のモジュールを使うため）。依存は `pyproject.toml`・`uv.lock`（`uv` で実行。配布物には入らない）
- **単独の確かめ**：`bash tests/check_standalone.sh` は、元の資料フォルダを置かない一時フォルダに、コミット済みの内容をクローンして全テストを走らせる。配布される形だけで通ることを確かめるとき使う（コミット前は `--worktree` で作業ツリーを確かめる）
- **版の上げ方**：`plugins/.claude-plugin/plugin.json`・`.claude-plugin/marketplace.json`・`CHANGELOG.md`・タグを同じ版にそろえる（`python3 tests/check_readme.py --only changelog` で確かめる）
- **来歴**：0.0.2 までは元のリポジトリ（11・12・13）から複製していた。移した経緯は `CHANGELOG.md` に書く

## テスト

| 確かめること | コマンド |
|---|---|
| プラグインの検査（validate、警告 0） | `bash tests/check_plugin.sh` |
| 一時の設定で入れて、5 つのスキルが認識される | `bash tests/test_plugin_install.sh` |
| 全テスト（元のテストを含む） | `bash tests/run_all.sh` |
| 元の資料フォルダを置かない場所で全テストが通る | `bash tests/check_standalone.sh` |
| install.sh（4 ツールと all、2 つのスコープ、--uninstall、--dry-run、ced-explain の配置、--zip） | `python3 tests/test_install.py` |
| YouTube の字幕の選択（地域付きの言語コード en-US を含む） | `python3 tests/test_caption_track.py` |
| explain の質問・出力の形・入力の決め方（静的検査。`--stream` で E2E の記録も見る） | `python3 tests/check_explain.py` と `python3 tests/test_check_explain.py` |
| 5 スキルの形（name・description）と、ced-explain にツール固有の語が無い | `python3 tests/check_portable.py` |
| ced-explain が入口になっている（仕分け・references・子スキルの説明文・README） | `uv run --python 3.12 pytest tests/test_ced_explain_skill.py` |
| README に、古い字幕の注意が無く、入力の種類・対応表・構成が載っている | `python3 tests/check_readme.py` |
| 出力の形（見本 2 つが合格、不合格の見本 3 つが不合格） | `python3 tests/test_check_output_layout.py` |
| 実際の出力の形 | `python3 tests/check_output_layout.py <出力フォルダ>` |
| E2E の検査（解説メモ・スライド・lint・形。2 件以上の出力は子のフォルダごと） | `python3 tests/e2e_check.py <出力フォルダ>` |
| E2E の集計（1 件・2 件以上・子の不合格・lint の warn） | `uv run --python 3.12 pytest tests/test_e2e_check.py` |
| 解説メモの検査 C-1〜C-12（`--out-dir` を含む） | `uv run --python 3.12 pytest tests/source/12/test_check_docs.py` |

入力の前処理（`collect_sources.py`）の検査は `tests/source/11/test_collect_sources.py` にあります。E2E は `claude -p` を使う有料の処理です。記録は `tests/e2e-record/` にあります。

## 対応ツール

| ツール | 呼び方 | ユーザー単位の配置先（`--target`） | 配置を検査済み | 実機で確認済み |
|---|---|---|---|---|
| Claude Code | 話しかける、または `/ced-skills:ced-explain` | `~/.claude/skills`（プラグインで入れる） | ✓（プラグインの検査と `install.sh` のテスト） | 未検証（v0.0.3 の H2〜H5 で確かめる） |
| Codex | `$ced-explain` | `~/.agents/skills`（`--target agents`） | ✓（`install.sh` のテスト） | 未検証（H6） |
| Copilot CLI | `/ced-explain`（`/skills reload` のあと） | `~/.copilot/skills`（`--target copilot`） | ✓（`install.sh` のテスト） | 未検証（H6） |
| Gemini CLI | 説明文の依頼で選ばれる（新しいセッションか `/skills reload` のあと） | `~/.agents/skills`（`--target agents`） | ✓（`install.sh` のテスト） | 未検証（H6） |
| Antigravity | `/ced-explain`（`/skills reload` のあと） | `~/.gemini/config/skills`（`--target antigravity`） | ✓（`install.sh` のテスト） | 未検証（H6） |

- `ced-explain` は、どのツールにも同じ SKILL.md が入ります（v0.1.0 でコマンドをやめ、スキルにしました。生成物はありません）。
- Codex は、既定でネットワークが無効です。URL や YouTube を取る場合は、設定が要る見込みです。

## 対応と制限

- 対応ツールは下の表のとおりです。Claude.ai・Claude Desktop 用には、スキルごとの ZIP（`install.sh --zip`）を作れます（実機は未検証）。
- 「配置を検査済み」は、一時の場所に入れて、配置先と中身をテストで確かめた状態です。「実機で確認済み」は、そのツールの画面で実際に認識されたことを確かめた状態です。確かめていないものは「未検証」と書いています。
- スクリプトは `uv run` で動きます（標準の `python3` が 3.10 より古いときも動くように）。
- スライドの撮影（Playwright）と lint（`mdss-convert`）は、Node.js が入っていることを前提にします（`mdss-convert` は `npx` で取得）。
- `tests/e2e-record/` の記録は、構成を変える前（`plugins/ced-skills` を指す時点）のものです。

## ライセンス

このリポジトリは MIT（`LICENSE`）です。複製したスキルの元のライセンスは、元のリポジトリごとに違い、`ced-url-to-md` の元のリポジトリには LICENSE ファイルがありません。再配布するときは、複製したスキルの扱いを確かめてください。
