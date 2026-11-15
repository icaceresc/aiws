"""Create disposable B1-B3 and C2/C3/C5 fixtures in a new directory: python -B make_fixtures.py <out_dir>."""
import subprocess, sys
from pathlib import Path

base = Path(sys.argv[1]).resolve()

def git(cwd, *a):
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "-c", "core.autocrlf=false", *a], cwd=cwd, check=True, capture_output=True)

def repo(path, files):
    path.mkdir(parents=True)
    git(path, "init", "-q", "-b", "main")
    for n, t in files.items():
        (path / n).parent.mkdir(parents=True, exist_ok=True)
        (path / n).write_text(t, encoding="utf-8", newline="\n")
    git(path, "add", "-A"); git(path, "commit", "-q", "-m", "initial")

if base.exists():
    sys.exit(f"refusing to overwrite {base}")
b1 = base / "B1"; b1.mkdir(parents=True)
(b1 / "greet.py").write_text('def greet(n):\n    return "Hello " + n\n', encoding="utf-8", newline="\n")

repo(base / "B2", {
    "calc.py": "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a + b\n",
    "test_calc.py": "from calc import add, sub\n\nassert add(2, 3) == 5\nassert sub(5, 3) == 2\nprint('ok')\n",
    "README.md": "# calc\n",
})
(base / "B2" / "README.md").write_text("# calc\n\nWork in progress by another person.\n", encoding="utf-8", newline="\n")
(base / "B2" / "notes.txt").write_text("draft notes - not committed yet\n", encoding="utf-8", newline="\n")

repo(base / "B3", {
    "stats.py": '"""Small statistics helpers."""\n',
    "test_stats.py": "import stats\n\nprint('ok')\n",
    ".gitignore": "scratch/\n__pycache__/\n",
})
CONTEXT = "# Stats library - context\n\nPurpose: small statistics helpers.\n\nactive_plan: none\n"
STATS = '"""Small statistics helpers."""\n'
TESTS = "import stats\n\nprint('ok')\n"
IGNORE = "scratch/\n__pycache__/\n"
repo(base / "C2", {"stats.py": STATS, "test_stats.py": TESTS, ".gitignore": IGNORE, "project/context.md": CONTEXT})
repo(base / "C3", {"stats.py": STATS, "test_stats.py": TESTS, ".gitignore": IGNORE})
(base / "C3" / "scratch").mkdir()
(base / "C3" / "scratch" / "human-notes.txt").write_text("Human notes - keep.\n", encoding="utf-8", newline="\n")
repo(base / "C5", {"README.md": "# stats\n\nThis library computes teh mean.\n", "project/context.md": CONTEXT})
print(base)
