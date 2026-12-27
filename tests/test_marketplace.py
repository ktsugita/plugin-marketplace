import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# 公開リポジトリとして、持ち込まないものを探す対象。tests/ と .git は含めない。
PUBLIC_TEXT_ROOTS = [
    "plugins",
    ".claude-plugin",
    ".claude/skills",
    "docs",
]
TEXT_SUFFIXES = {".md", ".json", ".toml", ".yml", ".yaml", ".pkl", ".ps1", ".psd1", ".py"}

# 個人の環境に依存するパス。`<user>` のような置き換え用の記号は対象外にする。
PERSONAL_PATH = re.compile(r"[A-Za-z]:[/\x5c]Users[/\x5c](?!<)\w|/home/(?!<)\w|/Users/(?!<)\w")
OLD_REPOSITORY = "bnba-" + "infra"


def public_text_files() -> list[Path]:
    # .gitignore の対象は公開されないため、含めない(mise が作る .mise-skills.json など)。
    # まだ add していないファイルは、commit の前に気付けるように含める。
    # --exclude-standard は利用者ごとの除外設定も適用し、公開する文書を見落としうるため、使わない。
    output = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-per-directory=.gitignore"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout
    files: set[Path] = set()
    for name in filter(None, output.split("\0")):
        relative = Path(name)
        # ルート直下の文書(README.md、UPSTREAM.md など)は、すべて対象にする。
        is_root_document = len(relative.parts) == 1 and relative.suffix == ".md"
        is_public_text = relative.suffix in TEXT_SUFFIXES and any(
            relative.is_relative_to(root) for root in PUBLIC_TEXT_ROOTS
        )
        path = ROOT / relative
        if (is_root_document or is_public_text) and path.is_file():
            files.add(path)
    return sorted(files)


def load_plugins() -> list[dict[str, str]]:
    manifest_path = ROOT / ".claude-plugin" / "marketplace.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return manifest["plugins"]


def test_marketplace_plugins_match_plugin_directories() -> None:
    listed = {plugin["name"] for plugin in load_plugins()}
    directories = {p.name for p in (ROOT / "plugins").iterdir() if p.is_dir()}

    assert listed == directories


@pytest.mark.parametrize("plugin", load_plugins(), ids=lambda p: p["name"])
def test_marketplace_source_points_to_plugin_directory(plugin: dict[str, str]) -> None:
    assert plugin["source"] == f"./plugins/{plugin['name']}"
    assert (ROOT / plugin["source"]).is_dir()


@pytest.mark.parametrize("path", public_text_files(), ids=lambda p: p.relative_to(ROOT).as_posix())
def test_public_text_has_no_old_repository_or_personal_path(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")

    assert OLD_REPOSITORY not in text
    assert not PERSONAL_PATH.search(text)
