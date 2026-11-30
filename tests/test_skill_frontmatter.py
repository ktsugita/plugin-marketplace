from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL_FILES = sorted(ROOT.glob("plugins/*/skills/*/SKILL.md"))


def read_frontmatter(path: Path) -> object:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "---", "SKILL.md は --- で始める"
    end = lines.index("---", 1)
    return yaml.safe_load("\n".join(lines[1:end]))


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
