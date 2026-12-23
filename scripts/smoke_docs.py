"""Check relative links and run documented `abwise` bash examples."""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKIP_MARKER = "<!-- docs-test: skip -->"


def _slug(heading: str) -> str:
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def check_links() -> list[str]:
    errors: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"https?://|mailto:", target):
                continue
            file_part, _, anchor = target.partition("#")
            dest = (md.parent / file_part).resolve() if file_part else md
            if not dest.exists():
                errors.append(f"{md.relative_to(ROOT)}: {target} (missing file)")
            elif anchor and dest.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                if anchor not in {_slug(h) for h in headings}:
                    errors.append(f"{md.relative_to(ROOT)}: {target} (missing heading)")
    return errors


def check_commands(examples_dir: pathlib.Path) -> list[str]:
    commands: list[str] = []
    for md in sorted((ROOT / "abwise").glob("*.md")):
        text = md.read_text(encoding="utf-8")
        for m in re.finditer(r"```bash\n(.*?)```", text, re.S):
            before = text[: m.start()].rstrip().splitlines()
            if before and before[-1].strip() == SKIP_MARKER:
                continue
            joined = re.sub(r"\\\n\s*", " ", m.group(1))
            for line in joined.splitlines():
                line = line.strip()
                if line and not line.startswith("#") and re.search(r"(^|\|\s*)abwise\b", line):
                    commands.append(re.sub(r"\s+#.*$", "", line))
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        workdir = pathlib.Path(tmp)
        (workdir / "examples").symlink_to(examples_dir.resolve())
        for cmd in commands:
            res = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if res.returncode != 0:
                errors.append(f"$ {cmd}\n  exit {res.returncode}: {res.stderr.strip()[-300:]}")
    return errors


def main() -> int:
    link_errors = check_links()
    if link_errors:
        print("Broken links:\n" + "\n".join(link_errors), file=sys.stderr)
        return 1
    if len(sys.argv) > 1:
        cmd_errors = check_commands(pathlib.Path(sys.argv[1]))
        if cmd_errors:
            print("Failed commands:\n" + "\n\n".join(cmd_errors), file=sys.stderr)
            return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
