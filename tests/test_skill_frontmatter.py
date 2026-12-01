import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
# description は常に読み込まれるので、長さに上限を置く(2026-12 の最大は 196 字)。
MAX_DESCRIPTION_CHARS = 200
SKILL_FILES = sorted(ROOT.glob("plugins/*/skills/*/SKILL.md"))

# 上流のコピーは、このリポジトリでは直せないので、description の書き方の検査から外す。
_upstream = tomllib.loads((ROOT / "upstream.toml").read_text(encoding="utf-8"))
UPSTREAM_FILES = {(ROOT / source["dest"]).resolve() for source in _upstream["sources"]}
OWN_SKILL_FILES = [f for f in SKILL_FILES if f.resolve() not in UPSTREAM_FILES]


def read_frontmatter(path: Path) -> dict[str, object]:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "---", "SKILL.md は --- で始める"
    end = lines.index("---", 1)
    frontmatter = yaml.safe_load("\n".join(lines[1:end]))
    assert isinstance(frontmatter, dict)
    return frontmatter


def test_skill_files_exist() -> None:
    assert SKILL_FILES


# claude plugin validate は、YAML として不正な frontmatter(引用符なしの値をバッククォートで
# 始めるなど)を通す。YAML として読む別のツールでは、スキルを読み込めなくなる。
@pytest.mark.parametrize("path", SKILL_FILES, ids=lambda p: p.parent.name)
def test_frontmatter_is_valid_yaml(path: Path) -> None:
    frontmatter = read_frontmatter(path)

    assert isinstance(frontmatter, dict)
    assert frontmatter["name"] == path.parent.name
    assert isinstance(frontmatter["description"], str)
    assert frontmatter["description"].strip()


@pytest.mark.parametrize("path", OWN_SKILL_FILES, ids=lambda p: p.parent.name)
def test_description_is_short_and_uses_project_notation(path: Path) -> None:
    description = read_frontmatter(path)["description"]
    assert isinstance(description, str)

    assert len(description) <= MAX_DESCRIPTION_CHARS
    assert "(" not in description
    assert ")" not in description
    assert "使用する" not in description
