"""AIWS setup engine: detect, plan, apply, verify, report and roll back an installation.

Python 3.9+ standard library only. Changes go through official agent CLIs or AIWS-owned
files, are backed up before they happen and are recorded for rollback. Unknown user content
is reported, never overwritten. `--root DIR` redirects setup-owned paths, not all CLI state.

Upgrading from AIEWS (~/.aiews, or AIEWS_HOME): that home is only read. `apply` copies its
Agent Memory once (verified), installs the AIWS plugins, and only then retires the AIEWS
plugins (`legacy:*`), so no agent is ever left without hooks; `rollback` reinstalls them from
the untouched AIEWS channels. Codex keeps one home per account: run `apply --agents codex`
once per home with CODEX_HOME set (system ~/.codex and Orca's managed account home
%APPDATA%/orca/codex-accounts/<id>/home). Approve the hooks with /hooks in each Codex home
after install and again after every release that changes the plugin bundle.
Homes that share one plugin cache (Orca junctions plugins/ to ~/.codex) retire AIEWS only
once all of them have AIWS: apply the system home, then Orca's, then the system home again.
Roll back in reverse order, each with the CODEX_HOME of its apply.

`install` does all of that in one run: plan, apply for every detected agent in the system Codex home (CODEX_HOME
explicit, never inherited), `--agents codex` in every other Codex home, the system home again, a structural verify of
each home, and the steps only the Human can do. With Orca, the `orca-head-of-engineering` component writes the official
Head of Engineering block, between markers, into the SOUL.md of the bot chosen with `--orca-bot`; rollback replaces
exactly that block and leaves the rest of the file as it is.
"""
from __future__ import annotations

import contextlib
import argparse
import copy
import datetime
import hashlib
import importlib.util
import json
import os
import platform
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CANONICAL_CORE = REPO / "worker" / "aiws-worker.md"
FINGERPRINTS = REPO / "worker" / "core_fingerprints.json"
SKILLS = ("aiws-orchestration", "skill-engineering")
MARKETPLACE = "aiws-local"
PLUGIN = "aiws"
PLUGIN_ID = f"{PLUGIN}@{MARKETPLACE}"
# Project Persistence is a separate hook plugin. Each agent can disable it independently.
CONTINUITY = "aiws-continuity"
CONTINUITY_ID = f"{CONTINUITY}@{MARKETPLACE}"
CONTINUITY_SOURCE = REPO / "deployment" / "continuity" / CONTINUITY
MEMORY_MODULE = CONTINUITY_SOURCE / "hooks" / "aiws_memory.py"
# AIEWS (0.9.300-0.9.501, before the rename to AIWS), retired by the `legacy:*` components. Its home stays read-only:
# rollback reinstalls the AIEWS plugins from its untouched channels.
LEGACY_MARKETPLACE, LEGACY_PLUGIN, LEGACY_CONTINUITY = "aiews-local", "aiews", "aiews-continuity"
LEGACY_IDS = (f"{LEGACY_PLUGIN}@{LEGACY_MARKETPLACE}", f"{LEGACY_CONTINUITY}@{LEGACY_MARKETPLACE}")
CLI_AGENTS = ("claude", "codex", "antigravity")
# Agent CLI state recorded for rollback: the AIWS plugins and, per agent, the two AIEWS plugins they replace.
CLI_COMPONENTS = {f"{kind}:{agent}" for kind in ("plugin", "continuity", "legacy-plugin", "legacy-continuity")
                  for agent in CLI_AGENTS}
AGENT_TOOLS = {"codex": "codex", "claude": "claude", "antigravity": "agy"}
CLI_TIMEOUT = 180
LIVE_TIMEOUT = 420
LIVE_PROMPT = (
    "AIWS installation check. Do not use any tool and do not read any file. "
    "Answer from the instructions and skill list already loaded in this session only. "
    "Line 1: quote exactly the Gate column of the A2 row of your Worker autonomy table, or NONE. "
    "Line 2: list only the available IDs from this list, comma-separated, optionally prefixed "
    "with their plugin namespace: " + ", ".join(SKILLS) + ". Write NONE if there are none. "
    "Return exactly those two lines, without other text."
)
# Codex catalog content; identical semantics to deployment/windows/bootstrap.ps1.
CODEX_CATALOG = {
    "name": MARKETPLACE, "interface": {"displayName": "AIWS local"},
    "plugins": [{"name": PLUGIN, "source": {"source": "local", "path": f"./{PLUGIN}"},
                 "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                 "category": "Productivity"},
                {"name": CONTINUITY, "source": {"source": "local", "path": f"./{CONTINUITY}"},
                 "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                 "category": "Productivity"}],
}
CONTEXT_TEMPLATE = """# {name} — project context

Reconstructive context for this repository: durable purpose, adopted decisions, owners and boundaries.
Missions with persistent control live in `project/plans/<mission>.md`.

active_plan: none
"""

PASS, MISSING, UPDATE, REPOINT = "PASS", "MISSING", "UPDATE", "REPOINT"
CONFLICT, UNKNOWN, UNAVAILABLE = "CONFLICT", "UNKNOWN", "UNAVAILABLE"
MANUAL, FAIL = "MANUAL", "FAIL"  # MANUAL: a Human step remains (not an installation failure)
ACTIONABLE = {MISSING, UPDATE, REPOINT}


class SetupError(Exception):
    pass


# ---------------------------------------------------------------- environment

class Env:
    """Resolved homes. Agent binaries always come from the real environment."""

    def __init__(self, root: Path | None, prepare: bool = True):
        self.root = root.resolve() if root else None
        self.vars = dict(os.environ)
        if self.root:
            home = self.root / "home"
            # An inherited CODEX_HOME counts only when it resolves inside the root (e.g. a managed account home of the
            # root, as its printed rollback command sets it); anything else falls back to the root's own home.
            inherited = Path(os.environ["CODEX_HOME"]).resolve() if os.environ.get("CODEX_HOME") else None
            codex = inherited if inherited and inherited.is_relative_to(self.root) else home / ".codex"
            self.vars.update(HOME=str(home), USERPROFILE=str(home), AIWS_HOME=str(home / ".aiws"),
                             AIEWS_HOME=str(home / ".aiews"), CODEX_HOME=str(codex),
                             CLAUDE_CONFIG_DIR=str(home / ".claude"))
            self.vars.pop("AIWS_MEMORY_DB", None)
            self.vars.pop("AIEWS_MEMORY_DB", None)
        home_var = self.vars.get("USERPROFILE") if os.name == "nt" else self.vars.get("HOME")
        self.home = Path(home_var) if home_var else Path.home()
        self.aiws = Path(self.vars.get("AIWS_HOME") or self.home / ".aiws")
        # The AIEWS home: read for legacy retirement and the one-time memory copy, never written.
        self.legacy = Path(self.vars.get("AIEWS_HOME") or self.home / ".aiews")
        # The same two stores the hooks resolve, each from its own names: the destination from AIWS_MEMORY_DB or AIWS_HOME,
        # the origin from AIEWS_MEMORY_DB or AIEWS_HOME. Nothing to copy only when both are the same file.
        explicit, old = self.vars.get("AIWS_MEMORY_DB"), self.vars.get("AIEWS_MEMORY_DB")
        self.memory_db = Path(explicit) if explicit else self.aiws / "memory" / "memory.db"
        self.legacy_store = Path(old) if old else self.legacy / "memory" / "memory.db"  # the origin, always read-only
        self.legacy_explicit = bool(old)
        self.legacy_db = None if same_path(self.legacy_store, self.memory_db) else self.legacy_store
        # Orca keeps one managed Codex home per account here (observed on Windows; elsewhere none is assumed).
        appdata = self.home / "AppData" / "Roaming" if self.root else \
            (Path(self.vars["APPDATA"]) if self.vars.get("APPDATA") else None)
        self.orca_accounts = appdata / "orca" / "codex-accounts" if appdata else None
        self.codex = Path(self.vars.get("CODEX_HOME") or self.home / ".codex")
        self.claude = Path(self.vars.get("CLAUDE_CONFIG_DIR") or self.home / ".claude")
        self.gemini = self.home / ".gemini" / "config"
        if prepare:
            self.prepare_root()

    def prepare_root(self):
        if self.root:
            # Codex refuses a CODEX_HOME that does not exist; start these redirected paths empty.
            for path in (self.codex, self.claude):
                if not inside(path, self.legacy):  # never create anything inside the read-only AIEWS home
                    path.mkdir(parents=True, exist_ok=True)

    def core_path(self, agent: str) -> Path:
        return {"codex": self.codex / "AGENTS.md", "claude": self.claude / "CLAUDE.md",
                "antigravity": self.gemini / "AGENTS.md"}[agent]


def find_tool(name: str) -> str | None:
    if name == "orca" and os.environ.get("ORCA_CLI_COMMAND"):
        return os.environ["ORCA_CLI_COMMAND"]
    found = shutil.which(name)
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA")
    candidates = []
    if local:
        candidates += {"agy": [Path(local) / "agy" / "bin" / "agy.exe"],
                       "orca": [Path(local) / "Programs" / "orca" / "resources" / "bin" / "orca.exe"]}.get(name, [])
    candidates.append(Path.home() / ".local" / "bin" / (name + (".exe" if os.name == "nt" else "")))
    return next((str(c) for c in candidates if c.is_file()), None)


def run(cmd: list[str], env: Env, timeout: int = CLI_TIMEOUT, cwd: Path | None = None) -> tuple[int, str, str]:
    try:
        done = subprocess.run(cmd, env=env.vars, cwd=cwd, capture_output=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, "", f"{type(error).__name__}: {error}"
    decode = lambda b: b.decode("utf-8", errors="replace")
    return done.returncode, decode(done.stdout), decode(done.stderr)


def run_json(cmd: list[str], env: Env):
    code, out, err = run(cmd, env)
    if code != 0:
        raise SetupError(first_line(err or out) or f"exit {code}")
    start = min([i for i in (out.find("["), out.find("{")) if i >= 0], default=-1)
    if start < 0:
        raise SetupError("no JSON in CLI output")
    return json.loads(out[start:])


def first_line(text: str) -> str:
    """Last non-empty line: CLIs print their conclusion or error there."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1][:400] if lines else ""


def tool_version(tool: str, env: Env) -> str:
    code, out, err = run([tool, "--version"], env, timeout=60)
    return first_line(out or err) if code == 0 else "unknown"


def kind_of(cid: str) -> str:
    return cid.split(":", 1)[0]


def plugin_of(cid: str) -> str:
    return {"continuity": CONTINUITY, "legacy-plugin": LEGACY_PLUGIN,
            "legacy-continuity": LEGACY_CONTINUITY}.get(kind_of(cid), PLUGIN)


def market_of(cid: str) -> str:
    return LEGACY_MARKETPLACE if kind_of(cid).startswith("legacy-") else MARKETPLACE


def plugin_id(cid: str) -> str:
    return f"{plugin_of(cid)}@{market_of(cid)}"


def is_main(cid: str) -> bool:
    """The main plugin owns its marketplace registration; the Project Persistence plugin follows it."""
    return kind_of(cid) in ("plugin", "legacy-plugin")


def records_of(comp: dict) -> list[str]:
    """The agent CLI state records a component changes (rollback converges each one back)."""
    return comp.get("records") or ([comp["id"]] if comp["id"] in CLI_COMPONENTS else [])


def same_path(a, b) -> bool:
    norm = lambda p: os.path.normcase(os.path.abspath(str(p).replace("\\\\?\\", "")))
    return norm(a) == norm(b)


def inside(path, folder, *files) -> bool:
    """`path` is `folder` or below it, links, junctions and file identity included: the Agent Memory guard."""
    return bool(path and folder) and memory_module().within(path, folder, *files)


def legacy_protected(env: "Env") -> tuple[list, list]:
    """What stays read-only: the AIEWS home, the folder of an explicit AIEWS_MEMORY_DB, and the AIEWS store files."""
    files = [env.legacy / "memory" / "memory.db", env.legacy / "memory" / "DISABLED",
             env.legacy_store, env.legacy_store.parent / "DISABLED"]
    return [env.legacy] + ([env.legacy_store.parent] if env.legacy_explicit else []), files


def inside_legacy(env: "Env", path) -> bool:
    folders, files = legacy_protected(env)
    return any(inside(path, folder, *files) for folder in folders)


@contextlib.contextmanager
def memory_environ(env: "Env"):
    """The memory module resolves its paths from the process environment: give it the ones this run resolved (a --root
    redirection included) and put the process back afterwards."""
    names = ("AIWS_HOME", "AIEWS_HOME", "AIWS_MEMORY_DB", "AIEWS_MEMORY_DB")
    saved = {n: os.environ.get(n) for n in names}
    try:
        for n in names:
            if env.vars.get(n):
                os.environ[n] = env.vars[n]
            else:
                os.environ.pop(n, None)
        yield
    finally:
        for n, v in saved.items():
            if v is None:
                os.environ.pop(n, None)
            else:
                os.environ[n] = v


def guard_write(env: "Env", path: Path) -> Path:
    """Every setup write destination (and so its folder) passes here: nothing lands in the AIEWS home."""
    if inside_legacy(env, path):
        raise SetupError(f"{path} is inside the AIEWS home {env.legacy}, which stays read-only; nothing was written")
    return path


def require_outside_legacy(env: "Env"):
    """The AIEWS home stays read-only: no AIWS write (home, backups, reports, Agent Memory) may land in it."""
    if any(inside(env.aiws, folder) for folder in legacy_protected(env)[0]) or inside(env.legacy, env.aiws):
        raise SetupError(f"the AIWS home {env.aiws} overlaps the AIEWS home {env.legacy}, which stays "
                         "read-only; set AIWS_HOME to another folder")
    for root in (env.codex, env.claude, env.gemini, *([env.orca_accounts] if env.orca_accounts else [])):
        if inside(root, env.legacy):  # a place setup writes (an agent home) lies inside the read-only AIEWS home
            raise SetupError(f"{root}, where setup writes, lies inside the AIEWS home {env.legacy}, which stays read-only; "
                             "nothing was written")
    if env.legacy_explicit:
        # The folder of an explicit AIEWS_MEMORY_DB is read-only, so it may not be (or hold, or sit inside) any place setup
        # writes: the agents' own homes and the AIWS home. Refused before any backup, marker or agent command.
        folder = env.legacy_store.parent
        roots = [env.aiws, env.codex, env.claude, env.gemini, *([env.orca_accounts] if env.orca_accounts else [])]
        if any(inside(root, folder) or inside(folder, root) for root in roots) or inside(env.home, folder):
            raise SetupError(f"AIEWS_MEMORY_DB lies in {folder}, a folder that holds or sits inside a place setup writes "
                             "(the AIWS home or an agent home); keep the AIEWS store in a folder of its own, or copy it "
                             "away first; nothing was written")
    if inside_legacy(env, env.memory_db):
        raise SetupError(f"the Agent Memory store {env.memory_db} is inside the AIEWS home {env.legacy}, which "
                         "stays read-only; set AIWS_MEMORY_DB (or AIWS_HOME) to another folder")
    state = env.aiws / "state.json"
    if state.is_file():  # AIWS 0.9.2 used this very folder: it is a different install, kept whole, never written
        try:
            version = str(json.loads(state.read_text(encoding="utf-8")).get("version", ""))
        except (OSError, ValueError, AttributeError):
            version = ""
        if re.match(r"0\.9\.2\d*$", version):
            raise SetupError(f"{env.aiws} holds an AIWS {version} install (the name AIWS was used before 0.9.300): "
                             f"rename the whole folder (for example to {env.aiws}-0.9.2) and run setup again; nothing was written")


def plain_path(value) -> str | None:
    """A CLI-reported location without the Windows extended-length prefix, in its original spelling."""
    return str(value).replace("\\\\?\\", "") if value else None


# ---------------------------------------------------------------- content

def normalize(data: bytes) -> bytes:
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    return data.replace(b"\r\n", b"\n")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def walk(path: Path):
    """os.walk that never follows links and fails closed: an unreadable directory is an error,
    not a silently skipped subtree."""
    def fail(error):
        raise SetupError(f"cannot inspect {getattr(error, 'filename', path)}: {error}")
    return os.walk(path, followlinks=False, onerror=fail)


def tree(path: Path) -> dict[str, str] | None:
    """Every entry below path: file hashes, plus directories and links, so an added empty folder
    or link counts as a change. Links are recorded, never followed."""
    if not path.is_dir() or path.is_symlink():
        return None
    entries = {}
    for folder, dirs, names in walk(path):
        base = Path(folder)
        for name in dirs + names:
            item = base / name
            rel = item.relative_to(path).as_posix()
            if is_link(item):
                entries[rel] = "link:" + os.readlink(item)
            elif item.is_dir():
                entries[rel] = "dir"
            elif item.is_file():
                entries[rel] = sha(item.read_bytes())
            else:
                entries[rel] = "other"
    return dict(sorted(entries.items()))


def is_link(path: Path) -> bool:
    """Symlink, or on Windows any reparse point such as a junction (Path.is_junction needs 3.12)."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def linked_ancestor(path: Path, root: Path) -> Path | None:
    """First link at path or between it and root (inclusive); writes must never pass through one."""
    for item in (path, *path.parents):
        if is_link(item):
            return item
        if same_path(item, root):
            return None
    return None


def real_dir(value) -> Path | None:
    """An absolute, existing directory that is not a link; anything else is not trusted as a location."""
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() and not is_link(path) and path.is_dir() else None


def fingerprint(path: Path) -> str | None:
    """Content hash of a file, directory or link (by its target, never followed); None when absent."""
    if is_link(path):
        return sha(("link:" + os.readlink(path)).encode())
    if path.is_dir():
        return sha(json.dumps(tree(path), sort_keys=True).encode())
    if path.is_file():
        return sha(path.read_bytes())
    return None


def canonical_version() -> str:
    return json.loads((REPO / "distribution" / "plugin.json").read_text(encoding="utf-8"))["version"]


def previous_core_hashes(source: str | None = None) -> set[str]:
    return {entry["sha256"] for entry in json.loads(FINGERPRINTS.read_text(encoding="utf-8"))["previous"]
            if source is None or entry["source"] == source}


def adapter_composition(agent: str, env: Env, raw: bytes) -> tuple[str, bytes, bytes] | None:
    """Recognize the approved adapter instruction with the 0.8.3, 0.9.500 or current Worker."""
    adapter_path = env.claude / "environment_adapter.md"
    if not adapter_path.is_file() or linked_ancestor(adapter_path, env.home):
        return None
    adapter = adapter_path.as_posix()
    if agent == "claude":
        suffix = "\n@environment_adapter.md\n"
    else:
        suffix = ("\nEnvironment Adapter: at the start of every session, read `" + adapter +
                  "` and apply it as the Environment Adapter described in section 6.")
        if agent in ("codex", "antigravity"):
            suffix += (" This agent does not expand `@file` imports, so this explicit instruction replaces "
                       "the previous `@environment_adapter.md` line.")
        suffix += "\n"
    old_hash = "e338377dae051ff668f25bb0ddda1f79d1d61060876f78ea0618654ade58fa4f"
    current_hash = sha(normalize(CANONICAL_CORE.read_bytes()))
    offset = 0
    for line in raw.splitlines(keepends=True):
        offset += len(line)
        prefix, tail = raw[:offset], raw[offset:]
        if normalize(tail) != suffix.encode("utf-8"):
            continue
        prefix_hash = sha(normalize(prefix))
        if prefix_hash not in (old_hash, current_hash) and prefix_hash not in (
                previous_core_hashes("v0.9.500:worker/aiews-worker.md") | previous_core_hashes("v0.9.501:worker/aiews-worker.md")):
            return None
        # Preserve the local suffix byte-for-byte; refuse mixed or lone-CR Worker lines.
        body = prefix[3:] if prefix.startswith(b"\xef\xbb\xbf") else prefix
        newline = b"\r\n" if b"\r\n" in body else b"\n"
        if b"\r" in body.replace(b"\r\n", b"") or (newline == b"\r\n" and b"\n" in body.replace(b"\r\n", b"")):
            return None
        return ("current" if prefix_hash == current_hash else "previous", tail, newline)
    return None


# ---------------------------------------------------------------- packages

class Packages:
    """Builds both packages from this checkout in a temporary copy; never touches dist/."""

    def __init__(self):
        self.temp = Path(tempfile.mkdtemp(prefix="aiws-setup-"))
        try:
            self._build(self.temp / "src")
        except subprocess.TimeoutExpired as error:
            self.close()
            raise SetupError(f"package build timed out: {error}") from None
        except BaseException:
            self.close()
            raise

    def _build(self, source: Path):
        for part in ("skills", "assets", "distribution", "tools", f"deployment/continuity/{CONTINUITY}",
                     "deployment/evidence-loop/aiws_verify"):
            shutil.copytree(REPO / part, source / part, ignore=shutil.ignore_patterns("__pycache__"))
        for builder in ("build_claude_plugin.py", "build_codex_plugin.py"):
            done = subprocess.run([sys.executable, "-B", str(source / "tools" / builder)], cwd=source, timeout=CLI_TIMEOUT,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
            if done.returncode != 0:
                raise SetupError(f"{builder} failed: {first_line(done.stdout + done.stderr)}")
        self.claude = source / "dist" / "claude"
        self.codex = source / "dist" / "codex"
        catalog = self.codex / ".agents" / "plugins" / "marketplace.json"
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_text(json.dumps(CODEX_CATALOG, indent=2) + "\n", encoding="utf-8")
        self.plugin_tree = tree(self.codex / PLUGIN)
        self.claude_tree = tree(self.claude / PLUGIN)
        self.continuity = self.codex / CONTINUITY
        self.continuity_tree = tree(self.continuity)
        if self.continuity_tree != tree(self.claude / CONTINUITY):
            raise SetupError("the Claude and Codex channels carry different Project Persistence plugins")
        self.zips = {name: sha((source / "dist" / name / f"{PLUGIN}.zip").read_bytes()) for name in ("claude", "codex")}

    def skill_tree(self, name: str) -> dict[str, str]:
        return tree(self.codex / PLUGIN / "skills" / name)

    def close(self):
        shutil.rmtree(self.temp, ignore_errors=True)


# ---------------------------------------------------------------- components

def component(cid, state, evidence, actions=(), consent=None, **extra):
    return {"id": cid, "state": state, "evidence": evidence, "actions": list(actions),
            "consent": consent, **extra}


def detect_core(agent: str, env: Env, tools: dict, state: dict) -> dict:
    cid, path = f"core:{agent}", env.core_path(agent)
    if not tools.get(agent):
        return component(cid, UNAVAILABLE, f"{AGENT_TOOLS[agent]} not found", path=str(path))
    if any(p.is_symlink() for p in (path, *path.parents) if p.exists()):
        return component(cid, CONFLICT, "linked path; review manually", path=str(path))
    if not path.exists():
        return component(cid, MISSING, "no global instructions file", ["write_core"], path=str(path), expected=None)
    raw = path.read_bytes()
    content = sha(normalize(raw))
    if content == sha(normalize(CANONICAL_CORE.read_bytes())):
        return component(cid, PASS, "canonical Worker Core (LF/CRLF/BOM equivalent)", path=str(path))
    composition = adapter_composition(agent, env, raw)
    if composition:
        if composition[0] == "current":
            return component(cid, PASS, "canonical Worker with approved adapter instruction", path=str(path))
        return component(cid, UPDATE, "previous Worker with approved adapter instruction", ["write_core"],
                         path=str(path), expected=sha(raw), composition=True)
    if content in previous_core_hashes():
        return component(cid, UPDATE, "previous AIWS Worker Core", ["write_core"], path=str(path), expected=sha(raw))
    return component(cid, CONFLICT, "custom or unknown content preserved; compare and merge manually",
                     path=str(path))


def registration_conflict(cid: str, evidence: str) -> dict:
    return component(cid, CONFLICT, evidence, _registration_conflict=True)


def registration_conflicts(report: dict) -> list[dict]:
    return [c for c in report["components"] if c.get("_registration_conflict")]


def misplaced_registration(cid: str, name: str, agent: str, plugins: list[dict]) -> dict | None:
    canonical = f"{name}@{MARKETPLACE}"
    if agent == "claude":
        misplaced = [f"{p['id']} (scope {p.get('scope') or 'unknown'})" for p in plugins if p.get("enabled", True)
                     and str(p.get("id", "")).startswith(name + "@")
                     and (p["id"] != canonical or p.get("scope") != "user")]
        expected = f"{canonical} in user scope"
    else:
        misplaced = [p["pluginId"] for p in plugins if p.get("installed") and p.get("enabled", True)
                     and str(p.get("pluginId", "")).startswith(name + "@") and p["pluginId"] != canonical]
        expected = canonical
    if misplaced:
        return registration_conflict(cid, f"{len(misplaced)} enabled registration(s) outside {expected}: "
                                     f"{', '.join(misplaced)}; review before installing")
    return None


def codex_config_registrations(env: Env, name: str) -> list[dict]:
    # Codex's inventory hides configured plugins when their cache is missing.
    prefix = "plugins."
    return [{"pluginId": table[len(prefix):], "installed": True, "enabled": toml_flag(body, "enabled") is not False}
            for table, body in toml_sections(read_text(env.codex / "config.toml"))
            if table.startswith(f"{prefix}{name}@")]


def detect_claude(env: Env, tools: dict, pkgs: Packages) -> dict:
    cid, tool, channel = "plugin:claude", tools.get("claude"), env.aiws / "channels" / "claude"
    if not tool:
        return component(cid, UNAVAILABLE, "claude not found")
    try:
        markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env)
        plugins = run_json([tool, "plugin", "list", "--json"], env)
    except (SetupError, ValueError) as error:
        return component(cid, UNKNOWN, f"Claude plugin inventory failed: {error}")
    if conflict := misplaced_registration(cid, PLUGIN, "claude", plugins):
        return conflict
    market = next((m for m in markets if m.get("name") == MARKETPLACE), None)
    plugin = next((p for p in plugins if p.get("id") == PLUGIN_ID and p.get("scope") == "user"), None)
    others = [p["id"] for p in plugins if str(p.get("id", "")).startswith(PLUGIN + "@") and p.get("id") != PLUGIN_ID]
    note = f"; other AIWS entries left untouched: {others}" if others else ""
    if plugin and not plugin.get("enabled", True):
        return component(cid, CONFLICT, "AIWS plugin is disabled by the user; not re-enabled" + note)
    if market is None:
        return component(cid, MISSING, "no aiws-local marketplace" + note,
                         ["stage_channels", "claude_add", "claude_install"])
    where = market.get("path") or market.get("installLocation") or ""
    if not same_path(where, channel):
        return component(cid, REPOINT, f"aiws-local points to {where}" + note,
                         ["stage_channels", "claude_remove", "claude_add", "claude_install"],
                         consent="Move the Claude Code AIWS marketplace from the current folder to the stable AIWS channel?",
                         current=where, version=(plugin or {}).get("version"))
    current = plugin and plugin.get("version") == canonical_version() and tree(channel / PLUGIN) == pkgs.claude_tree
    if current:
        return component(cid, PASS, f"{PLUGIN_ID} {plugin['version']} from the AIWS channel" + note)
    return component(cid, UPDATE, f"installed {(plugin or {}).get('version')}, channel differs or plugin missing" + note,
                     ["stage_channels", "claude_refresh", "claude_install"], version=(plugin or {}).get("version"))


def detect_codex(env: Env, tools: dict, pkgs: Packages) -> dict:
    cid, tool, channel = "plugin:codex", tools.get("codex"), env.aiws / "channels" / "codex"
    if not tool:
        return component(cid, UNAVAILABLE, "codex not found")
    try:
        if conflict := misplaced_registration(cid, PLUGIN, "codex", codex_config_registrations(env, PLUGIN)):
            return conflict
    except OSError as error:
        return component(cid, UNKNOWN, f"Codex plugin configuration could not be read: {error}")
    try:
        markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env).get("marketplaces", [])
    except (SetupError, ValueError) as error:
        if MARKETPLACE in str(error):
            # A registered aiws-local whose folder lost its catalog blocks every Codex plugin command.
            return component(cid, REPOINT, f"aiws-local is registered but unreadable: {error}",
                             ["stage_channels", "codex_remove", "codex_add", "codex_install"],
                             consent="Re-register the broken Codex AIWS marketplace at the stable AIWS channel?")
        return component(cid, UNKNOWN, f"Codex marketplace inventory failed: {error}")
    try:
        installed = run_json([tool, "plugin", "list", "--json"], env).get("installed", [])
    except (SetupError, ValueError) as error:
        return component(cid, UNKNOWN, f"Codex plugin inventory failed: {error}")
    if conflict := misplaced_registration(cid, PLUGIN, "codex", installed):
        return conflict
    market = next((m for m in markets if m.get("name") == MARKETPLACE), None)
    plugin = next((p for p in installed if p.get("pluginId") == PLUGIN_ID and p.get("installed")), None)
    if plugin and not plugin.get("enabled", True):
        return component(cid, CONFLICT, "AIWS plugin is disabled by the user; not re-enabled")
    if market is None:
        return component(cid, MISSING, "no aiws-local marketplace", ["stage_channels", "codex_add", "codex_install"])
    if not same_path(market.get("root", ""), channel):
        return component(cid, REPOINT, f"aiws-local points to {market.get('root')}",
                         ["stage_channels", "codex_remove", "codex_add", "codex_install"],
                         consent="Move the Codex AIWS marketplace from the current folder to the stable AIWS channel?",
                         current=market.get("root"), version=(plugin or {}).get("version"))
    cache = env.codex / "plugins" / "cache" / MARKETPLACE / PLUGIN / canonical_version()
    if plugin and plugin.get("version") == canonical_version() and tree(cache) == pkgs.plugin_tree \
            and tree(channel / PLUGIN) == pkgs.plugin_tree:
        return component(cid, PASS, f"{PLUGIN_ID} {plugin['version']}; installed cache equals package")
    return component(cid, UPDATE, f"installed {(plugin or {}).get('version')}; cache or channel differs",
                     ["stage_channels", "codex_install"], version=(plugin or {}).get("version"))


def detect_continuity(agent: str, env: Env, tools: dict, pkgs: Packages) -> dict:
    """The Project Persistence hook plugin in Claude Code, Codex or Antigravity (installed beside AIWS)."""
    cid, tool = f"continuity:{agent}", tools.get(agent)
    if not tool:
        return component(cid, UNAVAILABLE, f"{AGENT_TOOLS[agent]} not found")
    channel = env.aiws / "channels" / ("claude" if agent == "claude" else "codex")
    try:
        if agent == "claude":
            markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env)
            plugins = run_json([tool, "plugin", "list", "--json"], env)
            if conflict := misplaced_registration(cid, CONTINUITY, agent, plugins):
                return conflict
            registrations = [p for p in plugins if str(p.get("id", "")).startswith(CONTINUITY + "@")]
            plugin = next((p for p in registrations
                           if p.get("id") == CONTINUITY_ID and p.get("scope") == "user"), None)
            market = next((m.get("path") or m.get("installLocation") for m in markets if m.get("name") == MARKETPLACE), None)
            installed = tree(channel / CONTINUITY)
        elif agent == "codex":
            configured = codex_config_registrations(env, CONTINUITY)
            if conflict := misplaced_registration(cid, CONTINUITY, agent, configured):
                return conflict
            registrations_in_config = sum(p["pluginId"] == CONTINUITY_ID for p in configured)
            if registrations_in_config > 1:
                return component(cid, FAIL, f"{registrations_in_config} {CONTINUITY_ID} registration tables in "
                                            f"{env.codex / 'config.toml'}; expected one")
            markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env).get("marketplaces", [])
            plugins = run_json([tool, "plugin", "list", "--json"], env).get("installed", [])
            if conflict := misplaced_registration(cid, CONTINUITY, agent, plugins):
                return conflict
            registrations = [p for p in plugins if p.get("installed")
                             and str(p.get("pluginId", "")).startswith(CONTINUITY + "@")]
            plugin = next((p for p in registrations if p.get("pluginId") == CONTINUITY_ID), None)
            market = next((m.get("root") for m in markets if m.get("name") == MARKETPLACE), None)
            installed = tree(env.codex / "plugins" / "cache" / MARKETPLACE / CONTINUITY / canonical_version())
            installed = installed if tree(channel / CONTINUITY) == pkgs.continuity_tree else None
        else:
            markets = []
            plugins = run_json([tool, "plugin", "list", "--json"], env)
            registrations = [p for p in plugins if p.get("name") == CONTINUITY]
            plugin, conflict = antigravity_registration(cid, CONTINUITY, registrations, pkgs.continuity_tree)
            if conflict:
                return conflict
            market, installed = str(channel), tree(Path((plugin or {}).get("path") or channel / ".missing"))
    except (SetupError, OSError, ValueError, AttributeError) as error:
        return component(cid, UNKNOWN, f"Project Persistence inventory failed: {error}")
    active = [p for p in registrations if p.get("enabled", True)]
    if len(active) > 1:
        return component(cid, FAIL, f"{len(active)} enabled {CONTINUITY} registrations in the {agent} inventory; "
                                    "expected one")
    count = sum(m.get("name") == MARKETPLACE for m in markets)
    if count > 1:
        return component(cid, FAIL, f"{count} {MARKETPLACE} marketplace registrations in the {agent} inventory; "
                                    "expected one")
    if plugin and not plugin.get("enabled", True):
        return component(cid, CONFLICT, "Project Persistence is disabled by the user; not re-enabled")
    if plugin and plugin.get("version") == canonical_version() and installed == pkgs.continuity_tree:
        return component(cid, PASS, f"{CONTINUITY} {plugin['version']}; installed hooks equal the package")
    actions = {"claude": ["stage_channels", "claude_refresh", "claude_install"], "codex": ["stage_channels", "codex_install"],
               "antigravity": ["stage_channels", "agy_install"]}[agent]
    extra = {}
    if agent != "antigravity" and not same_path(market or "", channel):
        actions, extra = actions[-1:], {"requires": f"plugin:{agent}"}  # the main component (re)registers aiws-local
    state = UPDATE if plugin else MISSING
    return component(cid, state, f"installed {(plugin or {}).get('version')}; hooks differ or plugin missing",
                     actions, version=(plugin or {}).get("version"), **extra)


def antigravity_registration(cid: str, name: str, rows: list[dict],
                             expected: dict) -> tuple[dict | None, dict | None]:
    active = [p for p in rows if p.get("enabled", True)]
    if active and len(active) < len(rows):
        paths = []
        for plugin in active:
            path = plugin.get("path")
            try:
                comparison = "matches the package" if path and tree(Path(path)) == expected else "differs from the package"
            except (SetupError, OSError):
                comparison = "could not read the installed files"
            paths.append(f"{path or 'unknown path'} (version {plugin.get('version') or 'unknown'}, {comparison})")
        return None, registration_conflict(cid, f"{name}: {len(active)} enabled and {len(rows) - len(active)} disabled "
                                           f"registrations; enabled at {', '.join(paths)}; review before installing")
    if len(active) > 1:
        return None, component(cid, FAIL, f"{len(active)} enabled {name} registrations in the antigravity inventory; "
                                "expected one")
    return next(iter(rows), None), None


def detect_antigravity(env: Env, tools: dict, pkgs: Packages) -> dict:
    cid, tool = "plugin:antigravity", tools.get("antigravity")
    if not tool:
        return component(cid, UNAVAILABLE, "agy not found")
    try:
        plugins = run_json([tool, "plugin", "list", "--json"], env)
        plugin, conflict = antigravity_registration(cid, PLUGIN, [p for p in plugins if p.get("name") == PLUGIN],
                                                    pkgs.plugin_tree)
    except (SetupError, OSError, ValueError) as error:
        return component(cid, UNKNOWN, f"Antigravity plugin inventory failed: {error}")
    if conflict:
        return conflict
    if plugin is None:
        return component(cid, MISSING, "AIWS plugin not installed", ["stage_channels", "agy_install"])
    if not plugin.get("enabled", True):
        return component(cid, CONFLICT, "AIWS plugin is disabled by the user; not re-enabled")
    if plugin.get("version") == canonical_version() and tree(Path(plugin.get("path", ""))) == pkgs.plugin_tree:
        return component(cid, PASS, f"{PLUGIN} {plugin['version']}; installed files equal package")
    return component(cid, UPDATE, f"installed {plugin.get('version')}; files differ", ["stage_channels", "agy_install"],
                     version=plugin.get("version"))


def detect_orca(env: Env, tools: dict) -> dict:
    tool = tools.get("orca")
    if not tool:
        return component("orca", UNAVAILABLE, "Orca not found (optional coordination runtime)")
    status = run([tool, "status"], env, timeout=60)
    guide = run([tool, "skills", "get", "orchestration"], env, timeout=60)
    reachable = status[0] == 0 and "runtimeReachable: true" in status[1]
    evidence = f"{tool_version(tool, env)}; runtime {'reachable' if reachable else 'not reachable'}; " \
               f"orchestration guide {'available' if guide[0] == 0 else 'unavailable'}"
    return component("orca", PASS if guide[0] == 0 else UNKNOWN, evidence)


# ---------------------------------------------------------------- Orca Head of Engineering

COMPANION_SOURCE = REPO / "integrations" / "orca" / "companion" / "SOUL-block.md"
COMPANION_ROLE = "Head of Engineering"
COMPANION_BEGIN = "<!-- BEGIN AIWS " + COMPANION_ROLE + " {} (managed by AIWS setup; edit outside these markers) -->"
COMPANION_END = "<!-- END AIWS " + COMPANION_ROLE + " -->"
# Earlier generations are still recognized, so a block written under an earlier name is updated in place: the brand
# AIEWS (0.9.300-0.9.500) and the role name Strategic Companion (until the rename to Head of Engineering).
COMPANION_BEGIN_RE = re.compile(r"<!-- BEGIN (AIWS|AIEWS) (Head of Engineering|Strategic Companion) (\S+) "
                                r"\(managed by \1 setup; edit outside these markers\) -->")
COMPANION_MARKER = re.compile(r"<!-- (BEGIN|END) (?:AIWS|AIEWS) (?:Head of Engineering|Strategic Companion)")
COMPANION_HEADINGS = {f"## {brand} {role}" for brand in ("AIWS", "AIEWS") for role in ("Head of Engineering", "Strategic Companion")}
# SHA-256 of the official block (text between the markers) as earlier releases wrote it: v0.9.500, v0.9.501 and the
# unreleased text before the role rename. A marked block equal to one of these was written by setup, never edited.
COMPANION_PREVIOUS_BLOCKS = frozenset((
    "98bf7fb55eeebeea5d83e98f300d0b5719f9be3f1dcb19d831fb6bfe6eb0de0e",
    "94b0ff932b9e58042860a29b6014497678ca5cbdbc82c976bbc6f67b636cfdcd",
    "a38085a5fc248d2fc3f16ee0500f733719b6fde528f72d9bc3d2c32968a02e67"))


def companion_block() -> str:
    """The official block (the text between the markers): LF line endings, exactly one trailing newline."""
    return normalize(COMPANION_SOURCE.read_bytes()).decode("utf-8").rstrip("\n") + "\n"


def bare_line(line: str) -> str:
    """A line without its line ending (LF or CRLF) and without a leading byte order mark."""
    line = line[:-1] if line.endswith("\n") else line
    return (line[:-1] if line.endswith("\r") else line).lstrip("\ufeff")


def companion_lines(text: str) -> tuple:
    """(lines with their endings, bare lines, offset of line i, offset of line i after a byte order mark)."""
    lines = re.findall(r"[^\n]*\n|[^\n]+\Z", text)
    at = lambda i: sum(len(line) for line in lines[:i])
    return lines, [bare_line(line) for line in lines], at, lambda i: at(i) + len(lines[i]) - len(lines[i].lstrip("\ufeff"))


def marked_span(text: str):
    """One whole-line block: (start, stop, brand, version, inside, begin line, end line).

    None without markers, or a reason when markers are repeated, out of order or edited. Count every marker even
    when it is embedded in an edited line or next to a second marker on the same line."""
    lines, bare, at, first = companion_lines(text)
    markers = [(marker.group(1), i) for i, line in enumerate(bare) for marker in COMPANION_MARKER.finditer(line)]
    begins = [i for kind, i in markers if kind == "BEGIN"]
    ends = [i for kind, i in markers if kind == "END"]
    if not begins and not ends:
        return None
    if len(begins) != 1 or len(ends) != 1 or ends[0] < begins[0]:
        return f"{len(begins)} BEGIN and {len(ends)} END markers (one block needs exactly one of each, in order)"
    b, e = begins[0], ends[0]
    match = COMPANION_BEGIN_RE.fullmatch(bare[b])
    if not match or bare[e] != f"<!-- END {match[1]} {match[2]} -->":
        return "the marker lines were edited"
    return first(b), at(e + 1), match[1], match[3], "".join(lines[b + 1:e]).replace("\r\n", "\n"), b, e


def companion_edit(text: str, recorded: str | None) -> tuple:
    """Diagnose one SOUL.md: (state, evidence, start, before, after). Writing replaces the exact text `before` found
    at offset `start` with `after` (`before` "" = appended at the end); the rest of the file never changes."""
    block, version = companion_block(), canonical_version()
    nl = "\r\n" if "\r\n" in text else "\n"
    begin, end = COMPANION_BEGIN.format(version), COMPANION_END
    lines, bare, at, first = companion_lines(text)
    want = block.split("\n")[:-1]
    span = marked_span(text)
    if isinstance(span, str):
        return CONFLICT, f"{span}; left untouched", None, None, None
    if span:
        start, stop, brand, found, inside, b, e = span
        extra = next((line for i, line in enumerate(bare) if not b < i < e and line in COMPANION_HEADINGS), None)
        if extra:
            return (CONFLICT, f"a second '{extra}' section outside the markers; merge it by hand, then run setup "
                              "again; left untouched", None, None, None)
        if brand == "AIWS" and found == version and inside == block:
            return PASS, f"marked block {version} equals the official block", None, None, None
        if inside != block and sha(inside.encode("utf-8")) not in COMPANION_PREVIOUS_BLOCKS | {recorded}:
            return (CONFLICT, "the marked block was edited (content AIWS setup never wrote); left untouched",
                    None, None, None)
        nl = "\r\n" if lines[b].endswith("\r\n") else "\n"
        ending = "\r\n" if lines[e].endswith("\r\n") else "\n" if lines[e].endswith("\n") else ""
        return (UPDATE, f"marked block {found} to replace in place with {version}", start, text[start:stop],
                (begin + "\n" + block).replace("\n", nl) + end + ending)
    hits = [i for i in range(len(lines) - len(want) + 1) if bare[i:i + len(want)] == want]
    if len(hits) > 1:
        return CONFLICT, f"the official block appears {len(hits)} times without markers; left untouched", None, None, None
    if hits and sum(line in COMPANION_HEADINGS for line in bare) > 1:
        return (CONFLICT, f"another '{want[0]}' section besides the official block; merge them by hand, then run setup "
                          "again; left untouched", None, None, None)
    if hits:
        start = first(hits[0])
        before = text[start:at(hits[0] + len(want))]
        after = begin + nl + before + ("" if before.endswith("\n") else nl) + end + nl
        return UPDATE, "the official block without markers (pasted by hand): to wrap in markers in place", start, before, after
    section = next((line for line in bare if line in COMPANION_HEADINGS), None)
    if section:
        return (CONFLICT, f"a different '{section}' section without markers; merge it by hand (or remove it), then run "
                          "setup again; left untouched", None, None, None)
    tail = text.replace("\r\n", "\n")
    sep = "" if not tail or tail.endswith("\n\n") else nl if tail.endswith("\n") else nl + nl
    return (MISSING, "no Head of Engineering block: to append at the end", len(text), "",
            sep + (begin + "\n" + block + end + "\n").replace("\n", nl))


def read_soul(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        raise SetupError(f"{path} is not UTF-8 text: {error}") from None


def companion_written(text: str, block: dict) -> tuple[int, int] | None:
    """Where the exact marked block one apply wrote still is: its span, recognized at whole lines and identical byte
    for byte, whatever happened to the text around it since. None when it is not there exactly."""
    after = block["after_segment"]
    recorded = marked_span(after)
    span = marked_span(text)
    if not isinstance(recorded, tuple) or not isinstance(span, tuple) or text[span[0]:span[1]] != after[recorded[0]:]:
        return None
    return span[0], span[1]


def companion_restored(text: str, block: dict, where: tuple[int, int]) -> str:
    """`text` with the marked span the apply wrote replaced by the exact text it replaced; the rest stays as it is.

    An append also added a separator (one or two line breaks, which tell how many the original ended with: one or
    none). Line breaks right before the span go only down to that original count, so an untouched separator is
    removed byte for byte and an edited one never takes the original's own final newline. Text added after the block
    keeps its own line when the original ended without a newline."""
    after = block["after_segment"]
    prefix_length = len(after) - (where[1] - where[0])
    added = after[:prefix_length].count("\n")
    own = 2 - added if added else 0
    head, tail = text[:where[0]], text[where[1]:]
    ends = re.findall(r"\r?\n", re.search(r"(?:\r?\n)*\Z", head).group(0))
    drop = max(0, min(len(ends) - own, added))
    head = head[:len(head) - sum(len(end) for end in ends[len(ends) - drop:])] + block["before_segment"]
    if head and tail and not head.endswith("\n") and not tail.startswith(("\r\n", "\n")):
        head += "\r\n" if "\r\n" in text else "\n"
    return head + tail


def orca_bots(env: Env, tool: str) -> tuple[list[dict], str]:
    """(Orca bots as {name, id, folders}, a note for the evidence). `folders` are the bot folders whose bot.json (read
    only) has the bot's id: exactly one makes a bot usable, none or several never do (fail closed). With --root the
    bot folders under the root are the bots: the CLI describes the real machine. Otherwise `orca bot list --json`;
    when it fails or answers unexpectedly (e.g. the Orca runtime is not running), the folders, and the note says so."""
    root = env.home / ".orca" / "bots"
    found = []
    for folder in sorted(root.iterdir()) if root.is_dir() else []:
        try:
            meta = json.loads((folder / "bot.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(meta, dict):
            found.append({"name": str(meta.get("name") or folder.name), "id": meta.get("id"), "folder": folder})
    with_id = lambda ident: [bot["folder"] for bot in found if ident is not None and bot["id"] == ident]
    scanned = [{"name": bot["name"], "id": bot["id"], "folders": with_id(bot["id"]) or [bot["folder"]]} for bot in found]
    if env.root:
        return scanned, ""
    try:
        return [{"name": str(bot["name"]), "id": bot.get("id"), "folders": with_id(bot.get("id"))}
                for bot in run_json([tool, "bot", "list", "--json"], env)["result"]["bots"]], ""
    except (SetupError, ValueError, KeyError, TypeError, AttributeError) as error:
        why = str(error) if isinstance(error, SetupError) else f"unexpected answer ({type(error).__name__}: {error})"
        if not found:
            raise SetupError(f"orca bot list failed: {first_line(why)}; no bot folder with a readable bot.json") from None
        return scanned, f"orca bot list failed: {first_line(why)}; bots read from their folders"


def detect_companion_bot(env: Env, bot: dict, state: dict) -> dict:
    path = bot["folder"] / "SOUL.md"
    cid, where = f"orca-head-of-engineering:{bot['folder'].name}", f"{bot['name']}, {path}"
    if linked_ancestor(path, env.home):
        return component(cid, CONFLICT, f"{where}: linked path; left untouched", path=str(path), bot=bot["name"])
    if not path.is_file():
        return component(cid, CONFLICT, f"{where}: no SOUL.md; nothing is created", path=str(path), bot=bot["name"])
    try:
        text = read_soul(path)
    except SetupError as error:
        return component(cid, CONFLICT, f"{where}: {error}; left untouched", path=str(path), bot=bot["name"])
    found, evidence, *_ = companion_edit(text, state.get("files", {}).get(f"orca-head-of-engineering:{path}"))
    # The bot's identity travels to the write: the same id and bot.json bytes must still be there right before it.
    return component(cid, found, f"{where}: {evidence}", ["companion_block"] if found in ACTIONABLE else [],
                     path=str(path), bot=bot["name"], expected=fingerprint(path), bot_id=bot.get("id"),
                     bot_json=fingerprint(bot["folder"] / "bot.json"))


def bot_json_id(folder: Path):
    try:
        meta = json.loads((folder / "bot.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return meta.get("id") if isinstance(meta, dict) else None


def require_same_bot(comp: dict):
    """The bot chosen at diagnosis is still this folder's, and only this folder's: same bot.json bytes and id."""
    folder = Path(comp["path"]).parent
    twins = [p.name for p in folder.parent.iterdir() if p.is_dir() and bot_json_id(p) == comp["bot_id"]] \
        if comp.get("bot_id") is not None else [folder.name]
    if fingerprint(folder / "bot.json") != comp.get("bot_json") or bot_json_id(folder) != comp.get("bot_id") \
            or twins != [folder.name]:
        raise SetupError(f"{comp['path']}: bot changed since diagnosis (its bot.json, id or folder); nothing was "
                         "written; run setup again")


def has_companion_marker(path: Path) -> bool:
    try:
        data = path.read_bytes() if path.is_file() else b""
    except OSError:
        return False  # unreadable: not evaluated without an explicit --orca-bot
    return bool(COMPANION_MARKER.search(data.decode("utf-8", errors="replace")))


def detect_companion(env: Env, tools: dict, state: dict, choice: str | None) -> list[dict]:
    """The Head of Engineering block in the SOUL.md of the bot the member chose (`--orca-bot`), or, without a
    choice, of the bots that already have a marked block. Never every bot by default."""
    cid = "orca-head-of-engineering"
    if not tools.get("orca"):
        return [component(cid, UNAVAILABLE, "Orca not found")]
    if choice and choice.lower() == "none":
        return [component(cid, UNAVAILABLE, "skipped by the member's choice (--orca-bot none)")]
    try:
        bots, note = orca_bots(env, tools["orca"])
    except (SetupError, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [component(cid, UNKNOWN, f"Orca bot inventory failed: {type(error).__name__}: {error}")]
    comps = companion_components(env, state, choice, bots)
    for comp in comps if note else []:
        comp["evidence"] += f"; {note}"
    return comps


def companion_components(env: Env, state: dict, choice: str | None, bots: list[dict]) -> list[dict]:
    """Writes need one explicit `--orca-bot`, resolved to exactly one folder. Without it, bots that already have a
    marked block are only inspected: current is PASS, anything to write is MANUAL. Otherwise one `orca-head-of-engineering` row."""
    cid = "orca-head-of-engineering"
    names = [bot["name"] for bot in bots]
    unmapped = [bot["name"] for bot in bots if len(bot["folders"]) != 1]
    unusable = f"; not usable (no single bot folder whose bot.json has its id): {', '.join(unmapped)}" if unmapped else ""
    if not choice:
        if not bots:
            return [component(cid, UNAVAILABLE, "no Orca bots")]
        marked = [{**bot, "folder": bot["folders"][0]} for bot in bots
                  if len(bot["folders"]) == 1 and has_companion_marker(bot["folders"][0] / "SOUL.md")]
        if not marked:
            return [component(cid, MANUAL, "optional: choose the bot that becomes your Head of Engineering with "
                                           f"--orca-bot <name> (bots: {', '.join(names)}), or --orca-bot none" + unusable,
                              bots=names)]
        comps = [detect_companion_bot(env, bot, state) for bot in marked]
        for comp in comps:
            if comp["state"] in ACTIONABLE:  # inspected only: never written without an explicit choice
                comp.update(state=MANUAL, actions=[], evidence=comp["evidence"] + "; run install with --orca-bot "
                                                                                  f"{shell_quote(comp['bot'])} to update it")
        return comps
    chosen = [bot for bot in bots if bot["name"].casefold() == choice.casefold()]
    if not chosen:
        return [component(cid, CONFLICT, f"no bot named {choice}; bots: {', '.join(names) or 'none'}", bots=names)]
    if len(chosen) > 1:
        return [component(cid, CONFLICT, f"ambiguous: {len(chosen)} bots are named {choice} (in any case); rename one "
                                         "in Orca, then run setup again; nothing written", bots=names)]
    bot = chosen[0]
    if len(bot["folders"]) != 1:
        return [component(cid, CONFLICT, f"{bot['name']}: {len(bot['folders']) or 'no'} bot folders have a bot.json "
                                         f"with its id {bot['id']}" + (" (ambiguous)" if bot["folders"] else "") +
                                         "; nothing written", bots=names)]
    folder = bot["folders"][0]
    twins = [p for p in folder.parent.iterdir() if p.name.casefold() == folder.name.casefold()]
    if len(twins) > 1:
        return [component(cid, CONFLICT, f"ambiguous: bot folders {', '.join(p.name for p in twins)} differ only in "
                                         "case; nothing written", bots=names)]
    return [detect_companion_bot(env, {**bot, "folder": folder}, state)]


def write_companion(env: Env, comp: dict, backup: "Backup", files: dict):
    """Write one bot's block in place. The whole SOUL.md is kept as a reference copy (never restored wholesale); the
    exact segments replaced and written are recorded, so rollback undoes only them."""
    path = guard_write(env, Path(comp["path"]))
    key = f"orca-head-of-engineering:{path}"
    if linked_ancestor(path, env.home) or fingerprint(path) != comp["expected"]:
        raise SetupError(f"{path} changed since diagnosis; preserve and review it before installing")
    require_same_bot(comp)
    copy = backup.reference(path)
    if not copy or fingerprint(Path(copy)) != comp["expected"]:
        raise SetupError(f"{path} changed during backup or its reference copy differs; review it")
    text = read_soul(path)
    found, _, start, before, after = companion_edit(text, files.get(key))
    if found != comp["state"] or sha(text.encode("utf-8")) != comp["expected"]:
        raise SetupError(f"{path} changed since diagnosis; preserve and review it before installing")
    data = (text[:start] + after + text[start + len(before):]).encode("utf-8")
    # Journal first, with the intended result, so an interruption at any point leaves a recoverable record.
    entry = {"path": str(path), "before": comp["expected"], "after": sha(data), "before_segment": before,
             "after_segment": after, "copy": copy}
    backup.blocks.append(entry)
    backup.write()
    try:
        write_atomic(path, data, expected=comp["expected"], root=env.home, guard=lambda: require_same_bot(comp))
    except BaseException:
        if fingerprint(path) != entry["after"]:  # not replaced: nothing to undo here
            backup.blocks.remove(entry)
            backup.write()
        raise
    files[key] = sha(companion_block().encode("utf-8"))


# ---------------------------------------------------------------- AIEWS retirement and Agent Memory

def load_memory_module():
    """The Agent Memory core shipped in the Project Persistence plugin: the same migration code as the hooks."""
    spec = importlib.util.spec_from_file_location("aiws_memory_setup", MEMORY_MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_MEMORY = None


def memory_module():
    global _MEMORY
    if _MEMORY is None:
        _MEMORY = load_memory_module()
    return _MEMORY


def memory_brief(data: dict | None) -> str:
    if not data:
        return "no memories"
    text = f"{data.get('memories', 0)} memories ({data.get('active', 0)} active, {data.get('forgotten', 0)} forgotten)"
    return text + (f", content sha256 {data['sha256'][:16]}" if data.get("sha256") else "")


def detect_memory(env: Env) -> dict:
    cid = "memory"
    try:
        info = load_memory_module().migration_status(env.memory_db, env.legacy_db)
    except Exception as error:  # the module itself failed to load: report, never guess
        return component(cid, UNKNOWN, f"Agent Memory inspection failed: {type(error).__name__}: {error}")
    state, store, legacy = info["state"], info["store"], info.get("legacy_store")
    if inside_legacy(env, env.memory_db):
        return component(cid, CONFLICT, f"{store} is inside the AIEWS home {env.legacy}, which stays read-only: "
                                        "the hooks refuse to write there; set AIWS_MEMORY_DB (or AIWS_HOME) elsewhere")
    if state == "conflicts":
        # Not fully migrated, but a review step, not an installation failure: the AIEWS store keeps its versions.
        return component(cid, MANUAL, f"{store}: {len(info['legacy_conflicts'])} copied memories were changed in "
                                      f"AIEWS afterwards ({', '.join(info['legacy_conflicts'][:10])}); compare with "
                                      "`aiws_memory.py show <id>`, correct here if needed, then `aiws_memory.py "
                                      "migrate --accept <id>... --reason <why>`")
    if state == "error":
        return component(cid, UNKNOWN, f"cannot read the Agent Memory stores ({info['error']}); nothing is copied and "
                                       "the AIEWS hooks are kept")
    if state == "pending":
        return component(cid, MISSING, f"AIEWS store {legacy}: {memory_brief(info['legacy'])}; to copy once into "
                                       f"{store} (verified copy, published without ever replacing a store); the AIEWS store stays unchanged",
                         ["memory_migrate"], legacy=info["legacy"])
    if state == "unmerged":
        return component(cid, UPDATE, f"{len(info['legacy_unmerged'])} AIEWS memories saved after the copy are "
                                      f"not in {store} yet; to add by id", ["memory_migrate"])
    if state == "migrated":
        done = info.get("migration")
        origin = f"copied from {legacy} at {done['migrated']} ({memory_brief(done)})" if done else \
            f"holds every memory of {legacy}"
        return component(cid, PASS, f"{store}: {memory_brief(info['store_counts'])}; {origin}")
    if state == "native":
        return component(cid, PASS, f"{store}: {memory_brief(info['store_counts'])}")
    return component(cid, PASS, f"no memory store yet; {store} is created at first use")


def migrate_memory(env: Env) -> dict:
    """Copy (or complete) the AIEWS Agent Memory with the hooks' own function; report before and after."""
    with memory_environ(env):
        return _migrate_memory(env)


def _migrate_memory(env: Env) -> dict:
    memory = load_memory_module()
    try:
        before = memory.migration_status(env.memory_db, env.legacy_db)
        if before["state"] == "error":
            raise SetupError(f"cannot read the Agent Memory stores: {before['error']}")
        if not env.memory_db.exists():
            result = memory.migrate_store(env.memory_db, env.legacy_db)
        elif before["state"] == "unmerged":
            result = memory.merge_legacy(env.memory_db, env.legacy_db, "aiws-setup")
        else:
            result = {"result": "already"}
        after = memory.migration_status(env.memory_db, env.legacy_db)
    except (memory.MemoryError_, sqlite3.Error, OSError) as error:
        raise SetupError(f"Agent Memory migration failed; the AIEWS store is unchanged: {error}") from error
    if after["state"] not in ("migrated", "native", "none", "conflicts"):
        raise SetupError(f"Agent Memory migration did not complete ({after['state']}: {after.get('error', '')})")
    copy = after.get("migration") or {}
    return {"result": result["result"], "store": str(env.memory_db), "legacy_store": after.get("legacy_store"),
            "before": {k: (before.get("legacy") or {}).get(k) for k in ("memories", "active", "forgotten", "sha256")},
            "after": {**after.get("store_counts", {}), "copy_sha256": copy.get("sha256")},
            "added": result.get("added", []), "conflicts": after.get("legacy_conflicts", [])}


def detect_legacy_cli(agent: str, env: Env, tools: dict) -> dict:
    """The AIEWS plugins (main and Project Persistence/memory hooks) and the aiews-local marketplace of one agent."""
    cid = f"legacy:{agent}"
    if not tools.get(agent):
        return component(cid, UNAVAILABLE, f"{AGENT_TOOLS[agent]} not found")
    records = [f"legacy-continuity:{agent}", f"legacy-plugin:{agent}"]
    snaps = {rec: cli_snapshot(rec, env, tools) for rec in records}
    errors = [f"{rec}: {snap['error']}" for rec, snap in snaps.items() if "error" in snap]
    if errors:
        return component(cid, UNKNOWN, f"AIEWS inventory failed: {errors}")
    present = [plugin_id(rec) for rec in records if snaps[rec].get("plugin")]
    market = snaps[records[1]].get("market")
    if not present and not market:
        return component(cid, PASS, "no AIEWS plugin" + (f" or {LEGACY_MARKETPLACE} marketplace" if agent != "antigravity"
                                                             else "") + " installed")
    disabled = [plugin_id(rec) for rec in records if snaps[rec].get("plugin") and snaps[rec].get("enabled") is False]
    if disabled:
        return component(cid, CONFLICT, f"AIEWS plugins disabled by the user are left untouched: {disabled}; "
                                        "uninstall them with the agent's CLI when convenient")
    raw = None
    if market and agent in ("claude", "codex"):
        # Its original spelling, so a rollback re-adds the marketplace exactly where it was.
        try:
            listing = run_json([tools[agent], "plugin", "marketplace", "list", "--json"], env)
            listing = listing if agent == "claude" else listing.get("marketplaces", [])
            found = next((m for m in listing if m.get("name") == LEGACY_MARKETPLACE), {})
        except (SetupError, ValueError, AttributeError) as error:
            return component(cid, UNKNOWN, f"AIEWS marketplace inventory failed: {error}")
        raw = plain_path(found.get("path") or found.get("installLocation") or found.get("root"))
    what = present + ([f"the {LEGACY_MARKETPLACE} marketplace"] if market else [])
    after = [f"plugin:{agent}", f"continuity:{agent}", "memory"]
    evidence = f"AIEWS to retire once AIWS is in place: {', '.join(what)}"
    if agent == "codex":
        # Codex runs the renamed hooks only once the Human trusts them with /hooks, and removing an AIEWS plugin
        # deletes the cache every home sharing it runs the AIEWS hooks from. So retire only when the AIWS hooks are
        # effectively trusted (recorded hash = their content) in this home and every home sharing its cache: no
        # session is ever left without hooks; both run meanwhile and late memories are merged.
        waiting = [(home, note) for home in (env.codex, *cache_partners(env))
                   for ok, note in [codex_home_trust(home, env, tools.get("codex"))] if not ok]
        if waiting:
            after += [f"codex-trust:{home}" for home, _ in waiting]
            evidence += ("; waits until the AIWS hooks are trusted in every Codex home sharing this plugin cache, "
                         f"then run `{setup_command(env)}` again: " + "; ".join(note for _, note in waiting))
    return component(cid, UPDATE, evidence, ["retire_legacy"], records=records, after=after, current=raw)


def codex_homes(env: Env) -> list[Path]:
    """Every Codex home of this user: CODEX_HOME, the system ~/.codex and Orca's managed account homes."""
    homes = [env.codex, env.home / ".codex"]
    if env.orca_accounts and env.orca_accounts.is_dir() and not is_link(env.orca_accounts):
        homes += sorted(p / "home" for p in env.orca_accounts.iterdir() if (p / "home" / "config.toml").is_file())
    unique: list[Path] = []
    for home in homes:
        if home.is_dir() and not any(same_path(home, seen) for seen in unique):
            unique.append(home)
    return unique


def cache_partners(env: Env) -> list[Path]:
    """Other Codex homes whose plugins/ folder, and so plugin cache, is this home's one through a link: Orca's
    managed account homes junction plugins/ to ~/.codex (observed). `codex plugin remove` deletes the plugin's
    cache (verified with the real CLI), so a change in one home also changes what the other one has."""
    mine = env.codex / "plugins"
    if not mine.is_dir():
        return []
    real = os.path.normcase(os.path.realpath(mine))
    return [home for home in codex_homes(env) if not same_path(home, env.codex) and (home / "plugins").is_dir()
            and (is_link(mine) or is_link(home / "plugins"))
            and os.path.normcase(os.path.realpath(home / "plugins")) == real]


def codex_cache_shared(env: Env) -> bool:
    return bool(cache_partners(env))


def codex_registered(home: Path, pid: str) -> bool:
    body = next((b for n, b in toml_sections(read_text(home / "config.toml")) if n == f"plugins.{pid}"), None)
    return body is not None and toml_flag(body, "enabled") is not False


def toml_sections(text: str) -> list[tuple[str, list[str]]]:
    """(table name without quotes, body lines) for a Codex config.toml; enough for the keys AIWS inspects."""
    sections, name, body = [], "", []
    for line in text.splitlines():
        match = re.match(r"^\s*\[\[?([^\[\]]+)\]\]?\s*(?:#.*)?$", line)
        if match:
            sections.append((name, body))
            name, body = match.group(1).strip().replace('"', "").replace("'", ""), []
        else:
            body.append(line)
    sections.append((name, body))
    return sections


def toml_flag(body: list[str], key: str):
    for line in body:
        match = re.match(rf"^\s*{key}\s*=\s*(true|false)\b", line)
        if match:
            return match.group(1) == "true"
    return None


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def toml_string(body: list[str] | None, key: str) -> str | None:
    for line in body or ():
        match = re.match(rf"""^\s*{key}\s*=\s*(?:"([^"]*)"|'([^']*)')""", line)
        if match:
            return match.group(1) if match.group(1) is not None else match.group(2)
    return None


MATCHER_EVENTS = {"pre_tool_use", "permission_request", "post_tool_use", "pre_compact", "post_compact",
                  "session_start", "subagent_start", "subagent_stop"}


def codex_hook_hash(event: str, matcher, hook: dict, windows: bool | None = None) -> str:
    """The `trusted_hash` Codex records when the Human trusts a hook with /hooks: "sha256:" + SHA-256 of the compact,
    key-sorted JSON {event_name, hooks: [{type, command, timeout, async, statusMessage?}], matcher?}, with the
    Windows command on Windows. Reproduced from Orca 1.4.265, which computes the same value for its own hooks, and
    checked against every entry Codex recorded on the reference workstation (the 5 AIWS 0.9.203 hooks, 9 of Orca's)."""
    windows = os.name == "nt" if windows is None else windows
    command = hook["commandWindows"] if windows and hook.get("commandWindows") else hook.get("command")
    timeout = hook.get("timeout")
    handler = {"type": "command", "command": command,
               "timeout": min(3, max(1, 1 if timeout is None else timeout)) if event == "interrupt"
               else max(1, 600 if timeout is None else timeout),
               "async": False if hook.get("async") is None else hook["async"]}
    if "statusMessage" in hook:
        handler["statusMessage"] = hook["statusMessage"]
    entry = {"event_name": event, "hooks": [handler]}
    if event in MATCHER_EVENTS and matcher is not None:
        entry["matcher"] = matcher
    text = json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def codex_trust_hashes(source: Path = CONTINUITY_SOURCE, plugin: str = CONTINUITY_ID,
                       windows: bool | None = None) -> dict[str, str]:
    """Trust id -> expected trusted_hash for a plugin's hooks: id <plugin id>:<hooks file>:<event>:<group>:<hook>."""
    manifest = json.loads((source / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    relative = str(manifest["hooks"]).lstrip("./")
    data = json.loads((source / relative).read_text(encoding="utf-8"))["hooks"]
    hashes = {}
    for event, groups in data.items():
        snake = re.sub(r"(?<!^)(?=[A-Z])", "_", event).lower()
        for g, group in enumerate(groups):
            for h, hook in enumerate(group.get("hooks", [])):
                hashes[f"{plugin}:{relative}:{snake}:{g}:{h}"] = codex_hook_hash(snake, group.get("matcher"), hook,
                                                                               windows)
    return hashes


def codex_trust_keys() -> list[str]:
    return list(codex_trust_hashes())


def codex_path_bytes(path: str) -> bytes:
    """Match Rust OsStr::as_encoded_bytes (WTF-8 on Windows, native bytes on Unix)."""
    return path.encode("utf-8", errors="surrogatepass") if os.name == "nt" else os.fsencode(path)


def codex_name_surrogate(metadata: os.stat_result) -> bool:
    """Rust treats Windows name-surrogate reparse points, including junctions, as symlinks."""
    return bool(getattr(metadata, "st_reparse_tag", 0) & 0x20000000)


def codex_plugin_content_hash(root: Path) -> str:
    """Fingerprint an installed bundle as Codex does for plugin hook trust."""
    digest = hashlib.sha256(b"codex-plugin-bundle-v1")
    pending = [root]
    while pending:
        path = pending.pop()
        relative = b"" if path == root else codex_path_bytes(str(path.relative_to(root)))
        # Codex applies the exclusions only to file names that are valid UTF-8.
        try:
            name = codex_path_bytes(path.name).decode("utf-8")
        except UnicodeDecodeError:
            name = ""
        if relative and (name in ("__pycache__", ".venv") or name.endswith((".pyc", ".egg-info"))):
            continue
        metadata = path.lstat()
        if codex_name_surrogate(metadata):
            raise OSError(f"unsupported plugin entry type: {path}")
        digest.update(len(relative).to_bytes(8, "little"))
        digest.update(relative)
        if stat.S_ISDIR(metadata.st_mode):
            digest.update(b"directory")
            pending.extend(sorted(path.iterdir(), key=lambda entry: codex_path_bytes(entry.name), reverse=True))
        elif path != root and stat.S_ISREG(metadata.st_mode):
            digest.update(b"file")
            digest.update(metadata.st_size.to_bytes(8, "little"))
            remaining = metadata.st_size + 1
            with path.open("rb") as stream:
                while remaining and (chunk := stream.read(min(remaining, 64 * 1024))):
                    digest.update(chunk)
                    remaining -= len(chunk)
            if remaining != 1:
                raise OSError(f"plugin file changed while fingerprinting: {path}")
        else:
            raise OSError(f"unsupported plugin entry type: {path}")
    return "sha256:" + digest.hexdigest()


def codex_legacy_trust_path(config: Path, plugin: str) -> Path:
    """The baseline file Codex pins for a plugin in this user config."""
    config = config.absolute()
    identity = hashlib.sha256()
    for part in (codex_path_bytes(str(config)), plugin.encode("utf-8")):
        identity.update(len(part).to_bytes(8, "little"))
        identity.update(part)
    return config.parent / ".hook-trust" / identity.hexdigest()


def read_codex_legacy_baseline(path: Path) -> str | None:
    """Read the baseline or return None when Codex can attempt to pin it on first execution."""
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        try:
            path.parent.lstat()
        except FileNotFoundError:
            return None
        # Codex's create_dir_all accepts a directory reached through a link.
        if not path.parent.is_dir():
            raise NotADirectoryError(f"baseline parent is not a directory: {path.parent}") from None
        return None


def codex_features(home: Path, env: Env, tool: str | None) -> dict | None:
    """Codex's effective feature switches in `home` (`codex features list`: config, profiles and defaults applied),
    or None when they cannot be read."""
    if not tool:
        return None
    code, out, _ = run([tool, "features", "list"], scoped_env(env, home), timeout=60)
    if code != 0:
        return None
    found = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[-1] in ("true", "false"):
            found[parts[0]] = parts[-1] == "true"
    return found or None


# Codex 0.170.0: `hooks` and `plugins` must both be on for plugin hooks to run (`plugin_hooks` is a removed flag).
CODEX_HOOK_FEATURES = ("hooks", "plugins")
CONTINUITY_FILES = ("hooks/codex-hooks.json", "hooks/aiws_hook.py", "hooks/aiws_continuity.py", "hooks/aiws_project.py",
                    "hooks/aiws_memory.py", "hooks/aiws_guard.py",
                    "hooks/aiws_report.py", "hooks/aiws_events.py")


def codex_home_trust(home: Path, env: Env, tool: str | None) -> tuple[bool, str]:
    """Whether Codex in `home` will really run the AIWS hooks: plugin registered, its files in the cache this home
    reads, the hook features on, and every hook trusted for its current content (a /hooks approval of other content,
    or of the AIEWS hooks, does not count). AIWS never writes trust itself."""
    config = home / "config.toml"
    sections = toml_sections(read_text(config))
    if not codex_registered(home, CONTINUITY_ID):
        return False, f"{home}: {CONTINUITY_ID} not registered in this home; run `{setup_command(env)}`"
    cache = home / "plugins" / "cache" / MARKETPLACE / CONTINUITY / canonical_version()
    try:
        missing = [rel for rel in CONTINUITY_FILES if not (cache / rel).is_file()
                   or sha((cache / rel).read_bytes()) != sha((CONTINUITY_SOURCE / rel).read_bytes())]
    except OSError as error:
        return False, f"{home}: the {CONTINUITY} files could not be read: {error}"
    if missing:
        return False, (f"{home}: the {CONTINUITY} files are missing or differ in the cache this home reads ({cache}): "
                       f"{missing}; run `{setup_command(env)}`")
    features = codex_features(home, env, tool)
    if features is None:
        return False, f"{home}: Codex's effective feature switches could not be read (`codex features list`)"
    off = [name for name in CODEX_HOOK_FEATURES if features.get(name) is not True]
    if off:
        return False, (f"{home}: Codex runs no plugin hooks here: feature {off} is off (`codex features list`); "
                       "turning it on is the user's decision")
    expected = codex_trust_hashes()
    recorded = {name[len("hooks.state."):]: body for name, body in sections if name.startswith("hooks.state.")}
    try:
        content_hash = codex_plugin_content_hash(cache)
    except OSError as error:
        return False, f"{home}: the {CONTINUITY} plugin contents could not be read: {error}"
    approvals = {key: toml_string(recorded[key], "trusted_content_hash") for key, want in expected.items()
                 if toml_string(recorded.get(key), "trusted_hash") == want
                 and toml_flag(recorded[key], "enabled") is not False}
    baselines = []
    if None in approvals.values() or content_hash in approvals.values():
        # Codex also reads or pins the baseline for matching modern approvals.
        try:
            canonical_config = home.resolve(strict=True) / config.name
        except OSError as error:
            return False, f"{home}: the Codex home path could not be resolved: {error}"
        # CODEX_HOME is canonicalized. Without it Codex uses the lexical default path.
        paths = dict.fromkeys(codex_legacy_trust_path(candidate, CONTINUITY_ID)
                              for candidate in (canonical_config, config))
        for path in paths:
            try:
                baselines.append(read_codex_legacy_baseline(path))
            except (OSError, UnicodeError) as error:
                return False, f"{home}: the {CONTINUITY} trust baseline could not be read ({path}): {error}"
    baseline_changed = any(saved not in (None, content_hash) for saved in baselines)
    changed = sum(baseline_changed if saved is None else saved != content_hash for saved in approvals.values())
    stale = len(expected) - len(approvals) + changed
    if stale:
        reason = " (plugin contents changed since they were trusted)" if changed else ""
        return False, (f"{home}: {stale} of {len(expected)} {CONTINUITY} hooks not trusted for their current "
                       f"content{reason}; start Codex there (`{with_codex_home(home, 'codex')}`) and trust them "
                       "with /hooks (MANUAL, in this home)")
    return True, f"{home}: the {len(expected)} {CONTINUITY} hooks are trusted (recorded hashes match their content)"


def with_codex_home(home, command: str) -> str:
    """`command` with CODEX_HOME set to `home` for that command only, in the syntax of the shell running setup:
    PowerShell on Windows (restored afterwards, even on failure), POSIX shells elsewhere and in Git Bash (MSYSTEM).
    Always explicit, also for the system home: Codex and Orca sessions export their own CODEX_HOME."""
    if os.name == "nt" and not os.environ.get("MSYSTEM"):
        quoted = str(home).replace("'", "''")
        return (f"$prev = $env:CODEX_HOME; try {{ $env:CODEX_HOME = '{quoted}'; {command} }} "
                f"finally {{ $env:CODEX_HOME = $prev }}")
    quoted = str(home).replace("'", "'\\''")
    return f"CODEX_HOME='{quoted}' {command}"


def shell_quote(value) -> str:
    """One argument for the shell running setup (as `with_codex_home`), quoted only when it needs it."""
    text = str(value)
    if os.name == "nt" and not os.environ.get("MSYSTEM"):
        return text if re.fullmatch(r"[\w@%+=:,./\\-]+", text) else "'" + text.replace("'", "''") + "'"
    return text if re.fullmatch(r"[\w@%+=:,./-]+", text) else "'" + text.replace("'", "'\\''") + "'"


SETUP = "python -B deployment/setup/aiws_setup.py"


def root_flag(env: Env) -> str:
    return f" --root {shell_quote(env.root)}" if env.root else ""


def setup_command(env: Env) -> str:
    """What to run again after a Human step: the one-command install, which covers every Codex home."""
    return f"{SETUP} install{root_flag(env)}"


def rollback_command(env: Env, backup_id: str, home=None) -> str:
    command = f"{SETUP} rollback --backup {backup_id}{root_flag(env)}"
    return with_codex_home(home, command) if home else command


def scoped_env(env: Env, home) -> Env:
    """A copy of `env` acting on one Codex home, with CODEX_HOME set for the agent CLIs as well."""
    scoped = copy.copy(env)
    scoped.vars = {**env.vars, "CODEX_HOME": str(home)}
    scoped.codex = Path(home)
    return scoped


def detect_trust_codex(env: Env, tools: dict) -> dict:
    """Codex runs the (renamed) Project Persistence hooks only after the Human trusts them with /hooks, per home."""
    cid = "trust:codex"
    if not tools.get("codex"):
        return component(cid, UNAVAILABLE, "codex not found")
    homes = codex_homes(env)
    results = [codex_home_trust(home, env, tools.get("codex")) for home in homes]
    state = PASS if results and all(ok for ok, _ in results) else MANUAL
    return component(cid, state, "; ".join(note for _, note in results) or "no Codex home found",
                     homes=[{"home": str(home), "trusted": ok, "note": note} for home, (ok, note) in zip(homes, results)])


def norm_text(value) -> str:
    return str(value).lower().replace("\\\\", "\\").replace("\\", "/")


def legacy_references(env: Env, agents: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Installed hook or plugin configuration that still runs AIEWS (which writes to its memory store).

    Returns (hits, inert notes, scanned locations). A Codex trust entry for a plugin that is no longer installed
    runs nothing and is only noted."""
    memory_dirs = {norm_text(env.legacy / "memory"), "/.aiews/memory"}
    patterns = (LEGACY_CONTINUITY, LEGACY_IDS[0], *memory_dirs)
    found = lambda text: sorted({p for p in patterns if p in norm_text(text)})
    hits, notes, scanned = [], [], []

    def as_json(path: Path) -> dict:
        try:
            data = json.loads(read_text(path) or "{}")
        except ValueError as error:
            raise SetupError(f"{path} is not valid JSON: {error}") from error
        return data if isinstance(data, dict) else {}
    if "claude" in agents:
        settings = env.claude / "settings.json"
        data = as_json(settings)
        switches = data.get("enabledPlugins") or {}
        installed = env.claude / "plugins" / "installed_plugins.json"
        listed = [k for k in (as_json(installed).get("plugins") or {}) if k in LEGACY_IDS]
        # Installed or switched on runs its hooks, unless the user switched it off (then it is only noted).
        active = sorted({k for k in listed if switches.get(k, True) is not False} |
                        {k for k, v in switches.items() if k in LEGACY_IDS and v})
        if active:
            hits.append(f"{settings} / {installed}: enabled AIEWS plugins {active}")
        notes += [f"{settings}: AIEWS plugin {k} installed but disabled by the user (runs nothing)"
                  for k in listed if switches.get(k) is False]
        if found(json.dumps(data.get("hooks") or {})) or (set(found(read_text(settings))) & memory_dirs):
            hits.append(f"{settings}: hooks or settings reference {found(read_text(settings))}")
        scanned += [str(settings), str(installed)]
    if "codex" in agents:
        for home in codex_homes(env):
            config = home / "config.toml"
            for name, body in toml_sections(read_text(config)):
                text = name + "\n" + "\n".join(body)
                if name.startswith("hooks.state."):
                    if found(name):
                        notes.append(f"{config}: inert trust entry [{name}]")
                elif name in {f"plugins.{i}" for i in LEGACY_IDS}:
                    if toml_flag(body, "enabled") is not False:
                        hits.append(f"{config}: [{name}]")
                elif found(text):
                    hits.append(f"{config}: [{name or 'top level'}] references {found(text)}")
            hooks = home / "hooks.json"
            if found(read_text(hooks)):
                hits.append(f"{hooks}: references {found(read_text(hooks))}")
            scanned += [str(config), str(hooks)]
    if "antigravity" in agents:
        for name in (LEGACY_PLUGIN, LEGACY_CONTINUITY):
            if (env.gemini / "plugins" / name).exists():
                hits.append(f"{env.gemini / 'plugins' / name}: installed AIEWS plugin")
        manifest = env.gemini / "import_manifest.json"
        if found(read_text(manifest)):
            hits.append(f"{manifest}: references {found(read_text(manifest))}")
        scanned += [str(env.gemini / "plugins"), str(manifest)]
    return hits, notes, scanned


def detect_split_brain(env: Env, agents: list[str]) -> dict:
    """PASS only when no agent configuration still runs AIEWS next to AIWS (two memory stores)."""
    try:
        hits, notes, scanned = legacy_references(env, agents)
    except (OSError, SetupError) as error:
        return component("split-brain", UNKNOWN, f"configuration scan failed: {error}")
    homes = len(codex_homes(env)) if "codex" in agents else 0
    where = f"{', '.join(a for a in agents if a != 'orca')} ({homes} Codex homes)" if homes else ", ".join(agents)
    if hits:
        return component("split-brain", FAIL, f"AIEWS still configured (it writes to {env.legacy / 'memory'}): "
                                              + "; ".join(hits), scanned=scanned, notes=notes)
    trust = sum("trust entry" in n for n in notes)
    note = (f"; {trust} inert AIEWS Codex trust entries kept (they run nothing)" if trust else "") + \
        "".join(f"; {n}" for n in notes if "trust entry" not in n)
    return component("split-brain", PASS, f"no configuration of {where} references {LEGACY_CONTINUITY}, "
                                          f"{LEGACY_IDS[0]} or {env.legacy / 'memory'}{note}", scanned=scanned)


def detect(env: Env, agents: list[str], orca_bot: str | None = None) -> dict:
    tools = {agent: find_tool(AGENT_TOOLS[agent]) for agent in agents}
    tools["orca"] = find_tool("orca")
    state = load_state(env)
    pkgs = Packages()
    try:
        components = [detect_core(agent, env, tools, state) for agent in agents]
        if "claude" in agents:
            components.append(detect_claude(env, tools, pkgs))
            components.append(detect_continuity("claude", env, tools, pkgs))
        if "codex" in agents:
            components.append(detect_codex(env, tools, pkgs))
            components.append(detect_continuity("codex", env, tools, pkgs))
        if "antigravity" in agents:
            components.append(detect_antigravity(env, tools, pkgs))
            components.append(detect_continuity("antigravity", env, tools, pkgs))
        # Order matters to apply: Agent Memory is copied first, the AIEWS plugins are retired last.
        components.append(detect_memory(env))
        components += [detect_legacy_cli(agent, env, tools) for agent in CLI_AGENTS if agent in agents]
        if "codex" in agents:
            components.append(detect_trust_codex(env, tools))
        components.append(detect_split_brain(env, agents))
        components.append(detect_orca(env, tools))
        components += detect_companion(env, tools, state, orca_bot)
        facts = {
            "os": f"{platform.system()} {platform.release()} {platform.machine()}",
            "python": platform.python_version(),
            "aiws_version": canonical_version(),
            "source": str(REPO),
            "source_head": first_line(run(["git", "-C", str(REPO), "rev-parse", "HEAD"], env)[1]) or "unknown",
            "aiws_home": str(env.aiws),
            "legacy_home": str(env.legacy),
            "codex_home": str(env.codex) if "codex" in agents else None,
            "codex_homes": [str(h) for h in codex_homes(env)] if "codex" in agents else [],
            "isolated_root": str(env.root) if env.root else None,
            "package_sha256": pkgs.zips,
            "agents": {name: {"path": tools[name], "version": tool_version(tools[name], env) if tools[name] else None}
                       for name in agents},
        }
        return {"facts": facts, "components": components, "_pkgs": pkgs}
    except Exception:
        pkgs.close()
        raise


# ---------------------------------------------------------------- state and backup

def load_state(env: Env) -> dict:
    path = env.aiws / "state.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


class Backup:
    """Copies of AIWS-owned paths (auto-restored), reference copies of agent settings (manual
    recovery only) and, per agent component, its CLI state before and after the apply."""

    def __init__(self, env: Env):
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        self.id, self.root, self.home, self.legacy = stamp, env.aiws / "backups" / stamp, env.home, env.legacy
        self.env = env
        guard_write(env, self.root / "files").mkdir(parents=True)
        self.memory: dict | None = None
        self.codex_home: str | None = None
        self.entries: list[dict] = []
        self.references: list[dict] = []
        self.agents: dict[str, dict] = {}
        # Blocks written inside a file someone else owns (an Orca bot's SOUL.md): exact segments, undone surgically.
        self.blocks: list[dict] = []

    def _copy(self, path: Path, folder: str, index: int) -> str | None:
        if not path.exists():
            return None
        copy = guard_write(self.env, self.root / folder / str(index))
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(path, copy) if path.is_dir() else shutil.copy2(path, copy)
        return str(copy)

    def save(self, path: Path):
        if any(same_path(path, e["path"]) for e in self.entries):
            return
        if inside(path, self.legacy):
            raise SetupError(f"{path} is inside the AIEWS home {self.legacy}, which stays read-only")
        link = linked_ancestor(path, self.home)
        if link or (path.is_dir() and any(is_link(Path(folder) / name)
                                      for folder, dirs, names in walk(path) for name in dirs + names)):
            raise SetupError(f"{link or path} is a link or {path} contains one; AIWS never writes through "
                             "or replaces linked content, review it manually")
        before = fingerprint(path)
        copy = self._copy(path, "files", len(self.entries))
        if linked_ancestor(path, self.home) or fingerprint(path) != before or \
                (copy is not None and fingerprint(Path(copy)) != before) or \
                (copy is None and before is not None):
            raise SetupError(f"{path} changed during backup or its backup copy differs; preserve both and review")
        self.entries.append({"path": str(path), "existed": before is not None, "before": before, "copy": copy})
        self.write()

    def reference(self, path: Path) -> str | None:
        """Keep a copy of an agent-owned settings file; rollback never writes it back."""
        found = next((r for r in self.references if same_path(path, r["path"])), None)
        if found:
            return found["copy"]
        copy = self._copy(path, "references", len(self.references))
        self.references.append({"path": str(path), "copy": copy})
        self.write()
        return copy

    def mark(self, *paths: Path):
        """Record the post-change fingerprint of exactly these paths, right after they change."""
        for entry in self.entries:
            if any(same_path(entry["path"], p) for p in paths):
                entry["after"] = fingerprint(Path(entry["path"]))
        self.write()

    def write(self):
        data = {"id": self.id, "entries": self.entries, "references": self.references, "agents": self.agents,
                **({"blocks": self.blocks} if self.blocks else {}),
                **({"memory": self.memory} if self.memory else {}),
                **({"codex_home": self.codex_home} if self.codex_home else {})}
        # Atomic: an interrupted save keeps the previous recovery record.
        write_atomic(guard_write(self.env, self.root / "manifest.json"), json.dumps(data, indent=2).encode("utf-8"))


def require_owned(path: Path, files: dict):
    """AIWS replaces a path under its home only if it created it and nobody changed it since."""
    if path.exists() and files.get(str(path)) != fingerprint(path):
        raise SetupError(f"{path} exists but is not unchanged AIWS output; review it before installing")


def write_atomic(path: Path, data: bytes, expected: str | None = None, root: Path | None = None, guard=None):
    """Replace one file through a temporary sibling and os.replace: readers see the old file or the new one.

    With `expected`, the new bytes are staged first and the original is re-read immediately before the replace: a
    different fingerprint, or a link at or above it (up to `root`), means someone changed it while setup was writing,
    so nothing is replaced (SetupError "changed during write"; staged file removed, original intact). A writer that
    does not coordinate with setup can still change the file in the instant between that check and os.replace: Orca
    has no lock for a bot's files, so keep the bot idle during an install."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, staged = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".new", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        if path.exists():
            shutil.copymode(path, staged)
        for attempt in range(1, RENAME_ATTEMPTS + 1):
            if expected is not None and ((root and linked_ancestor(path, root)) or fingerprint(path) != expected):
                raise SetupError(f"{path} changed during write; nothing was replaced, review it and run setup again")
            if guard:
                guard()  # any other precondition, checked in the same instant (raises to replace nothing)
            try:
                os.replace(staged, path)
                return
            except PermissionError:  # Windows: a reader or scanner holding the file briefly
                if attempt == RENAME_ATTEMPTS:
                    raise
                time.sleep(0.25 * attempt)
    except BaseException:
        Path(staged).unlink(missing_ok=True)
        raise


RENAME_ATTEMPTS = 6


def rename(source: Path, target: Path):
    """Rename, retrying a short bounded time on PermissionError: on Windows a directory that was just written
    can stay locked briefly by scanners or indexers (observed in an isolated install, WinError 5)."""
    for attempt in range(1, RENAME_ATTEMPTS + 1):
        try:
            source.rename(target)
            return
        except PermissionError:
            if attempt == RENAME_ATTEMPTS:
                raise
            time.sleep(0.25 * attempt)


def replace_dir(source: Path, target: Path):
    """Replace target with a copy of source using unique sibling directories; nothing else is deleted."""
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{target.name}.new-", dir=target.parent))
    try:
        shutil.copytree(source, staging / "x")
        if not target.exists():
            rename(staging / "x", target)
            return
        retired = Path(tempfile.mkdtemp(prefix=f".{target.name}.old-", dir=target.parent))
        rename(target, retired / "x")
        try:
            rename(staging / "x", target)
        except BaseException as exc:
            try:
                rename(retired / "x", target)  # put the original back before reporting the failure
            except OSError:
                raise SetupError(f"could not replace {target} and could not restore it; the original is kept "
                                 f"intact at {retired / 'x'}: move it back before retrying") from exc
            raise
        shutil.rmtree(retired, ignore_errors=True)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


# ---------------------------------------------------------------- agent CLI state

def settings_files(cid: str, env: Env) -> list[Path]:
    """Agent-owned files the agent CLIs may rewrite; kept only as reference copies."""
    agent = cid.split(":", 1)[1] if cid in CLI_COMPONENTS else None
    return {
        "claude": [env.claude / "settings.json", env.claude / "plugins" / "known_marketplaces.json",
                   env.claude / "plugins" / "installed_plugins.json"],
        "codex": [env.codex / "config.toml"],
        "antigravity": [env.gemini / "import_manifest.json", env.gemini / "plugins" / plugin_of(cid)],
    }.get(agent, [])


def norm_path(value) -> str | None:
    return os.path.normcase(os.path.abspath(str(value).replace("\\\\?\\", ""))) if value else None


def cli_snapshot(cid: str, env: Env, tools: dict) -> dict:
    """AIWS-relevant agent CLI state. A failed inventory is {"error": ...} and never proves anything."""
    name, pid, market_name = plugin_of(cid), plugin_id(cid), market_of(cid)
    try:
        if cid.endswith(":claude"):
            market = next((m for m in run_json([tools["claude"], "plugin", "marketplace", "list", "--json"], env)
                           if m.get("name") == market_name), {})
            plugin = next((p for p in run_json([tools["claude"], "plugin", "list", "--json"], env)
                           if p.get("id") == pid and p.get("scope") == "user"), {})
            source = plugin.get("readFromFolder") or plugin.get("installPath")
            if plugin and not real_dir(source):
                return {"error": "Claude did not report a readable plugin location"}
            return {"market": norm_path(market.get("path") or market.get("installLocation")),
                    "plugin": plugin.get("version"), "enabled": plugin.get("enabled"),
                    "files": fingerprint(Path(source)) if source else None}
        if cid.endswith(":codex"):
            market = next((m for m in run_json([tools["codex"], "plugin", "marketplace", "list", "--json"], env)
                           .get("marketplaces", []) if m.get("name") == market_name), {})
            if codex_cache_shared(env):
                # The registration lives in this home's config.toml (`plugin list` hides a registered plugin whose
                # cache another home removed); the shared cache is no single home's state.
                body = next((b for n, b in toml_sections(read_text(env.codex / "config.toml")) if n == f"plugins.{pid}"),
                            None)
                return {"market": norm_path(market.get("root")), "plugin": "registered" if body is not None else None,
                        "enabled": None if body is None else toml_flag(body, "enabled") is not False,
                        "files": "shared" if body is not None else None}
            plugin = next((p for p in run_json([tools["codex"], "plugin", "list", "--json"], env).get("installed", [])
                           if p.get("pluginId") == pid and p.get("installed")), {})
            cache = env.codex / "plugins" / "cache" / market_name / name / str(plugin.get("version"))
            if plugin and not real_dir(cache):
                return {"error": f"Codex plugin cache not found at {cache}"}
            return {"market": norm_path(market.get("root")), "plugin": plugin.get("version"), "enabled": plugin.get("enabled"),
                    "files": fingerprint(cache) if plugin else None}
        if cid.endswith(":antigravity"):
            plugin = next((p for p in run_json([tools["antigravity"], "plugin", "list", "--json"], env)
                           if p.get("name") == name), {})
            if plugin and not real_dir(plugin.get("path")):
                return {"error": "Antigravity did not report a readable plugin location"}
            return {"plugin": plugin.get("version"), "enabled": plugin.get("enabled"),
                    "files": fingerprint(Path(plugin["path"])) if plugin else None}
    except (SetupError, ValueError, KeyError, AttributeError) as error:
        return {"error": str(error)}
    return {}


def converge(cid: str, target: dict, env: Env, tools: dict, previous_copy: str | None, phase: str,
             market_path: str | None = None) -> list[list[str]]:
    """Commands that move one agent from its current CLI state towards `target`.

    Phase "registration" fixes marketplace and plugin presence before AIWS files are restored;
    phase "refresh" reloads a plugin that existed before from the restored files."""
    now = cli_snapshot(cid, env, tools)
    if "error" in now:
        raise SetupError(f"{cid}: inventory failed: {now['error']}")
    name, pid, market = plugin_of(cid), plugin_id(cid), market_of(cid)
    if cid.endswith(":antigravity"):
        agy = tools["antigravity"]
        if phase == "registration" and now.get("plugin") and not target.get("plugin"):
            return [[agy, "plugin", "uninstall", name]]
        # A retired AIEWS plugin comes back already during registration, before AIWS leaves: no gap without hooks.
        early = phase == "registration" and kind_of(cid).startswith("legacy-")
        if (phase == "refresh" or early) and target.get("plugin") and now.get("files") != target.get("files") \
                and previous_copy:
            return [[agy, "plugin", "install", previous_copy]]
        return []
    claude = cid.endswith(":claude")
    tool = tools["claude" if claude else "codex"]
    scope = ["--scope", "user"] if claude else []
    uninstall = [tool, "plugin", "uninstall" if claude else "remove", pid, *scope]
    install = [tool, "plugin", "install", pid, *scope] if claude else [tool, "plugin", "add", pid]
    if phase == "registration":
        # A marketplace belongs to its main component; the Project Persistence plugin only follows it.
        if now.get("market") != target.get("market") and is_main(cid):
            commands = [uninstall] if now.get("plugin") else []
            if now.get("market"):
                commands.append([tool, "plugin", "marketplace", "remove", market])
            if target.get("market"):
                commands.append([tool, "plugin", "marketplace", "add", market_path or target["market"], *scope])
                if target.get("plugin"):
                    commands.append(install)
            return commands
        if now.get("plugin") and not target.get("plugin"):
            return [uninstall]
        if target.get("plugin") and not now.get("plugin"):
            return [install]
        return []
    if target.get("plugin") and not now.get("plugin"):
        return [install]
    if target.get("plugin") and (now.get("plugin"), now.get("files")) != (target.get("plugin"), target.get("files")):
        if claude:
            return [[tool, "plugin", "marketplace", "update", market], [tool, "plugin", "update", pid, *scope]]
        return [install]
    return []


def must(result: tuple[int, str, str], what: str):
    if result[0] != 0:
        raise SetupError(f"{what} failed: {first_line(result[2] or result[1])}")


# ---------------------------------------------------------------- apply

def pending_path(env: Env) -> Path:
    return env.aiws / "PENDING"


# Runtime data from Agent Memory, the event record, the guard and the Evidence Loop survives rollback.
AIWS_ENTRIES = ("state.json", "backups", "reports", "releases", "channels", "PENDING",
                 "memory", "events", "guard", "live-loop")
CHANNEL_READERS = {"claude": {"plugin:claude", "continuity:claude"},
                   "codex": {"plugin:codex", "plugin:antigravity", "continuity:codex", "continuity:antigravity"}}


def require_unlinked_aiws(env: Env):
    """The engine writes its own metadata anywhere under the AIWS home (backups, manifests, reports,
    state); none of it may pass through a link, at any depth."""
    # Direct checks of the known entries first, then every depth; a scan error is a refusal.
    link = next((p for p in (env.aiws, *(env.aiws / name for name in AIWS_ENTRIES))
                 if linked_ancestor(p, env.home)), None)
    if link:
        link = linked_ancestor(link, env.home)
    elif env.aiws.is_dir():
        link = next((Path(folder) / name for folder, dirs, names in walk(env.aiws)
                     for name in dirs + names if is_link(Path(folder) / name)), None)
    if link:
        raise SetupError(f"{link} is a link; AIWS never writes through links. Move it aside or set AIWS_HOME")


def managed_home(env: Env) -> bool:
    """A home can keep setup recoveries and runtime data after a full rollback."""
    return not env.aiws.exists() or (env.aiws / "state.json").is_file() or (
        env.aiws.is_dir() and all(p.name in AIWS_ENTRIES for p in env.aiws.iterdir()))


def require_managed_home(env: Env):
    if not managed_home(env):
        raise SetupError(f"{env.aiws} exists and is not managed by AIWS; move it aside or set AIWS_HOME")


def repoint_key(comp: dict) -> tuple[str, str]:
    """What a consent to REPOINT covers: this component, moved from this exact current location."""
    return comp["id"], str(comp.get("current"))


def apply(env: Env, report: dict, allow_repoint: bool, consented: set | None = None) -> dict:
    """`consented`, when given, limits `allow_repoint` to the REPOINTs the member saw (repoint_key): a REPOINT whose
    current location differs from the one shown is blocked, not moved."""
    todo = [c for c in report["components"] if c["state"] in ACTIONABLE]
    if conflicts := registration_conflicts(report):
        return {"backup": None, "applied": [], "blocked": [c["id"] for c in conflicts + todo], "memory": None}
    pkgs: Packages = report["_pkgs"]
    blocked = [c for c in todo if c["state"] == REPOINT and not (allow_repoint and (consented is None or
                                                                                    repoint_key(c) in consented))]
    tools = {agent: find_tool(tool) for agent, tool in AGENT_TOOLS.items()}
    # A REPOINT moves the marketplace from the location the member saw: it is re-read now, a different one is blocked
    # (not moved), and this same snapshot is the pre-state rollback restores.
    fresh = {}
    for comp in [c for c in todo if c["state"] == REPOINT and c not in blocked and c.get("current")]:
        snap = cli_snapshot(comp["id"], env, tools)
        if "error" in snap or snap.get("market") != norm_path(comp["current"]):
            blocked.append(comp)
        else:
            fresh[comp["id"]] = snap
    # A component that needs its marketplace (re)registered runs only after that prerequisite runs.
    blocked += [c for c in todo if c.get("requires") and (c["requires"] in {b["id"] for b in blocked}
                                                           or c["requires"] not in {t["id"] for t in todo})]
    # Retiring AIEWS waits for what replaces it: PASS already, or applied earlier in this same run (a failure
    # stops the run before it). So no agent is ever left without Project Persistence and memory hooks.
    # Memory conflicts (AIEWS changed copied memories later) are a review step, not a reason to keep AIEWS running.
    passed = {c["id"] for c in report["components"]
              if c["state"] == PASS or (c["id"] == "memory" and c["state"] == MANUAL)}
    while True:
        waiting, planned = {b["id"] for b in blocked}, {t["id"] for t in todo}
        late = [c for c in todo if c not in blocked and any(
            need not in passed and (need in waiting or need not in planned) for need in c.get("after", ()))]
        if not late:
            break
        blocked += late
    todo = [c for c in todo if c not in blocked]
    # Agent Memory is copied before any hook changes; the AIEWS plugins are retired after everything else.
    todo.sort(key=lambda c: 0 if c["id"] == "memory" else 2 if c["id"].startswith("legacy:") else 1)
    if not todo:
        return {"backup": None, "applied": [], "blocked": [c["id"] for c in blocked], "memory": None}
    require_unlinked_aiws(env)
    require_outside_legacy(env)
    if pending_path(env).is_file():
        pending = pending_path(env).read_text(encoding="utf-8").strip()
        raise SetupError(f"a previous apply or rollback did not finish (backup {pending}); "
                         f"run `rollback --backup {pending}` and resolve what it reports first")
    require_managed_home(env)
    state = load_state(env)
    backup = Backup(env)
    state_path = env.aiws / "state.json"
    backup.save(state_path)
    files = state.setdefault("files", {})
    version = canonical_version()
    applied = []
    claude_channel = str(env.aiws / "channels" / "claude")
    codex_channel = env.aiws / "channels" / "codex"
    # Recovery never splits across attempts: until this apply succeeds, or is rolled back, nothing else runs.
    guard_write(env, pending_path(env)).write_text(backup.id, encoding="utf-8")

    def write_tree(source: Path, target: Path):
        require_owned(target, files)
        backup.save(target)
        try:
            replace_dir(source, target)
            files[str(target)] = fingerprint(target)
        finally:
            backup.mark(target)

    # Snapshot every agent before anything changes (Claude reads a plugin in place from its channel).
    for comp in todo:
        for rec in records_of(comp):
            for path in settings_files(rec, env):
                backup.reference(path)
            pre = fresh.get(rec) or cli_snapshot(rec, env, tools)
            if "error" in pre:
                if comp["state"] != REPOINT:
                    raise SetupError(f"{rec}: inventory failed before changes: {pre['error']}")
                pre = {"market": None, "plugin": None, "broken": pre["error"]}  # an unreadable registration is not restorable
            # The original marketplace spelling for re-adding; for Antigravity a copy of the installed plugin to
            # reinstall (for an AIEWS plugin, the only rollback source besides its untouched channel).
            if rec.endswith(":codex"):
                backup.codex_home = str(env.codex)  # rollback must talk to this same Codex home
            backup.agents[rec] = {"pre": pre, "market_path": comp.get("current"),
                                  "previous_copy": backup.reference(env.gemini / "plugins" / plugin_of(rec))
                                  if rec.endswith(":antigravity") else None}
            backup.write()
    staging = {c["id"] for c in todo if "stage_channels" in c["actions"]}
    if staging:
        release = env.aiws / "releases" / version
        for name, source in (("claude", pkgs.claude), ("codex", pkgs.codex)):
            # Keep release trees and archives current for both distributions.
            target = release / name
            if fingerprint(target) != fingerprint(source):
                write_tree(source, target)
            archive = release / f"{PLUGIN}-{version}-{name}.zip"
            if fingerprint(archive) != pkgs.zips[name]:
                require_owned(archive, files)
                backup.save(archive)
                try:
                    shutil.copyfile(pkgs.codex.parent / name / f"{PLUGIN}.zip", archive)
                    files[str(archive)] = fingerprint(archive)
                finally:
                    backup.mark(archive)
            # Claude Code reads its plugin in place from its channel: updating another agent must never
            # rewrite it, so a channel changes only when one of its readers is being applied.
            if not CHANNEL_READERS[name] & staging:
                continue
            channel = env.aiws / "channels" / name
            if fingerprint(channel) != fingerprint(release / name):
                write_tree(release / name, channel)
    for comp in todo:
        cid = comp["id"]
        claude, codex, agy = tools["claude"], tools["codex"], tools["antigravity"]
        try:
            for action in comp["actions"]:
                if action == "write_core":
                    path = Path(comp["path"])
                    backup.save(path)
                    if linked_ancestor(path, env.home) or fingerprint(path) != comp.get("expected"):
                        raise SetupError(f"{path} changed since diagnosis; preserve and review it before installing")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    started = False
                    try:
                        if comp["state"] == MISSING:
                            with path.open("xb") as target, CANONICAL_CORE.open("rb") as source:
                                started = True
                                shutil.copyfileobj(source, target)
                        elif comp.get("composition"):
                            raw = path.read_bytes()
                            composition = adapter_composition(cid.split(":", 1)[1], env, raw)
                            if sha(raw) != comp.get("expected") or not composition or composition[0] != "previous":
                                raise SetupError(f"{path} changed since diagnosis; preserve and review it before installing")
                            bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
                            updated = bom + normalize(CANONICAL_CORE.read_bytes()).replace(b"\n", composition[2]) + composition[1]
                            started = True
                            path.write_bytes(updated)
                        else:
                            started = True
                            shutil.copyfile(CANONICAL_CORE, path)
                        files[str(path)] = sha(path.read_bytes())
                    finally:
                        if started:
                            backup.mark(path)
                elif action == "claude_remove":
                    must(run([claude, "plugin", "marketplace", "remove", MARKETPLACE], env), "claude marketplace remove")
                elif action == "claude_add":
                    must(run([claude, "plugin", "marketplace", "add", claude_channel, "--scope", "user", "--json"], env),
                         "claude marketplace add")
                elif action == "claude_refresh":
                    must(run([claude, "plugin", "marketplace", "update", MARKETPLACE], env), "claude marketplace update")
                elif action == "claude_install":
                    must(run([claude, "plugin", "install", plugin_id(cid), "--scope", "user", "--json"], env), "claude plugin install")
                    must(run([claude, "plugin", "update", plugin_id(cid), "--scope", "user"], env), "claude plugin update")
                elif action == "codex_remove":
                    must(run([codex, "plugin", "marketplace", "remove", MARKETPLACE, "--json"], env), "codex marketplace remove")
                elif action == "codex_add":
                    must(run([codex, "plugin", "marketplace", "add", str(codex_channel), "--json"], env), "codex marketplace add")
                elif action == "codex_install":
                    must(run([codex, "plugin", "add", plugin_id(cid), "--json"], env), "codex plugin add")
                elif action == "agy_install":
                    must(run([agy, "plugin", "install", str(codex_channel / plugin_of(cid))], env), "agy plugin install")
                elif action == "memory_migrate":
                    # Same function as the hooks: verified copy, never replaces a store. Data: never rolled back.
                    backup.memory = migrate_memory(env)
                    backup.write()
                elif action == "retire_legacy":
                    # Last, and only after the replacing AIWS components are in place (see the ordering above).
                    missing = [need for need in comp.get("after", ()) if need not in passed and need not in applied]
                    if missing:
                        raise SetupError(f"{cid}: AIEWS stays until {missing} are in place")
                    # Its Project Persistence hooks first, then the main plugin and its aiews-local marketplace.
                    for rec in sorted(comp["records"], key=is_main):
                        for cmd in converge(rec, {"market": None, "plugin": None}, env, tools, None, "registration"):
                            must(run(cmd, env), f"{rec}: {' '.join(cmd[1:])}")
                elif action == "companion_block":
                    write_companion(env, comp, backup, files)
        finally:
            # Recorded even when an action failed part-way, so rollback converges from what really happened. Every
            # snapshotted record sharing this agent's marketplace too (as rollback's run_phase does): registering the
            # marketplace changes the Project Persistence plugin's state before that component runs.
            shared = {(rec.split(":", 1)[1], market_of(rec)) for rec in records_of(comp)}
            for rec in list(backup.agents):
                if (rec.split(":", 1)[1], market_of(rec)) in shared:
                    post = cli_snapshot(rec, env, tools)
                    if "error" in post:  # one retry: a transient inventory failure must not strand recovery
                        post = cli_snapshot(rec, env, tools)
                    backup.agents[rec]["post"] = post
                    backup.write()
        for rec in records_of(comp):
            if "error" in backup.agents.get(rec, {}).get("post", {}):
                raise SetupError(f"{rec}: inventory failed after changes: {backup.agents[rec]['post']['error']}")
        applied.append(cid)
    if any(c.startswith("legacy:") for c in applied) and env.memory_db.is_file():
        # A session still running the AIEWS hooks may have saved while they were retired: add those memories too.
        try:
            late = migrate_memory(env)
            backup.memory = {**(backup.memory or late), "late_added": late["added"]}
        except SetupError as error:
            backup.memory = {**(backup.memory or {}), "late_error": str(error)}
        backup.write()
    state.update(version=version, source_head=report["facts"]["source_head"], last_backup=backup.id,
                 updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    guard_write(env, state_path).write_text(json.dumps(state, indent=2), encoding="utf-8")
    backup.mark(state_path)
    pending_path(env).unlink()
    return {"backup": backup.id, "applied": applied, "blocked": [c["id"] for c in blocked], "memory": backup.memory}


# ---------------------------------------------------------------- verify, rollback, report

def parse_live_response(output: str) -> tuple[bool, list[str], bool]:
    """Recognize the requested two-line answer; unrecognized CLI wrappers remain unknown."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    if len(lines) != 2:
        return False, [], False
    first = re.sub(r"^line\s*1\s*:\s*", "", lines[0], flags=re.IGNORECASE).strip().strip("`\"'")
    second = re.sub(r"^line\s*2\s*:\s*", "", lines[1], flags=re.IGNORECASE).strip()
    core = first.casefold() == "orchestrator approves first"
    if not core and first.casefold() != "none":
        return False, [], False
    if second.casefold() == "none":
        return core, [], True
    found = []
    for item in second.split(","):
        token = item.strip().strip("`\"'")
        match = re.fullmatch(r"(?:[a-z0-9][a-z0-9._-]*:)?([a-z0-9]+(?:-[a-z0-9]+)*)", token)
        if not match or match.group(1) not in SKILLS or match.group(1) in found:
            return core, found, False
        found.append(match.group(1))
    return core, found, True


def live_probe(agent: str, env: Env) -> dict:
    tool = find_tool(AGENT_TOOLS[agent])
    if not tool:
        return {"agent": agent, "result": UNAVAILABLE, "evidence": "not installed"}
    commands = {
        "claude": [tool, "-p", LIVE_PROMPT],
        "codex": [tool, "exec", "--skip-git-repo-check", "--sandbox", "read-only", LIVE_PROMPT],
        "antigravity": [tool, "-p", LIVE_PROMPT, "--mode", "plan", "--sandbox"],
    }
    if agent not in commands:
        return {"agent": agent, "result": UNKNOWN, "evidence": "no verified headless probe for this agent"}
    # An empty working directory keeps project instructions out of the probe. Agents may leave a helper
    # process inside it (seen with Codex on Windows), so a failed cleanup must not fail the check.
    cwd = Path(tempfile.mkdtemp(prefix="aiws-live-"))
    try:
        code, out, err = run(commands[agent], env, timeout=LIVE_TIMEOUT, cwd=cwd)
    finally:
        shutil.rmtree(cwd, ignore_errors=True)
    core, skills, recognizable = parse_live_response(out)
    result = UNKNOWN if code != 0 or not recognizable else (PASS if core and len(skills) == len(SKILLS) else "FAIL")
    if agent == "antigravity" and code == 0 and recognizable and core and not skills:
        result = "PARTIAL"
    return {"agent": agent, "result": result, "exit": code, "core_quoted": core, "skills_seen": skills,
            # Answers quote instructions, so only booleans are reported; errors are CLI diagnostics.
            "error": first_line(err or out) if code != 0 else (None if recognizable else "unrecognized stdout response format")}


def open_backups(env: Env) -> list[tuple[str, str | None]]:
    """(backup id, CODEX_HOME it changed) of every apply not rolled back yet, oldest first."""
    folder = env.aiws / "backups"
    found = []
    for manifest in sorted(folder.glob("*/manifest.json")) if folder.is_dir() else []:
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not data.get("rolled_back"):
            found.append((manifest.parent.name, data.get("codex_home")))
    return found


def rollback(env: Env, backup_id: str | None) -> list[dict]:
    """Return one apply to its pre-apply state.

    1. Preflight, changing nothing: every agent must be in the state this apply (or an earlier
       attempt of this rollback) left it, and every AIWS file unchanged since; otherwise refuse.
    2. Converge each agent's registration to its pre-apply snapshot, restore AIWS files, then
       refresh plugins that existed before. Each step re-reads the real state, so a rerun after a
       failure or interruption resumes safely.
    3. Verify every agent equals its pre-apply snapshot before declaring success."""
    require_unlinked_aiws(env)
    require_outside_legacy(env)
    backups = env.aiws / "backups"
    pending = pending_path(env)
    unfinished = pending.read_text(encoding="utf-8").strip() if pending.is_file() else None
    if backup_id and unfinished and backup_id != unfinished:
        raise SetupError(f"backup {unfinished} has an unfinished apply or rollback; roll it back first")
    if not backup_id:
        if pending.is_file():
            backup_id = pending.read_text(encoding="utf-8").strip()
        else:
            # Default: the most recent apply not yet rolled back, so repeated rollbacks unwind in order.
            manifests = sorted(backups.glob("*/manifest.json")) if backups.is_dir() else []
            candidates = [m.parent.name for m in manifests if not json.loads(m.read_text(encoding="utf-8")).get("rolled_back")]
            if not candidates:
                raise SetupError("no backup left to roll back")
            backup_id = candidates[-1]
    manifest_path = backups / backup_id / "manifest.json"
    if not manifest_path.is_file():
        raise SetupError(f"unknown backup {backup_id}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("rolled_back"):
        raise SetupError(f"backup {backup_id} was already rolled back on {manifest['rolled_back']}")
    # All or nothing, newest first, whatever home each apply changed: an older apply undone first could remove
    # what a newer one still relies on (Codex homes share one plugin cache).
    pending_backups = open_backups(env)
    if pending_backups and pending_backups[-1][0] != backup_id:
        newest, home = pending_backups[-1]
        raise SetupError(f"roll back the newest apply first: `{rollback_command(env, newest, home)}`; "
                         "rollbacks undo applies in reverse order, all of them; nothing was changed")
    if manifest.get("codex_home") and not same_path(manifest["codex_home"], env.codex):
        raise SetupError(f"backup {backup_id} changed the Codex home {manifest['codex_home']} (this run acts on "
                         f"{env.codex}); run `{rollback_command(env, backup_id, manifest['codex_home'])}`; "
                         "nothing was changed")
    tools = {agent: find_tool(tool) for agent, tool in AGENT_TOOLS.items()}
    agents = manifest.get("agents", {})
    seen = manifest.setdefault("rollback_seen", {})
    results: list[dict] = []

    def save():
        write_atomic(guard_write(env, manifest_path), json.dumps(manifest, indent=2).encode("utf-8"))

    def refuse(path: str, reason: str) -> list[dict]:
        """Preflight refusal: nothing has been changed."""
        return results + [{"path": path, "result": "SKIPPED", "reason": reason}]

    def record_residual(path: Path) -> None:
        residuals = manifest.setdefault("residuals", [])
        if str(path) not in residuals:
            residuals.append(str(path))
            try:
                save()
            except OSError:
                # The raised error still reports the path if metadata cannot be persisted.
                pass

    def verified_backup(entry: dict) -> Path:
        if not entry.get("copy") or entry.get("before") is None:
            raise SetupError("backup copy is missing")
        source = Path(entry["copy"])
        backup_files = (manifest_path.parent / "files").resolve()
        if not source.resolve().is_relative_to(backup_files) or linked_ancestor(source, env.aiws):
            raise SetupError(f"backup copy {source} is linked or outside this backup")
        if source.is_dir() and any(is_link(Path(folder) / name)
                                   for folder, dirs, names in walk(source) for name in dirs + names):
            raise SetupError(f"backup copy {source} contains a link")
        if fingerprint(source) != entry["before"]:
            raise SetupError(f"backup copy {source} is missing or differs from the recorded original")
        return source

    def restore_copy(entry: dict, path: Path) -> None:
        guard_write(env, path)
        source = verified_backup(entry)
        staging = Path(tempfile.mkdtemp(prefix=f".{path.name}.restore-", dir=path.parent))
        candidate, retired = staging / "new", staging / "previous"
        failure = None
        try:
            shutil.copytree(source, candidate) if source.is_dir() else shutil.copy2(source, candidate)
            if fingerprint(candidate) != entry["before"]:
                raise SetupError(f"staged copy for {path} differs from the recorded original")
            verified_backup(entry)
            if linked_ancestor(path, env.home) or fingerprint(path) != entry["after"]:
                raise SetupError(f"{path} changed during rollback; preserve and review it")
            if candidate.is_dir():
                if path.exists():
                    path.rename(retired)
                    try:
                        candidate.rename(path)
                    except BaseException:
                        try:
                            retired.rename(path)
                        except OSError as error:
                            record_residual(retired)
                            raise SetupError(f"{path} could not be restored; previous destination retained at {retired}: {error}") from error
                        raise
                    try:
                        shutil.rmtree(retired)
                    except OSError as error:
                        record_residual(retired)
                        raise SetupError(f"{path} was restored but cleanup failed; review the possibly incomplete previous destination at {retired}: {error}") from error
                else:
                    candidate.rename(path)
            else:
                os.replace(candidate, path)
        except BaseException as error:
            failure = error
            raise
        finally:
            # A failed directory swap may leave the only current copy in `previous`.
            if not retired.exists():
                try:
                    shutil.rmtree(staging)
                except OSError as error:
                    if not isinstance(error, FileNotFoundError) or staging.exists() or is_link(staging):
                        record_residual(staging)
                        detail = f"cleanup failed; review staging residue at {staging}: {error}"
                        if failure is not None:
                            detail = f"{failure}; {detail}"
                        raise SetupError(detail) from error

    # 1. Preflight.
    for cid, record in agents.items():
        now = cli_snapshot(cid, env, tools)
        expected = seen.get(cid, record.get("post"))
        if "error" in now:
            return refuse(cid, f"cannot read current agent state: {now['error']}")
        if now == record["pre"]:
            continue  # never reached by the apply, or already restored
        if expected is None or "error" in expected:
            return refuse(cid, "the apply did not record this agent's resulting state; restore it manually "
                               f"to {record['pre']} with the agent's CLI")
        if now != expected:
            return refuse(cid, "agent state changed after apply; undo it manually with the agent's CLI")
    plan = []
    for entry in manifest["entries"]:
        now = fingerprint(Path(entry["path"]))
        if now == entry.get("before"):
            plan.append((entry, False))
        elif "after" in entry and now == entry["after"]:
            plan.append((entry, True))
        elif "after" not in entry:
            return refuse(entry["path"], f"apply was interrupted here; compare with the backup copy {entry['copy']}")
        else:
            return refuse(entry["path"], "changed after apply; restore it manually from the backup copy "
                                         f"{entry['copy'] or '(did not exist before)'}")
    for entry, restore in plan:
        if restore and entry["existed"]:
            try:
                verified_backup(entry)
            except SetupError as error:
                return refuse(entry["path"], str(error))
    # A block written inside another owner's file: the exact segment written must still be its one marked span, at
    # whole lines, to put the exact segment it replaced back; or the file is as before the apply (or as an earlier
    # attempt of this rollback left it, or meant to leave it). An edited marker line is never matched inside the line.
    blocks = []
    for block in manifest.get("blocks", []):
        path = Path(block["path"])
        try:
            text = None if linked_ancestor(path, env.home) else read_soul(path)
        except (SetupError, OSError):
            text = None
        if text is not None and companion_written(text, block):
            blocks.append((block, True))
        elif text is not None and fingerprint(path) in {block["before"], block.get("restored"), block.get("restoring")} - {None}:
            blocks.append((block, False))
        else:
            return refuse(block["path"], "the AIWS Head of Engineering block changed after apply (or the file is "
                                         "missing or linked); restore it by hand, compare with the reference copy "
                                         f"{block['copy']}")

    def order(item) -> tuple:
        # The retired AIEWS plugins come back first (main plugin and marketplace, then its hooks), so no session
        # is left without hooks; then AIWS leaves: Project Persistence before the main component removes the
        # marketplace.
        if kind_of(item[0]).startswith("legacy-"):
            return (0, not is_main(item[0]))
        return (1, is_main(item[0]))

    def run_phase(phase: str) -> bool:
        for cid, record in sorted(agents.items(), key=order):
            for cmd in converge(cid, record["pre"], env, tools, record.get("previous_copy"), phase,
                                record.get("market_path")):
                code, out, err = run(cmd, env)
                # Both plugins of one agent share its marketplace: record every one of them after each command.
                for other in agents:
                    if other == cid or other.split(":", 1)[1] == cid.split(":", 1)[1]:
                        seen[other] = cli_snapshot(other, env, tools)
                save()
                if code != 0:
                    results.append({"path": f"{cid}: {' '.join(cmd[1:])}", "result": "FAILED", "reason": first_line(err or out)})
                    return False
                results.append({"path": f"{cid}: {' '.join(cmd[1:])}", "result": "UNDONE"})
        return True

    # 2. Converge registration, restore AIWS files (state.json last), refresh. The guard goes first so an
    # interrupted or failed rollback always blocks new applies until it is resumed.
    guard_write(env, pending_path(env)).write_text(backup_id, encoding="utf-8")
    try:
        ok = run_phase("registration")
        if ok:
            for block, restore in blocks:
                path = Path(block["path"])
                if not restore:
                    results.append({"path": str(path), "result": "ALREADY"})
                    continue
                text = read_soul(path)
                where = companion_written(text, block)
                if linked_ancestor(path, env.home) or not where:
                    raise SetupError(f"{path} changed during rollback; compare it with the reference copy {block['copy']}")
                # Only that segment: whatever else changed in the file since the apply stays as it is now. The intended
                # result is recorded first, so a resumed rollback recognizes it.
                data = companion_restored(text, block, where).encode("utf-8")
                block["restoring"] = sha(data)
                save()
                write_atomic(guard_write(env, path), data, expected=sha(text.encode("utf-8")), root=env.home)
                block["restored"] = fingerprint(path)
                save()
                results.append({"path": str(path), "result": "RESTORED"})
            state_path = env.aiws / "state.json"
            for entry, restore in sorted(plan, key=lambda item: same_path(item[0]["path"], state_path)):
                path = Path(entry["path"])
                if not restore:
                    results.append({"path": str(path), "result": "ALREADY"})
                    continue
                if linked_ancestor(path, env.home):
                    raise SetupError(f"{path} is now reached through a link; restore it manually from {entry['copy']}")
                if fingerprint(path) != entry["after"]:  # changed since preflight
                    raise SetupError(f"{path} changed during rollback; restore it manually from {entry['copy']}")
                if entry["existed"]:
                    restore_copy(entry, path)
                elif guard_write(env, path).is_dir():
                    shutil.rmtree(path)
                elif path.exists():
                    path.unlink()
                if fingerprint(path) != entry["before"]:
                    raise SetupError(f"{path} did not match its pre-install copy after restore; compare with {entry['copy']}")
                results.append({"path": str(path), "result": "RESTORED"})
            ok = run_phase("refresh")
    except (SetupError, OSError) as error:
        results.append({"path": "rollback", "result": "FAILED", "reason": str(error)})
        ok = False
    # 3. Verify.
    if ok:
        for cid, record in agents.items():
            now = cli_snapshot(cid, env, tools)
            target = {k: v for k, v in record["pre"].items() if k != "broken"}
            if now != target:
                results.append({"path": cid, "result": "FAILED", "reason": f"state after rollback {now} differs from {target}"})
                ok = False
    if ok:
        manifest["rolled_back"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        save()
        if pending_path(env).is_file() and pending_path(env).read_text(encoding="utf-8").strip() == backup_id:
            pending_path(env).unlink()
    remaining = [b for b in open_backups(env) if b[0] != backup_id] if ok else []
    if remaining:
        newest, home = remaining[-1]
        shared = any(rec.endswith(":codex") for rec in agents) and codex_cache_shared(env)
        results.append({"path": newest, "result": "NEXT", "reason": (
            f"continue with `{rollback_command(env, newest, home)}` until every apply is undone"
            + ("; until then a Codex home sharing this plugin cache may list AIWS without its files" if shared else ""))})
    if manifest.get("memory"):
        results.append({"path": manifest["memory"]["store"], "result": "REFERENCE",
                        "reason": "Agent Memory is data and is never rolled back: this store is kept; the AIEWS "
                                  "store was only read and is unchanged"})
    for ref in manifest.get("references", []):
        if ref["copy"]:
            results.append({"path": ref["path"], "result": "REFERENCE", "reason": f"pre-apply copy kept at {ref['copy']}"})
    for path in manifest.get("residuals", []):
        results.append({"path": path, "result": "REFERENCE", "reason": "review retained rollback residue manually"})
    return results


def init_project(repo: Path) -> list[str]:
    """Ensure `project/context.md` (with `active_plan: none`) and `project/plans/` exist; never overwrite.

    Git keeps no empty directories, so an empty `plans/` receives a `.gitkeep`. Links are refused."""
    repo = repo.resolve()
    if not (repo / ".git").exists():
        raise SetupError(f"{repo} is not the root of a Git repository")
    for rel in ("project", "project/plans", "project/context.md", "project/plans/.gitkeep"):
        if is_link(repo / rel):
            raise SetupError(f"{repo / rel} is a link; AIWS never writes through links")
    actions = []
    for rel in ("project", "project/plans"):
        path = repo / rel
        if path.exists() and not path.is_dir():
            raise SetupError(f"{path} exists and is not a directory; review it manually")
        if not path.exists():
            path.mkdir()
            actions.append(f"created {rel}/")
    context = repo / "project" / "context.md"
    if not context.exists():
        with context.open("xb") as handle:
            handle.write(CONTEXT_TEMPLATE.format(name=repo.name).encode("utf-8"))
        actions.append("created project/context.md (active_plan: none)")
    plans = repo / "project" / "plans"
    if not any(plans.iterdir()):
        (plans / ".gitkeep").open("xb").close()
        actions.append("created project/plans/.gitkeep")
    return actions or ["already initialized; nothing changed"]


def project_check(repo: Path) -> tuple[int, str]:
    """The shared read-only verifier of the Project Persistence core."""
    core = REPO / "deployment" / "continuity" / CONTINUITY / "hooks" / "aiws_continuity.py"
    done = subprocess.run([sys.executable, "-B", str(core), "check", str(repo)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL)
    return done.returncode, (done.stdout + done.stderr).strip()


def table_lines(components: list[dict]) -> list[str]:
    return ["| Component | State | Evidence |", "|---|---|---|"] + \
        [f"| {c['id']} | {c['state']} | {c['evidence'].replace('|', '/')} |" for c in components]


def memory_line(memory: dict) -> str:
    return (f"Agent Memory: {memory['result']}; before (AIEWS `{memory.get('legacy_store')}`): "
            f"{memory_brief(memory.get('before'))}; after (`{memory['store']}`): "
            f"{memory_brief(memory.get('after'))}" + (f", copy sha256 {memory['after']['copy_sha256'][:16]}"
                                                      if (memory.get('after') or {}).get('copy_sha256') else "")
            + (f"; added later: {memory['late_added']}" if memory.get("late_added") else "")
            + (f"; late merge failed: {memory['late_error']}" if memory.get("late_error") else "") + ".")


def markdown(report: dict, extra: dict, title: str | None = None) -> str:
    facts = report["facts"]
    lines = [title or f"# AIWS {facts['aiws_version']} installation report", "",
             f"- System: {facts['os']}; Python {facts['python']}",
             f"- Source: `{facts['source']}` at `{facts['source_head'][:12]}`",
             f"- AIWS home: `{facts['aiws_home']}`" + (f" (redirected root `{facts['isolated_root']}`; native CLI state may remain outside it)" if facts["isolated_root"] else ""),
             *([f"- AIEWS home (read-only): `{facts['legacy_home']}`"] if facts.get("legacy_home") else []),
             *([f"- Acting on CODEX_HOME: `{facts['codex_home']}`"] if facts.get("codex_home") else []),
             *([f"- Codex homes: " + ", ".join(f"`{h}`" for h in facts["codex_homes"])] if facts.get("codex_homes") else []),
             "", *table_lines(report["components"])]
    if extra.get("apply"):
        a = extra["apply"]
        lines += ["", f"Applied: {', '.join(a['applied']) or 'nothing'}. Blocked (awaiting consent or a prerequisite, "
                      f"see Evidence): {', '.join(a['blocked']) or 'none'}."]
        if a.get("memory"):
            lines += [memory_line(a["memory"])]
        if a["backup"]:
            command = f"{SETUP} rollback --backup {a['backup']}" + \
                (f" --root {shell_quote(facts['isolated_root'])}" if facts["isolated_root"] else "")
            if facts.get("codex_home"):
                command = with_codex_home(facts["codex_home"], command)
            lines += [f"Recovery: `{command}`. Restart agent sessions after rollback."]
    if extra.get("live"):
        lines += ["", "| Live check | Result | Evidence |", "|---|---|---|"]
        lines += [f"| {p['agent']} | {p['result']} | core quoted: {p.get('core_quoted')}; skills: {len(p.get('skills_seen', []))}/{len(SKILLS)} |"
                  for p in extra["live"]]
    attention = [c for c in report["components"] if c["state"] in {CONFLICT, UNKNOWN, REPOINT, MANUAL, FAIL}]
    if attention:
        lines += ["", "Needs attention:"] + [f"- **{c['id']}** ({c['state']}): {c['evidence']}" for c in attention]
    lines += ["", "Structural PASS means installed bytes match the package. A live check provides limited "
              "evidence from an agent response; it does not verify tool events or instruction provenance. "
              "Start new agent sessions after an install or update."]
    return "\n".join(lines) + "\n"


def public(report: dict) -> dict:
    result = {k: v for k, v in report.items() if not k.startswith("_")}
    if "components" in result:
        result["components"] = [public(c) for c in result["components"]]
    return result


def plan_of(report: dict) -> list[dict]:
    return [{"id": c["id"], "state": c["state"], "actions": c["actions"], "consent": c["consent"]}
            for c in report["components"] if c["state"] in ACTIONABLE]


def codex_targets(env: Env, agents: list[str]) -> list[tuple[Env, list[str]]]:
    """(Env, agents) per Codex home: the system home first, with CODEX_HOME explicit (Codex and Orca sessions export
    their own), for every agent; then each other Codex home (Orca's managed account homes), for Codex only."""
    system = scoped_env(env, env.home / ".codex")
    others = [home for home in codex_homes(env) if not same_path(home, system.codex)] if "codex" in agents else []
    return [(system, agents)] + [(scoped_env(env, home), ["codex"]) for home in others]


def plan_homes(env: Env, agents: list[str], orca_bot: str | None, say=lambda text: None,
               title: str | None = None) -> list[dict]:
    """The plan of every Codex home, as the member reviews it before anything is written (`plan` and `install`): each
    REPOINT with the source it would move, per home."""
    plans = []
    for number, (target, names) in enumerate(codex_targets(env, agents)):
        report = detect(target, names, orca_bot)
        report["_pkgs"].close()
        plans.append({"codex_home": str(target.codex), "agents": names, "facts": report["facts"],
                      "components": report["components"], "plan": plan_of(report)})
        say(markdown(report, {}, title=title if not number else
                     f"## Plan for the Codex home `{target.codex}` ({', '.join(names)})"))
    return plans


def removed_channel_leftovers(env: Env) -> list[dict]:
    """What an earlier AIWS left for a channel it no longer supports (OpenCode, removed in 0.9.400), read-only.

    `plan` lists it as an optional cleanup for the member to approve and do by hand; nothing here is written, moved or
    deleted, and neither `plan` nor `install` acts on it. Two kinds: paths under `~/.config/opencode` that `state.json`
    still records (inert: setup never reads them for a path it manages), each with whether it still exists; and
    `opencode/` folders left inside an `aiws-continuity` folder: under `channels/` (the active channel, which the next
    install replaces) or under `releases/` (a kept earlier release, which install leaves as it is)."""
    found: list[dict] = []
    base = env.home / ".config" / "opencode"
    for key in sorted(load_state(env).get("files", {})):
        path = Path(key)
        if same_path(path, base) or any(same_path(parent, base) for parent in path.parents):
            found.append({"channel": "opencode", "kind": "state-entry", "path": key, "exists": path.exists()})
    for where in ("channels", "releases"):
        folder = env.aiws / where
        if folder.is_dir():
            for plugin in sorted(folder.rglob(CONTINUITY)):
                old = plugin / "opencode"
                if old.is_dir() and not old.is_symlink():
                    kind = "channel-folder" if where == "channels" else "release-folder"
                    found.append({"channel": "opencode", "kind": kind, "path": str(old), "exists": True})
    return found


def leftovers_markdown(items: list[dict]) -> str:
    if not items:
        return ""
    lines = ["## Optional cleanup: removed channel OpenCode", "",
             "AIWS no longer supports OpenCode (0.9.400). These are leftovers of an earlier install. `plan` and "
             "`install` change none of them; remove them by hand only if you want to (see the 0.9.400 release note).",
             "", "| Kind | Path | Exists |", "|---|---|---|"]
    lines += [f"| {i['kind']} | `{i['path']}` | {'yes' if i['exists'] else 'no'} |" for i in items]
    lines += ["", "`state-entry`: recorded in `state.json`, inert. `channel-folder`: in the active channel, replaced "
                  "by the next install. `release-folder`: under `releases/`; install re-prepares only the current "
                  "version's folder, so an earlier release's stays."]
    return "\n".join(lines) + "\n"


def human_steps(env: Env, verify: list[dict], applies: list[dict]) -> list[str]:
    """What only the member can do after an install, in plain words; only the lines that apply."""
    steps: list[str] = []
    add = lambda text: None if text in steps else steps.append(text)
    again = f"`{setup_command(env)}`"
    comps = [c for v in verify for c in v["components"]]
    told = set()  # Codex homes already told to run install again
    for home in [h for c in comps if c["id"] == "trust:codex" for h in c.get("homes", []) if not h["trusted"]]:
        note = home["note"][len(home["home"]) + 2:] if home["note"].startswith(home["home"] + ": ") else home["note"]
        if "not trusted" in note:
            orca = env.orca_accounts and same_path(Path(home["home"]).parent.parent, env.orca_accounts)
            where = "a Codex terminal in Orca" if orca else \
                f"a Codex session in that home (`{with_codex_home(home['home'], 'codex')}`)"
            add(f"Codex home `{home['home']}`: open {where}, type `/hooks`, trust the `{CONTINUITY}` hooks, then run "
                f"{again} again.")
            told.add(os.path.normcase(home["home"]))
        else:
            add(f"Codex home `{home['home']}`: {note}")
    if any(c["id"] == "plugin:codex" and c["state"] != UNAVAILABLE for c in comps):
        add("When Codex asks whether to trust this folder, trust it.")
    if any(a["backup"] for a in applies):
        add("Restart the agent sessions that were open during the install: only new sessions load what it installed.")
    for c in comps:
        if c["id"] == "orca-head-of-engineering" and c["state"] == MANUAL:
            add("Tell your agent which Orca bot should be your Head of Engineering (`--orca-bot <name>`; bots: "
                f"{', '.join(c.get('bots', []))}), or `--orca-bot none`.")
        elif c["state"] == REPOINT:
            add(f"{c['id']}: {c['consent']} If you agree, run {again} again with `--allow-repoint`.")
        elif c["state"] == CONFLICT:
            add(f"{c['id']} (left untouched): {c['evidence']}")
        elif c["state"] == MANUAL and c["id"] != "trust:codex":
            add(f"{c['id']}: {c['evidence']}")
    for v in verify:  # e.g. a home sharing a plugin cache whose AIEWS retirement waited for another home
        left = [c["id"] for c in v["components"] if c["state"] in (MISSING, UPDATE)]
        if left and os.path.normcase(v["codex_home"]) not in told:
            add(f"Run {again} again for CODEX_HOME `{v['codex_home']}`: {', '.join(left)} still waited for another "
                "home or step in this run.")
    return steps


def install(env: Env, agents: list[str], orca_bot: str | None, allow_repoint: bool, say=lambda text: None,
            result: dict | None = None) -> dict:
    """Plan, apply and verify for every detected agent and every Codex home, then the steps only the member can do.

    1. Preflight: every Codex home is detected and its plan printed before any write; `--allow-repoint` covers only
       the REPOINTs shown there (each apply rechecks: a different current location is blocked, not moved).
    2. The system home first, with CODEX_HOME explicit (Codex and Orca sessions export their own), then each other
       Codex home with `--agents codex`, then the system home again: homes sharing one plugin cache retire AIEWS
       only once all of them have AIWS. While the last pass still applied something, one more Codex round (at most).
    3. A structural verify per home. Each apply keeps its own backup; a failing apply stops the run with its PENDING
       guard. `result` (filled in place) keeps the completed passes for the caller's recovery message."""
    result = {} if result is None else result
    result.update(plans=[], applies=[], verify=[])
    if pending_path(env).is_file():
        pending = pending_path(env).read_text(encoding="utf-8").strip()
        raise SetupError(f"a previous apply or rollback did not finish (backup {pending}); nothing was changed")
    require_outside_legacy(env)
    require_managed_home(env)
    result["started"] = True  # from here on, a PENDING guard can only be this run's
    system = scoped_env(env, env.home / ".codex")
    plan_title = f"# AIWS {canonical_version()} install: plan"
    plan_lines = []
    plans = plan_homes(env, agents, orca_bot, plan_lines.append, plan_title)
    if any(registration_conflicts(p) for p in plans):
        for line in plan_lines:
            say(line)
        say("Result: resolve the conflicting plugin registrations before installing. Nothing was changed.")
        result.update(plans=[public(p) for p in plans], exit=2, steps=human_steps(env, plans, []),
                      check={"verify": [], "rollback": []}, _registration_conflict=True)
        return result
    if "codex" in agents and find_tool("codex") and not system.codex.exists() and not is_link(system.codex):
        # Codex refuses a CODEX_HOME that does not exist and creates this one on first run anyway.
        guard_write(env, system.codex).mkdir(parents=True)
        say(f"Created the empty system Codex home `{system.codex}` (Codex creates it on first run), so its plugins can "
            "be registered in this run.\n")
        plan_lines.clear()
        plans = plan_homes(env, agents, orca_bot, plan_lines.append, plan_title)
    for line in plan_lines:
        say(line)
    homes = codex_targets(env, agents)
    # Consent to REPOINT binds to the source each home's plan showed; every pass re-detects its home right before it
    # applies (the first system pass included), so a source that changed since is blocked, not moved.
    result["plans"] = [public(p) for p in plans]
    consented = {os.path.normcase(p["codex_home"]): {repoint_key(c) for c in p["components"] if c["state"] == REPOINT}
                 for p in result["plans"]}
    say("## Apply\n")

    def run_pass(target: Env, names: list[str]) -> dict:
        report = detect(target, names, orca_bot)
        try:
            if conflicts := registration_conflicts(report):
                raise SetupError("; ".join(c["evidence"] for c in conflicts))
            done = apply(target, report, allow_repoint, consented.get(os.path.normcase(str(target.codex)), set()))
        finally:
            report["_pkgs"].close()
        result["applies"].append({"codex_home": str(target.codex), "agents": names, **done})
        say(f"- CODEX_HOME `{target.codex}`, {', '.join(names)}: applied {', '.join(done['applied']) or 'nothing'}; "
            f"blocked {', '.join(done['blocked']) or 'none'}" + (f"; backup `{done['backup']}`" if done["backup"] else "")
            + (f". {memory_line(done['memory'])}" if done.get("memory") else "."))
        return done

    for target, names in homes + ([(system, ["codex"])] if len(homes) > 1 else []):
        done = run_pass(target, names)
    if len(homes) > 1 and done["applied"]:  # one more Codex round, at most: the last pass unblocked something
        for target, _ in homes[1:] + [(system, None)]:
            run_pass(target, ["codex"])
    say("\n## Verify (structural)\n")
    for target, names in homes:
        report = detect(target, names, orca_bot)
        report["_pkgs"].close()
        result["verify"].append({"codex_home": str(target.codex), "agents": names, **public(report)})
        say("\n".join([f"CODEX_HOME `{target.codex}`, {', '.join(names)}:", "", *table_lines(report["components"])]) + "\n")
    comps = [c for v in result["verify"] for c in v["components"]]
    result["exit"] = 0 if {c["state"] for c in comps} <= {PASS, UNAVAILABLE, MANUAL} else 2
    result["steps"] = human_steps(env, result["verify"], result["applies"])
    flags = (f" --orca-bot {shell_quote(orca_bot)}" if orca_bot else "") + root_flag(env)
    result["check"] = {"verify": [with_codex_home(target.codex, f"{SETUP} verify" + (
                           "" if names == list(AGENT_TOOLS) else f" --agents {','.join(names)}") + flags)
                                  for target, names in homes],
                       "rollback": install_rollbacks(env, result)}
    lines = ["Result: " + ("installed (exit 0)." if result["exit"] == 0 else
                           "not complete (exit 2): see the rows that are not PASS, UNAVAILABLE or MANUAL."),
             "", "## Steps only you can do", "", *([f"- {s}" for s in result["steps"]] or ["- None."]),
             "", "## How to check", "",
             "- Each of these exits 0 (structural; live checks only with `verify --live`, which asks the agents and "
             "uses quota):", *[f"  - `{command}`" for command in result["check"]["verify"]]]
    if result["check"]["rollback"]:
        lines += ["- To undo this install, run in this order:",
                  *[f"  {i}. `{command}`" for i, command in enumerate(result["check"]["rollback"], 1)]]
    say("\n".join(lines) + "\n")
    return result


def install_rollbacks(env: Env, result: dict) -> list[str]:
    """This install's rollbacks, newest first, each with the CODEX_HOME its backup recorded. An unfinished apply of
    this run (its PENDING guard) comes first."""
    recorded = dict(open_backups(env))
    backups = [a["backup"] for a in result.get("applies", []) if a.get("backup")]
    pending = pending_path(env).read_text(encoding="utf-8").strip() if pending_path(env).is_file() else None
    if pending and result.get("started") and pending not in backups:
        backups.append(pending)
    return [rollback_command(env, backup, recorded.get(backup)) for backup in reversed(backups) if backup in recorded]


def save_report(env: Env, command: str, text: str):
    require_unlinked_aiws(env)
    require_outside_legacy(env)
    if command == "verify" and not managed_home(env):
        return  # verification still reports structural results on stdout without writing to this home
    require_managed_home(env)
    reports = guard_write(env, env.aiws / "reports")
    reports.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    guard_write(env, reports / f"{stamp}-{command}.md").write_text(text, encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("detect", "plan", "apply", "verify", "rollback", "init", "check", "install"))
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="init/check: repository root (default: cwd)")
    parser.add_argument("--root", type=Path, help="redirect setup-owned paths; native CLI state may remain outside this root")
    parser.add_argument("--agents", default=",".join(AGENT_TOOLS), help="comma-separated subset of " + ",".join(AGENT_TOOLS))
    parser.add_argument("--yes", action="store_true", help="required by apply: the plan was reviewed")
    parser.add_argument("--allow-repoint", action="store_true", help="consent to move AIWS marketplaces to the stable channel")
    parser.add_argument("--live", action="store_true", help="verify: run fresh headless agent sessions (uses quota)")
    parser.add_argument("--backup", help="rollback: backup id (default: latest)")
    parser.add_argument("--orca-bot", help="the Orca bot that becomes your Head of Engineering (name, any case), "
                                           "or none; without it only bots that already have the block are checked")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    agents = [a for a in args.agents.split(",") if a]
    if any(a not in AGENT_TOOLS for a in agents):
        parser.error(f"unknown agent in --agents; choose from {', '.join(AGENT_TOOLS)}")
    if args.command in ("init", "check"):
        try:
            if args.command == "init":
                legacy_env = Env(None, prepare=False)
                for path in (Path(args.repo).resolve(), Path(args.repo).resolve() / "project"):
                    guard_write(legacy_env, path)
                print("\n".join(init_project(args.repo)))
        except (SetupError, OSError) as error:
            print(f"ERROR: {error}", file=sys.stderr)
            return 1
        code, text = project_check(args.repo)
        print(text)
        return code
    env = Env(args.root, prepare=False)
    partial: dict = {}  # install: the passes completed so far, for the recovery message
    try:
        if args.command in ("install", "apply", "verify"):
            require_outside_legacy(env)
        if args.command in ("install", "apply"):
            require_managed_home(env)
        if args.command in ("detect", "rollback"):
            env.prepare_root()
        if args.command == "rollback":
            results = rollback(env, args.backup)
            print(json.dumps(results, indent=2) if args.json else "\n".join(
                f"{r['result']}: {r['path']}" + (f" — {r['reason']}" if r.get("reason") else "") for r in results))
            return 2 if any(r["result"] in ("SKIPPED", "FAILED") for r in results) else 0
        if args.command == "apply" and not args.yes:
            parser.error("apply changes the installation: review `plan` first, then pass --yes")
        if args.command == "install":
            if args.live:
                parser.error("install verifies structurally; run `verify --live` separately, with consent")
            chunks = []

            def say(text):
                chunks.append(text)
                if not args.json:
                    print(text, flush=True)
            result = install(env, agents, args.orca_bot, args.allow_repoint, say, partial)
            if not result.get("_registration_conflict"):
                save_report(env, "install", "\n".join(chunks) + "\n")
            if args.json:
                print(json.dumps(public(result), indent=2))
            return result["exit"]
        if args.command == "plan":
            # The same per-home preflight as install: every REPOINT the member may consent to, with its source.
            chunks = []
            plans = plan_homes(env, agents, args.orca_bot, chunks.append)
            top = {k: v for k, v in public(plans[0]).items() if k not in ("codex_home", "agents")}
            leftovers = removed_channel_leftovers(env)  # optional cleanup: listed, never acted on
            chunks += [leftovers_markdown(leftovers)] if leftovers else []
            print(json.dumps({**top, "plans": [public(p) for p in plans], "optional_cleanup": leftovers}, indent=2) if args.json
                  else "\n".join(chunks))
            states = {c["state"] for p in plans for c in p["components"]}
            return 0 if states <= {PASS, UNAVAILABLE, MANUAL} else 2
        report = detect(env, agents, args.orca_bot)
        extra = {}
        try:
            if args.command == "apply":
                if env.root and not env.codex.exists() and "codex" in agents and not registration_conflicts(report):
                    env.prepare_root()
                    report["_pkgs"].close()
                    report = detect(env, agents, args.orca_bot)
                extra["apply"] = apply(env, report, args.allow_repoint)
                if not registration_conflicts(report):
                    report["_pkgs"].close()
                    report = detect(env, agents, args.orca_bot)
            if args.command == "verify" and args.live:
                extra["live"] = [live_probe(a, env) for a in agents]
        finally:
            report["_pkgs"].close()
        text = markdown(report, extra)
        if args.command == "verify" or (args.command == "apply" and not registration_conflicts(report)):
            save_report(env, args.command, text)
        print(json.dumps({**public(report), **extra}, indent=2) if args.json else text)
        states = {c["state"] for c in report["components"]}
        live_ok = all(p["result"] in (PASS, UNAVAILABLE) for p in extra.get("live", []))
        # MANUAL (Codex hook trust) stays under "Needs attention" but is not an installation failure.
        return 0 if states <= {PASS, UNAVAILABLE, MANUAL} and live_ok else 2
    except (SetupError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        if args.command == "apply" and pending_path(env).is_file():
            print("Recovery: run `python -B deployment/setup/aiws_setup.py rollback` "
                  "with the same --root, if used; review any skipped paths and backup copies.", file=sys.stderr)
        if args.command == "install":
            # This run's completed passes and its unfinished apply, newest first; or a guard left by an earlier run.
            undo = install_rollbacks(env, partial) if partial.get("started") else []
            if not undo and pending_path(env).is_file():
                pending = pending_path(env).read_text(encoding="utf-8").strip()
                undo = [rollback_command(env, pending, dict(open_backups(env)).get(pending))]
            if undo:
                print("Recovery: run these rollbacks in this order, then any rollback they list as NEXT; review any "
                      "skipped paths and backup copies:\n" + "\n".join(f"  {i}. `{command}`"
                                                                     for i, command in enumerate(undo, 1)), file=sys.stderr)
            if args.json:
                print(json.dumps({"error": str(error), "applies": partial.get("applies", []), "rollback": undo}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
