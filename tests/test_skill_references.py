import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIRS = sorted(p.parent for p in ROOT.glob("plugins/*/skills/*/SKILL.md"))
SKILLS_BY_NAME = {d.name: d for d in SKILL_DIRS}

# 「`git` スキルの `references/conflict.md`」のように、他のスキルを明示した参照は、そのスキルの
# references/ で解決する。それ以外の参照は、書かれているスキルの references/ で解決する。
MENTION = re.compile(
    r"(?:`(?P<skill>[A-Za-z0-9-]+)` スキルの )?`?references/(?P<file>[A-Za-z0-9_.-]+\.[A-Za-z]+)"
)


def source_files(skill_dir: Path) -> list[Path]:
    references = sorted((skill_dir / "references").glob("*"))
    return [skill_dir / "SKILL.md", *(f for f in references if f.is_file())]


def mentions(skill_dir: Path) -> list[tuple[Path, str, str]]:
    """(参照を書いたファイル, 参照先のスキル名, 参照先のファイル名) を返す。"""
    found = []
    for source in source_files(skill_dir):
        for match in MENTION.finditer(source.read_text(encoding="utf-8")):
            found.append((source, match["skill"] or skill_dir.name, match["file"]))
    return found


ALL_MENTIONS = [m for d in SKILL_DIRS for m in mentions(d)]


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_mentioned_references_exist(skill_dir: Path) -> None:
    missing = []
    for _source, owner, name in mentions(skill_dir):
        owner_dir = SKILLS_BY_NAME.get(owner)
        if owner_dir is None or not (owner_dir / "references" / name).is_file():
            missing.append(f"{owner}/references/{name}")

    assert not missing


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_every_reference_is_mentioned(skill_dir: Path) -> None:
    unmentioned = []
    for reference in sorted((skill_dir / "references").glob("*")):
        if not reference.is_file():
            continue
        # 自分自身からの参照は数えない。他のスキルからの参照は数える。
        if not any(
            owner == skill_dir.name and name == reference.name and source != reference
            for source, owner, name in ALL_MENTIONS
        ):
            unmentioned.append(reference.name)

    assert not unmentioned
