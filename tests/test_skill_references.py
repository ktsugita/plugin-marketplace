import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIRS = sorted(p.parent for p in ROOT.glob("plugins/*/skills/*/SKILL.md"))
REFERENCE_PATH = re.compile(r"references/([A-Za-z0-9_.-]+\.[A-Za-z]+)")


def skill_text(skill_dir: Path) -> str:
    """SKILL.md と references/ の全ファイルの本文を、つないで返す。"""
    files = [skill_dir / "SKILL.md", *sorted((skill_dir / "references").glob("*"))]
    return "\n".join(f.read_text(encoding="utf-8") for f in files if f.is_file())


def all_reference_names() -> set[str]:
    return {f.name for d in SKILL_DIRS for f in (d / "references").glob("*") if f.is_file()}


# 他のスキルの references/ を指す記述(例: github-pr から git の conflict.md)もあるので、
# 存在の確認は、どのスキルの references/ にあるかで行う。
@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_mentioned_references_exist(skill_dir: Path) -> None:
    mentioned = set(REFERENCE_PATH.findall(skill_text(skill_dir)))

    assert mentioned <= all_reference_names()


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_every_reference_is_mentioned(skill_dir: Path) -> None:
    references = {f.name for f in (skill_dir / "references").glob("*") if f.is_file()}
    mentioned = set(REFERENCE_PATH.findall(skill_text(skill_dir)))

    assert references <= mentioned
