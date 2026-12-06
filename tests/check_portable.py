#!/usr/bin/env python3
"""合格条件 9：5 つのスキル（ced-explain と 4 つの子スキル）が、どのツールにも入れられる形かを確かめる。標準ライブラリのみ。

確かめること:
- 5 スキルの name が、フォルダ名と一致する
- description が 1〜1024 字（`>`・`|` のブロックは、続きの行をつないで数える）
- ced-explain の frontmatter が name と description だけで、ツール固有の語
  （AskUserQuestion・$ARGUMENTS・allowed-tools・argument-hint・/ced-skills:）が本文に無い

使い方: python3 tests/check_portable.py     終了コード: 0＝合格、1＝不合格
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

SKILL_DIRS = ["ced-explain", "ced-url-to-md", "ced-pdf-to-md-ja", "ced-craft-explanation-docs", "ced-websearch-slide-ja"]
FORBIDDEN = ["AskUserQuestion", "$ARGUMENTS", "allowed-tools", "argument-hint", "/ced-skills:"]


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out, key, style, buf = {}, None, None, []

    def flush():
        if key is not None:
            out[key] = ((" " if style == ">" else "\n").join(buf)).strip() if style else (buf[0].strip() if buf else "")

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


def problems_for(skill_mds: dict) -> list[str]:
    out = []
    for name, text in skill_mds.items():
        fm = frontmatter(text)
        if fm.get("name") != name:
            out.append(f"{name}: name が フォルダ名と一致しない（{fm.get('name')!r}）")
        if not 1 <= len(fm.get("description", "")) <= 1024:
            out.append(f"{name}: description が 1〜1024 字でない（{len(fm.get('description', ''))} 字）")
    entry = skill_mds.get("ced-explain", "")
    extra = set(frontmatter(entry)) - {"name", "description"}
    if extra:
        out.append(f"ced-explain: frontmatter に name・description 以外がある（{sorted(extra)}）")
    for word in FORBIDDEN:
        n = entry.count(word)
        if n:
            out.append(f"ced-explain: 禁止した語句が {n} 件ある: {word}")
    return out


def main() -> int:
    skill_mds = {d: (REPO / "plugins" / d / "SKILL.md").read_text(encoding="utf-8") for d in SKILL_DIRS}
    problems = problems_for(skill_mds)
    print(f"{'FAIL' if problems else 'PASS'}  5 スキルの形の検査（条件 9）")
    for p in problems:
        print(f"      {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
