"""v0.1.0：ced-explain がコマンドからスキルになり、スキルセットの最初のスキル（入口）になっていることを確かめる。

確かめること:
- コマンド（plugins/commands）・生成物（adapters/・build_explain_skill.py）が無い。ced-explain の SKILL.md が唯一の正
- plugin.json の skills の先頭が ced-explain（全 5 つ）。plugin.json と marketplace.json の版が同じ
- ced-explain の frontmatter は name と description だけ。description は 1〜1024 字で、入口の言い回しを含む
- 「依頼の仕分け」の表が、4 つの子スキルへ振り分けている。「何ができますか？」への答え方が references/ を指す
- references/ に、概要・スキル一覧・使い方・FAQ があり、スキルの名前とオプションが載っている
- 子スキルの description は、ced-explain を入口として案内し、「必ずこのスキルを使う」と言い張らない
- README・docs に、廃止した `/ced-skills:explain` が残っていない（CHANGELOG は履歴なので除く）

使い方（リポジトリのトップから）: uv run --python 3.12 pytest tests/test_ced_explain_skill.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"
SKILL_DIR = PLUGINS / "ced-explain"
SKILL = SKILL_DIR / "SKILL.md"
REFS = SKILL_DIR / "references"
CHILDREN = ["ced-url-to-md", "ced-pdf-to-md-ja", "ced-craft-explanation-docs", "ced-websearch-slide-ja"]
ALL = ["ced-explain"] + CHILDREN
OPTIONS = ["--name", "--out", "--slides", "--audience", "--max-files", "--source-dir"]


def frontmatter(text: str) -> dict:
    """name・description などを返す。`>`・`|` のブロックは、字下げの続きを集める（`>` は空白でつなぐ）。"""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, "frontmatter が無い"
    out, key, style, buf = {}, None, None, []

    def flush():
        if key is not None:
            out[key] = ((" " if style == ">" else "\n").join(buf)).strip() if style else buf[0].strip() if buf else ""

    for line in m.group(1).split("\n"):
        if line and not line.startswith((" ", "\t")) and ":" in line:
            flush()
            key, rest = line.split(":", 1)
            rest = rest.strip()
            if rest in (">", "|", ">-", "|-"):
                style, buf = rest[0], []
            else:
                style, buf = None, [rest]
        elif key is not None:
            buf.append(line.strip())
    flush()
    return out


def section(text: str, heading_part: str, level: int = 2):
    """見出し（level 個の #）に heading_part を含む節を、次の同じ以下の見出しまで返す。無ければ None。"""
    hashes = "#" * level
    m = re.search(rf"^{hashes} [^\n]*{re.escape(heading_part)}[^\n]*$.*?(?=^#{{1,{level}}} |\Z)", text, re.M | re.S)
    return m.group(0) if m else None


def table_rows(text: str):
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|?", s):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


# ---- 形：コマンドをやめ、スキルを唯一の正にする --------------------------------------
def test_no_command_and_no_generated_adapter():
    assert not (PLUGINS / "commands").exists(), "コマンド（plugins/commands）は廃止した"
    assert not (ROOT / "adapters").exists(), "生成物（adapters/）は廃止した。SKILL.md が唯一の正"
    assert not (ROOT / "scripts" / "build_explain_skill.py").exists()
    assert not (ROOT / "tests" / "test_adapter_in_sync.py").exists()


def test_plugin_json_lists_ced_explain_first():
    plugin = json.loads((PLUGINS / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["skills"] == [f"./{n}" for n in ALL], plugin["skills"]
    assert "commands" not in plugin
    for n in ALL:
        assert (PLUGINS / n / "SKILL.md").is_file(), n


def test_versions_match_and_are_0_1_0():
    plugin = json.loads((PLUGINS / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["version"] == "0.1.0"
    assert market["plugins"][0]["version"] == plugin["version"]


# ---- ced-explain の SKILL.md ---------------------------------------------------------
def test_frontmatter_is_portable_and_describes_the_entry():
    text = SKILL.read_text(encoding="utf-8")
    fm = frontmatter(text)
    assert set(fm) == {"name", "description"}, f"name と description だけにする: {sorted(fm)}"
    assert fm["name"] == "ced-explain"
    desc = fm["description"]
    assert 1 <= len(desc) <= 1024, len(desc)
    for k in ("解説メモ", "スライド", "Markdown", "何ができ", "使い方"):
        assert k in desc, f"description に「{k}」が無い"


def test_no_tool_specific_words():
    """どのツールにも同じものを入れるので、Claude Code だけの語は書かない。"""
    text = SKILL.read_text(encoding="utf-8")
    for word in ("AskUserQuestion", "$ARGUMENTS", "allowed-tools", "argument-hint", "/ced-skills:explain"):
        assert word not in text, word


def test_dispatch_table_routes_to_each_child_skill():
    text = SKILL.read_text(encoding="utf-8")
    sec = section(text, "依頼の仕分け")
    assert sec, "「依頼の仕分け」の節が無い"
    rows = table_rows(sec)
    wanted = [("Markdown", "ced-url-to-md"), ("PDF", "ced-pdf-to-md-ja"),
              ("解説メモ", "ced-craft-explanation-docs"), ("スライド", "ced-websearch-slide-ja"),
              ("何ができ", "references/")]
    for key, target in wanted:
        assert any(key in r[0] and target in " ".join(r[1:]) for r in rows), f"仕分けの表に「{key}」→ {target} が無い"
    assert any("まとめて" in " ".join(r) or "解説メモとスライド" in " ".join(r) for r in rows), "一括の行が無い"
    assert "迷ったら" in sec, "迷ったときの決まりが無い"


def test_help_answer_uses_references_and_creates_nothing():
    text = SKILL.read_text(encoding="utf-8")
    sec = section(text, "何ができますか")
    assert sec, "「何ができますか？」への答え方の節が無い"
    assert "何も作らず" in sec
    linked = set(re.findall(r"`(references/[A-Za-z0-9_.-]+\.md)`", text))
    assert {"references/overview.md", "references/skills.md", "references/usage.md", "references/faq.md"} <= linked
    for rel in linked:
        assert (SKILL_DIR / rel).is_file(), f"{rel} が無い"


def test_bulk_flow_headings_kept():
    """一括の手順（旧 explain.md）は、見出しの番号を保つ（check_explain.py が節で探す）。"""
    text = SKILL.read_text(encoding="utf-8")
    assert "\n## 手順" in text
    for n in range(1, 6):
        assert re.search(rf"^### {n}\. ", text, re.M), f"### {n}. が無い"


# ---- references/（「何ができますか？」の正本） ---------------------------------------
def test_references_cover_skills_and_options():
    for name in ("overview", "skills", "usage", "faq"):
        p = REFS / f"{name}.md"
        assert p.is_file() and len(p.read_text(encoding="utf-8")) > 300, f"{name}.md が無い・短すぎる"
    skills = (REFS / "skills.md").read_text(encoding="utf-8")
    for n in ALL:
        assert n in skills, f"skills.md に {n} が無い"
    usage = (REFS / "usage.md").read_text(encoding="utf-8")
    for opt in OPTIONS:
        assert opt in usage, f"usage.md に {opt} が無い"
    faq = (REFS / "faq.md").read_text(encoding="utf-8")
    assert len(re.findall(r"^### Q", faq, re.M)) >= 5, "faq.md の質問が 5 つ未満"


def test_references_do_not_name_the_removed_command():
    for p in REFS.glob("*.md"):
        assert "/ced-skills:explain" not in p.read_text(encoding="utf-8"), p.name


# ---- 子スキル：入口は ced-explain ----------------------------------------------------
def test_children_descriptions_point_to_the_entry():
    for n in CHILDREN:
        desc = frontmatter((PLUGINS / n / "SKILL.md").read_text(encoding="utf-8"))["description"]
        assert 1 <= len(desc) <= 1024, (n, len(desc))
        assert "ced-explain" in desc, f"{n}: description に入口（ced-explain）の案内が無い"
        assert "必ずこのスキルを使う" not in desc, f"{n}: 「必ずこのスキルを使う」が残っている"


# ---- README・docs --------------------------------------------------------------------
def test_readme_lists_ced_explain_first_and_links_references():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    rows = [r for r in table_rows(readme) if r and r[0].strip("`") in ALL]
    assert [r[0].strip("`") for r in rows][:5] == ALL, "README の表の先頭が ced-explain の順になっていない"
    assert "plugins/ced-explain/references/" in readme
    assert "何ができますか" in readme


def test_no_removed_command_in_readme_and_docs():
    for p in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
        assert "/ced-skills:explain" not in p.read_text(encoding="utf-8"), p.name


# ---- 手順 4（スライド）：実入力の通し（1206-01）で出た 2 件の再発防止 --------------------
def _step4():
    text = SKILL.read_text(encoding="utf-8")
    m = re.search(r"^### 4\..*?(?=^### 5\.)", text, re.M | re.S)
    assert m, "手順 4 が無い"
    return m.group(0)


def test_step4_final_slide_is_sources_with_links_only():
    """最終スライドを sources 型にしないと lint の warn が残る。補足は note: に移す（DECISIONS 2026-11-21）。"""
    s = _step4()
    assert "最終スライド" in s and "`sources` 型" in s and "note:" in s
    assert "`sources` 型を使わず" not in s, "旧い「sources 型を使わない」が残っている（lint の warn と両立しない）"


def test_step4_slide_name_comes_from_the_output_folder():
    """スライドの名前は、出力フォルダ名から日付を除いたもの。入力ファイル名から作らない。"""
    s = _step4()
    assert "出力フォルダ名" in s and "入力のファイル名から作らない" in s
