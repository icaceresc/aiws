"""A.I.W.S. setup engine: detect, plan, apply, verify, report and roll back an installation.

Python 3.9+ standard library only. Changes go through official agent CLIs or AIWS-owned
files, are backed up before they happen and are recorded for rollback. Unknown user content
is reported, never overwritten. `--root DIR` redirects setup-owned paths, not all CLI state.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CANONICAL_CORE = REPO / "worker" / "aiws-worker.md"
FINGERPRINTS = REPO / "worker" / "core_fingerprints.json"
SKILLS = ("aiws-orchestration", "data-science", "data-dictionary",
          "presentation-design", "data-analysis", "data-engineering", "skill-engineering", "aiws-development", "aiws-infrastructure", "aiws-cybersecurity")
V083_SKILLS = ("ai-work-system-orchestrator", "semantic-data-dictionary", "model-development")
CANDIDATE_LEGACY_SKILLS = ("development", "infrastructure", "cybersecurity")
LEGACY_SKILLS = V083_SKILLS + CANDIDATE_LEGACY_SKILLS
MARKETPLACE = "aiws-local"
PLUGIN = "ai-work-system"
PLUGIN_ID = f"{PLUGIN}@{MARKETPLACE}"
# Project Persistence: a separate hook plugin in the same aiws-local channels, so the ChatGPT archive and the main
# plugin stay hook-free and each agent can disable it on its own (`continuity:*` components).
CONTINUITY = "aiws-continuity"
CONTINUITY_ID = f"{CONTINUITY}@{MARKETPLACE}"
OPENCODE_ENTRY = "aiws-continuity.js"
CLI_COMPONENTS = {f"{kind}:{agent}" for kind in ("plugin", "continuity") for agent in ("claude", "codex", "antigravity")}
AGENT_TOOLS = {"codex": "codex", "claude": "claude", "antigravity": "agy", "opencode": "opencode"}
CLI_TIMEOUT = 180
LIVE_TIMEOUT = 420
LIVE_PROMPT = (
    "A.I.W.S. installation check. Do not use any tool and do not read any file. "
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
CONFLICT, UNKNOWN, UNAVAILABLE, MANUAL = "CONFLICT", "UNKNOWN", "UNAVAILABLE", "MANUAL"
ACTIONABLE = {MISSING, UPDATE, REPOINT}


class SetupError(Exception):
    pass


# ---------------------------------------------------------------- environment

class Env:
    """Resolved homes. Agent binaries always come from the real environment."""

    def __init__(self, root: Path | None):
        self.root = root.resolve() if root else None
        self.vars = dict(os.environ)
        if self.root:
            home = self.root / "home"
            home.mkdir(parents=True, exist_ok=True)
            self.vars.update(HOME=str(home), USERPROFILE=str(home), AIWS_HOME=str(home / ".aiws"),
                             CODEX_HOME=str(home / ".codex"), CLAUDE_CONFIG_DIR=str(home / ".claude"))
        home_var = self.vars.get("USERPROFILE") if os.name == "nt" else self.vars.get("HOME")
        self.home = Path(home_var) if home_var else Path.home()
        self.aiws = Path(self.vars.get("AIWS_HOME") or self.home / ".aiws")
        self.codex = Path(self.vars.get("CODEX_HOME") or self.home / ".codex")
        self.claude = Path(self.vars.get("CLAUDE_CONFIG_DIR") or self.home / ".claude")
        self.gemini = self.home / ".gemini" / "config"
        # OpenCode documents ~/.config/opencode for global Skills and AGENTS.md.
        self.opencode = self.home / ".config" / "opencode"
        if self.root:
            # Codex refuses a CODEX_HOME that does not exist; start these redirected paths empty.
            for path in (self.codex, self.claude):
                path.mkdir(parents=True, exist_ok=True)

    def core_path(self, agent: str) -> Path:
        return {"codex": self.codex / "AGENTS.md", "claude": self.claude / "CLAUDE.md",
                "antigravity": self.gemini / "AGENTS.md", "opencode": self.opencode / "AGENTS.md"}[agent]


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


def plugin_of(cid: str) -> str:
    return CONTINUITY if cid.startswith("continuity:") else PLUGIN


def plugin_id(cid: str) -> str:
    return f"{plugin_of(cid)}@{MARKETPLACE}"


def same_path(a, b) -> bool:
    norm = lambda p: os.path.normcase(os.path.abspath(str(p).replace("\\\\?\\", "")))
    return norm(a) == norm(b)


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


def previous_core_hashes() -> set[str]:
    return {entry["sha256"] for entry in json.loads(FINGERPRINTS.read_text(encoding="utf-8"))["previous"]}


def adapter_composition(agent: str, env: Env, raw: bytes) -> tuple[str, bytes, bytes] | None:
    """Recognize only the specifically approved 0.8.3/current Worker and adapter instruction."""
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
        if prefix_hash not in (old_hash, current_hash):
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
        for part in ("skills", "assets", "distribution", "tools", f"deployment/continuity/{CONTINUITY}"):
            shutil.copytree(REPO / part, source / part, ignore=shutil.ignore_patterns("__pycache__"))
        for builder in ("build_claude_plugin.py", "build_openai_plugin.py"):
            done = subprocess.run([sys.executable, "-B", str(source / "tools" / builder)], cwd=source, timeout=CLI_TIMEOUT,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
            if done.returncode != 0:
                raise SetupError(f"{builder} failed: {first_line(done.stdout + done.stderr)}")
        self.claude = source / "dist" / "claude"
        self.openai = source / "dist" / "openai"
        catalog = self.openai / ".agents" / "plugins" / "marketplace.json"
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_text(json.dumps(CODEX_CATALOG, indent=2) + "\n", encoding="utf-8")
        self.plugin_tree = tree(self.openai / PLUGIN)
        self.claude_tree = tree(self.claude / PLUGIN)
        self.continuity = self.openai / CONTINUITY
        self.continuity_tree = tree(self.continuity)
        if self.continuity_tree != tree(self.claude / CONTINUITY):
            raise SetupError("the Claude and OpenAI channels carry different Project Persistence plugins")
        self.zips = {name: sha((source / "dist" / name / f"{PLUGIN}.zip").read_bytes()) for name in ("claude", "openai")}

    def skill_tree(self, name: str) -> dict[str, str]:
        return tree(self.openai / PLUGIN / "skills" / name)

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


def detect_claude(env: Env, tools: dict, pkgs: Packages) -> dict:
    cid, tool, channel = "plugin:claude", tools.get("claude"), env.aiws / "channels" / "claude"
    if not tool:
        return component(cid, UNAVAILABLE, "claude not found")
    try:
        markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env)
        plugins = run_json([tool, "plugin", "list", "--json"], env)
    except (SetupError, ValueError) as error:
        return component(cid, UNKNOWN, f"Claude plugin inventory failed: {error}")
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
    cid, tool, channel = "plugin:codex", tools.get("codex"), env.aiws / "channels" / "openai"
    if not tool:
        return component(cid, UNAVAILABLE, "codex not found")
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
    channel = env.aiws / "channels" / ("claude" if agent == "claude" else "openai")
    try:
        if agent == "claude":
            markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env)
            plugin = next((p for p in run_json([tool, "plugin", "list", "--json"], env)
                           if p.get("id") == CONTINUITY_ID and p.get("scope") == "user"), None)
            market = next((m.get("path") or m.get("installLocation") for m in markets if m.get("name") == MARKETPLACE), None)
            installed = tree(channel / CONTINUITY)
        elif agent == "codex":
            markets = run_json([tool, "plugin", "marketplace", "list", "--json"], env).get("marketplaces", [])
            plugin = next((p for p in run_json([tool, "plugin", "list", "--json"], env).get("installed", [])
                           if p.get("pluginId") == CONTINUITY_ID and p.get("installed")), None)
            market = next((m.get("root") for m in markets if m.get("name") == MARKETPLACE), None)
            installed = tree(env.codex / "plugins" / "cache" / MARKETPLACE / CONTINUITY / canonical_version())
            installed = installed if tree(channel / CONTINUITY) == pkgs.continuity_tree else None
        else:
            plugin = next((p for p in run_json([tool, "plugin", "list", "--json"], env) if p.get("name") == CONTINUITY), None)
            market, installed = str(channel), tree(Path((plugin or {}).get("path") or channel / ".missing"))
    except (SetupError, ValueError, AttributeError) as error:
        return component(cid, UNKNOWN, f"Project Persistence inventory failed: {error}")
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


def opencode_entry(env: Env) -> Path:
    return env.opencode / "plugins" / OPENCODE_ENTRY


def detect_continuity_opencode(env: Env, tools: dict, pkgs: Packages, state: dict) -> dict:
    """OpenCode loads `plugins/aiws-continuity.js`, which calls the core installed in `aiws-continuity/`."""
    cid, folder, entry = "continuity:opencode", env.opencode / CONTINUITY, opencode_entry(env)
    if not tools.get("opencode"):
        return component(cid, UNAVAILABLE, "opencode not found", path=str(folder))
    if entry.with_name(OPENCODE_ENTRY + ".off").exists():
        return component(cid, CONFLICT, "Project Persistence is disabled by the user (aiws-continuity.js.off); not re-enabled",
                         path=str(folder))
    want = (pkgs.continuity / "opencode" / OPENCODE_ENTRY).read_bytes()
    stale = [p for p, ok in ((folder, tree(folder) == pkgs.continuity_tree),
                             (entry, entry.is_file() and not is_link(entry) and entry.read_bytes() == want)) if not ok]
    if not stale:
        return component(cid, PASS, "OpenCode plugin and core equal the package", path=str(folder))
    owned = state.get("files", {})
    foreign = [str(p) for p in stale if is_link(p) or (p.exists() and owned.get(str(p)) != fingerprint(p))]
    if foreign:
        return component(cid, CONFLICT, f"existing non-AIWS-managed content preserved: {foreign}", path=str(folder))
    return component(cid, UPDATE if any(p.exists() for p in (folder, entry)) else MISSING,
                     f"to write: {[p.name for p in stale]}", ["continuity_opencode"], path=str(folder))


def detect_antigravity(env: Env, tools: dict, pkgs: Packages) -> dict:
    cid, tool = "plugin:antigravity", tools.get("antigravity")
    if not tool:
        return component(cid, UNAVAILABLE, "agy not found")
    try:
        plugins = run_json([tool, "plugin", "list", "--json"], env)
    except (SetupError, ValueError) as error:
        return component(cid, UNKNOWN, f"Antigravity plugin inventory failed: {error}")
    plugin = next((p for p in plugins if p.get("name") == PLUGIN), None)
    if plugin is None:
        return component(cid, MISSING, "AIWS plugin not installed", ["stage_channels", "agy_install"])
    if not plugin.get("enabled", True):
        return component(cid, CONFLICT, "AIWS plugin is disabled by the user; not re-enabled")
    if plugin.get("version") == canonical_version() and tree(Path(plugin.get("path", ""))) == pkgs.plugin_tree:
        return component(cid, PASS, f"{PLUGIN} {plugin['version']}; installed files equal package")
    return component(cid, UPDATE, f"installed {plugin.get('version')}; files differ", ["stage_channels", "agy_install"],
                     version=plugin.get("version"))


def detect_opencode_skills(env: Env, tools: dict, pkgs: Packages, state: dict) -> dict:
    cid, root = "skills:opencode", env.opencode / "skills"
    if not tools.get("opencode"):
        return component(cid, UNAVAILABLE, "opencode not found", path=str(root))
    owned = state.get("files", {})
    differing, foreign = [], []
    legacy = [name for name in LEGACY_SKILLS if (root / name).exists() or is_link(root / name)]
    foreign.extend(name for name in legacy if is_link(root / name) or
                   owned.get(str(root / name)) != fingerprint(root / name))
    for name in SKILLS:
        current = tree(root / name)
        if current == pkgs.skill_tree(name):
            continue
        differing.append(name)
        if (root / name).exists() and owned.get(str(root / name)) != fingerprint(root / name):
            foreign.append(name)
    if foreign:
        return component(cid, CONFLICT, f"existing non-AIWS-managed Skills preserved: {foreign}", path=str(root))
    if not differing and not legacy:
        return component(cid, PASS, "global Skills equal the package", path=str(root))
    return component(cid, MISSING if len(differing) == len(SKILLS) and not legacy else UPDATE,
                     f"to write: {differing}; managed legacy IDs to remove: {legacy}",
                     ["opencode_skills"], path=str(root))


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


def detect_chatgpt(env: Env, pkgs: Packages) -> dict:
    zip_path = env.aiws / "releases" / canonical_version() / f"{PLUGIN}-{canonical_version()}-openai.zip"
    if not zip_path.is_file():
        zip_path = REPO / "dist" / "openai" / f"{PLUGIN}.zip"
        zip_note = f" (absent until `apply` stages it, or build it with `python -B tools/build_openai_plugin.py`)"
    else:
        zip_note = ""
    steps = (f"In ChatGPT, update the private A.I.W.S. plugin with {zip_path}{zip_note} using ChatGPT's own "
             "plugin upload flow, then start a new conversation and ask it to read the A.I.W.S. Skill.")
    remote = env.codex / "plugins" / "cache" / "created-by-me-remote" / PLUGIN
    versions = sorted(p.name for p in remote.iterdir() if p.is_dir()) if remote.is_dir() else []
    if canonical_version() in versions:
        synced = remote / canonical_version()
        expected = tree(pkgs.openai / PLUGIN / "skills") or {}
        same = bool(expected) and all(
            (synced / "skills" / rel).is_file()
            and normalize((synced / "skills" / rel).read_bytes()) == normalize((pkgs.openai / PLUGIN / "skills" / rel).read_bytes())
            for rel in expected)
        if same:
            return component("chatgpt", PASS, f"account plugin {canonical_version()} observed in Codex's synced cache "
                             "(indirect evidence; conversation load not observed)")
    seen = f"account versions seen via Codex sync: {versions}" if versions else "account state not observable here"
    return component("chatgpt", MANUAL, f"{seen}. {steps}", zip=str(zip_path))


def detect(env: Env, agents: list[str]) -> dict:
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
        if "opencode" in agents:
            components.append(detect_opencode_skills(env, tools, pkgs, state))
            components.append(detect_continuity_opencode(env, tools, pkgs, state))
        components.append(detect_orca(env, tools))
        components.append(detect_chatgpt(env, pkgs))
        facts = {
            "os": f"{platform.system()} {platform.release()} {platform.machine()}",
            "python": platform.python_version(),
            "aiws_version": canonical_version(),
            "source": str(REPO),
            "source_head": first_line(run(["git", "-C", str(REPO), "rev-parse", "HEAD"], env)[1]) or "unknown",
            "aiws_home": str(env.aiws),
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
        self.id, self.root, self.home = stamp, env.aiws / "backups" / stamp, env.home
        (self.root / "files").mkdir(parents=True)
        self.entries: list[dict] = []
        self.references: list[dict] = []
        self.agents: dict[str, dict] = {}

    def _copy(self, path: Path, folder: str, index: int) -> str | None:
        if not path.exists():
            return None
        copy = self.root / folder / str(index)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(path, copy) if path.is_dir() else shutil.copy2(path, copy)
        return str(copy)

    def save(self, path: Path):
        if any(same_path(path, e["path"]) for e in self.entries):
            return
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
        data = {"id": self.id, "entries": self.entries, "references": self.references, "agents": self.agents}
        (self.root / "manifest.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


def require_owned(path: Path, files: dict):
    """AIWS replaces a path under its home only if it created it and nobody changed it since."""
    if path.exists() and files.get(str(path)) != fingerprint(path):
        raise SetupError(f"{path} exists but is not unchanged AIWS output; review it before installing")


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
    name, pid = plugin_of(cid), plugin_id(cid)
    try:
        if cid.endswith(":claude"):
            market = next((m for m in run_json([tools["claude"], "plugin", "marketplace", "list", "--json"], env)
                           if m.get("name") == MARKETPLACE), {})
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
                           .get("marketplaces", []) if m.get("name") == MARKETPLACE), {})
            plugin = next((p for p in run_json([tools["codex"], "plugin", "list", "--json"], env).get("installed", [])
                           if p.get("pluginId") == pid and p.get("installed")), {})
            cache = env.codex / "plugins" / "cache" / MARKETPLACE / name / str(plugin.get("version"))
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
    name, pid = plugin_of(cid), plugin_id(cid)
    if cid.endswith(":antigravity"):
        agy = tools["antigravity"]
        if phase == "registration" and now.get("plugin") and not target.get("plugin"):
            return [[agy, "plugin", "uninstall", name]]
        if phase == "refresh" and target.get("plugin") and now.get("files") != target.get("files") and previous_copy:
            return [[agy, "plugin", "install", previous_copy]]
        return []
    claude = cid.endswith(":claude")
    tool = tools["claude" if claude else "codex"]
    scope = ["--scope", "user"] if claude else []
    uninstall = [tool, "plugin", "uninstall" if claude else "remove", pid, *scope]
    install = [tool, "plugin", "install", pid, *scope] if claude else [tool, "plugin", "add", pid]
    if phase == "registration":
        # The aiws-local marketplace belongs to the main component; Project Persistence only follows it.
        if now.get("market") != target.get("market") and name == PLUGIN:
            commands = [uninstall] if now.get("plugin") else []
            if now.get("market"):
                commands.append([tool, "plugin", "marketplace", "remove", MARKETPLACE])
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
            return [[tool, "plugin", "marketplace", "update", MARKETPLACE], [tool, "plugin", "update", pid, *scope]]
        return [install]
    return []


def must(result: tuple[int, str, str], what: str):
    if result[0] != 0:
        raise SetupError(f"{what} failed: {first_line(result[2] or result[1])}")


# ---------------------------------------------------------------- apply

def pending_path(env: Env) -> Path:
    return env.aiws / "PENDING"


AIWS_ENTRIES = ("state.json", "backups", "reports", "releases", "channels", "PENDING")
CHANNEL_READERS = {"claude": {"plugin:claude", "continuity:claude"},
                   "openai": {"plugin:codex", "plugin:antigravity", "continuity:codex", "continuity:antigravity"}}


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


def apply(env: Env, report: dict, allow_repoint: bool) -> dict:
    pkgs: Packages = report["_pkgs"]
    todo = [c for c in report["components"] if c["state"] in ACTIONABLE]
    blocked = [c for c in todo if c["state"] == REPOINT and not allow_repoint]
    # A component that needs its marketplace (re)registered runs only after that prerequisite runs.
    blocked += [c for c in todo if c.get("requires") and (c["requires"] in {b["id"] for b in blocked}
                                                           or c["requires"] not in {t["id"] for t in todo})]
    todo = [c for c in todo if c not in blocked]
    if not todo:
        return {"backup": None, "applied": [], "blocked": [c["id"] for c in blocked]}
    require_unlinked_aiws(env)
    if pending_path(env).is_file():
        pending = pending_path(env).read_text(encoding="utf-8").strip()
        raise SetupError(f"a previous apply or rollback did not finish (backup {pending}); "
                         f"run `rollback --backup {pending}` and resolve what it reports first")
    # After a full rollback only backups/ and reports/ remain; those are still AIWS's own.
    own = set(AIWS_ENTRIES)
    if env.aiws.exists() and not (env.aiws / "state.json").is_file() \
            and any(p.name not in own for p in env.aiws.iterdir()):
        raise SetupError(f"{env.aiws} exists and is not managed by AIWS; move it aside or set AIWS_HOME")
    tools = {agent: find_tool(tool) for agent, tool in AGENT_TOOLS.items()}
    state = load_state(env)
    backup = Backup(env)
    state_path = env.aiws / "state.json"
    backup.save(state_path)
    files = state.setdefault("files", {})
    version = canonical_version()
    applied = []
    claude_channel = str(env.aiws / "channels" / "claude")
    openai_channel = env.aiws / "channels" / "openai"
    # Recovery never splits across attempts: until this apply succeeds, or is rolled back, nothing else runs.
    pending_path(env).write_text(backup.id, encoding="utf-8")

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
        cid = comp["id"]
        if cid not in CLI_COMPONENTS:
            continue
        for path in settings_files(cid, env):
            backup.reference(path)
        pre = cli_snapshot(cid, env, tools)
        if "error" in pre:
            if comp["state"] != REPOINT:
                raise SetupError(f"{cid}: inventory failed before changes: {pre['error']}")
            pre = {"market": None, "plugin": None, "broken": pre["error"]}  # an unreadable registration is not restorable
        backup.agents[cid] = {"pre": pre, "market_path": comp.get("current"),  # original spelling for re-adding
                              "previous_copy": backup.reference(env.gemini / "plugins" / plugin_of(cid))
                              if cid.endswith(":antigravity") else None}
        backup.write()
    staging = {c["id"] for c in todo if "stage_channels" in c["actions"]}
    if staging:
        release = env.aiws / "releases" / version
        for name, source in (("claude", pkgs.claude), ("openai", pkgs.openai)):
            # Release trees and archives are read by no agent in place (the OpenAI archive is the ChatGPT
            # upload), so they are always refreshed. Channels are restricted below.
            target = release / name
            if fingerprint(target) != fingerprint(source):
                write_tree(source, target)
            archive = release / f"{PLUGIN}-{version}-{name}.zip"
            if fingerprint(archive) != pkgs.zips[name]:
                require_owned(archive, files)
                backup.save(archive)
                try:
                    shutil.copyfile(pkgs.openai.parent / name / f"{PLUGIN}.zip", archive)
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
                    must(run([codex, "plugin", "marketplace", "add", str(openai_channel), "--json"], env), "codex marketplace add")
                elif action == "codex_install":
                    must(run([codex, "plugin", "add", plugin_id(cid), "--json"], env), "codex plugin add")
                elif action == "agy_install":
                    must(run([agy, "plugin", "install", str(openai_channel / plugin_of(cid))], env), "agy plugin install")
                elif action == "continuity_opencode":
                    folder, entry = env.opencode / CONTINUITY, opencode_entry(env)
                    if tree(folder) != pkgs.continuity_tree:
                        write_tree(pkgs.continuity, folder)
                    source = pkgs.continuity / "opencode" / OPENCODE_ENTRY
                    if fingerprint(entry) != fingerprint(source):
                        if is_link(entry) or linked_ancestor(entry, env.home):
                            raise SetupError(f"{entry} is a link or under one; AIWS never writes through links")
                        require_owned(entry, files)
                        backup.save(entry)
                        try:
                            entry.parent.mkdir(parents=True, exist_ok=True)
                            handle, staged = tempfile.mkstemp(prefix=f".{OPENCODE_ENTRY}.", suffix=".new", dir=entry.parent)
                            try:
                                with os.fdopen(handle, "wb") as out:
                                    out.write(source.read_bytes())
                                os.replace(staged, entry)
                            except BaseException:
                                Path(staged).unlink(missing_ok=True)
                                raise
                            files[str(entry)] = fingerprint(entry)
                        finally:
                            backup.mark(entry)
                elif action == "opencode_skills":
                    # Recheck the whole migration before writing any new Skill.
                    for name in LEGACY_SKILLS:
                        target = Path(comp["path"]) / name
                        if is_link(target):
                            raise SetupError(f"{target} is a link; review manually")
                        require_owned(target, files)
                    for name in LEGACY_SKILLS:
                        target = Path(comp["path"]) / name
                        if target.exists():
                            backup.save(target)
                            try:
                                if not target.is_dir():
                                    raise SetupError(f"{target} is not a directory")
                                shutil.rmtree(target)
                                files.pop(str(target), None)
                            finally:
                                backup.mark(target)
                    for name in SKILLS:
                        target = Path(comp["path"]) / name
                        if tree(target) != pkgs.skill_tree(name):
                            write_tree(pkgs.openai / PLUGIN / "skills" / name, target)
        finally:
            # Recorded even when an action failed part-way, so rollback converges from what really happened.
            if cid in backup.agents:
                post = cli_snapshot(cid, env, tools)
                if "error" in post:  # one retry: a transient inventory failure must not strand recovery
                    post = cli_snapshot(cid, env, tools)
                backup.agents[cid]["post"] = post
                backup.write()
        if "error" in backup.agents.get(cid, {}).get("post", {}):
            raise SetupError(f"{cid}: inventory failed after changes: {backup.agents[cid]['post']['error']}")
        applied.append(cid)
    state.update(version=version, source_head=report["facts"]["source_head"], last_backup=backup.id,
                 updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    backup.mark(state_path)
    pending_path(env).unlink()
    return {"backup": backup.id, "applied": applied, "blocked": [c["id"] for c in blocked]}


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
        "opencode": [tool, "run", LIVE_PROMPT],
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


def rollback(env: Env, backup_id: str | None) -> list[dict]:
    """Return one apply to its pre-apply state.

    1. Preflight, changing nothing: every agent must be in the state this apply (or an earlier
       attempt of this rollback) left it, and every AIWS file unchanged since; otherwise refuse.
    2. Converge each agent's registration to its pre-apply snapshot, restore AIWS files, then
       refresh plugins that existed before. Each step re-reads the real state, so a rerun after a
       failure or interruption resumes safely.
    3. Verify every agent equals its pre-apply snapshot before declaring success."""
    require_unlinked_aiws(env)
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
    tools = {agent: find_tool(tool) for agent, tool in AGENT_TOOLS.items()}
    agents = manifest.get("agents", {})
    seen = manifest.setdefault("rollback_seen", {})
    results: list[dict] = []

    def save():
        manifest_path.write_bytes(json.dumps(manifest, indent=2).encode())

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

    def run_phase(phase: str) -> bool:
        # Project Persistence first: its plugin must leave before the main component removes the marketplace.
        for cid, record in sorted(agents.items(), key=lambda item: not item[0].startswith("continuity:")):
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
    pending_path(env).write_text(backup_id, encoding="utf-8")
    try:
        ok = run_phase("registration")
        if ok:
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
                elif path.is_dir():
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


def markdown(report: dict, extra: dict) -> str:
    facts = report["facts"]
    lines = [f"# A.I.W.S. {facts['aiws_version']} installation report", "",
             f"- System: {facts['os']}; Python {facts['python']}",
             f"- Source: `{facts['source']}` at `{facts['source_head'][:12]}`",
             f"- AIWS home: `{facts['aiws_home']}`" + (f" (redirected root `{facts['isolated_root']}`; native CLI state may remain outside it)" if facts["isolated_root"] else ""),
             "", "| Component | State | Evidence |", "|---|---|---|"]
    lines += [f"| {c['id']} | {c['state']} | {c['evidence'].replace('|', '/')} |" for c in report["components"]]
    if extra.get("apply"):
        a = extra["apply"]
        lines += ["", f"Applied: {', '.join(a['applied']) or 'nothing'}. Blocked awaiting consent: {', '.join(a['blocked']) or 'none'}."]
        if a["backup"]:
            lines += [f"Recovery: `python -B deployment/setup/aiws_setup.py rollback --backup {a['backup']}`"
                      + (f" `--root {facts['isolated_root']}`" if facts["isolated_root"] else "")
                      + ". Restart agent sessions after rollback."]
    if extra.get("live"):
        lines += ["", "| Live check | Result | Evidence |", "|---|---|---|"]
        lines += [f"| {p['agent']} | {p['result']} | core quoted: {p.get('core_quoted')}; skills: {len(p.get('skills_seen', []))}/{len(SKILLS)} |"
                  for p in extra["live"]]
    attention = [c for c in report["components"] if c["state"] in {CONFLICT, UNKNOWN, MANUAL, REPOINT}]
    if attention:
        lines += ["", "Needs attention:"] + [f"- **{c['id']}** ({c['state']}): {c['evidence']}" for c in attention]
    lines += ["", "Structural PASS means installed bytes match the package. A live check provides limited "
              "evidence from an agent response; it does not verify tool events or instruction provenance. "
              "Start new agent sessions after an install or update."]
    return "\n".join(lines) + "\n"


def public(report: dict) -> dict:
    return {k: v for k, v in report.items() if not k.startswith("_")}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("detect", "plan", "apply", "verify", "rollback", "init", "check"))
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="init/check: repository root (default: cwd)")
    parser.add_argument("--root", type=Path, help="redirect setup-owned paths; native CLI state may remain outside this root")
    parser.add_argument("--agents", default=",".join(AGENT_TOOLS), help="comma-separated subset of " + ",".join(AGENT_TOOLS))
    parser.add_argument("--yes", action="store_true", help="required by apply: the plan was reviewed")
    parser.add_argument("--allow-repoint", action="store_true", help="consent to move AIWS marketplaces to the stable channel")
    parser.add_argument("--live", action="store_true", help="verify: run fresh headless agent sessions (uses quota)")
    parser.add_argument("--backup", help="rollback: backup id (default: latest)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    agents = [a for a in args.agents.split(",") if a]
    if any(a not in AGENT_TOOLS for a in agents):
        parser.error(f"unknown agent in --agents; choose from {', '.join(AGENT_TOOLS)}")
    if args.command in ("init", "check"):
        try:
            if args.command == "init":
                print("\n".join(init_project(args.repo)))
        except (SetupError, OSError) as error:
            print(f"ERROR: {error}", file=sys.stderr)
            return 1
        code, text = project_check(args.repo)
        print(text)
        return code
    env = Env(args.root)
    try:
        if args.command == "rollback":
            results = rollback(env, args.backup)
            print(json.dumps(results, indent=2) if args.json else "\n".join(
                f"{r['result']}: {r['path']}" + (f" — {r['reason']}" if r.get("reason") else "") for r in results))
            return 2 if any(r["result"] in ("SKIPPED", "FAILED") for r in results) else 0
        if args.command == "apply" and not args.yes:
            parser.error("apply changes the installation: review `plan` first, then pass --yes")
        report = detect(env, agents)
        extra = {}
        try:
            if args.command == "apply":
                extra["apply"] = apply(env, report, args.allow_repoint)
                report["_pkgs"].close()
                report = detect(env, agents)
            if args.command == "verify" and args.live:
                extra["live"] = [live_probe(a, env) for a in agents]
        finally:
            report["_pkgs"].close()
        if args.command == "plan":
            extra["plan"] = [{"id": c["id"], "state": c["state"], "actions": c["actions"], "consent": c["consent"]}
                             for c in report["components"] if c["state"] in ACTIONABLE]
        text = markdown(report, extra)
        if args.command in ("apply", "verify"):
            require_unlinked_aiws(env)
            reports = env.aiws / "reports"
            reports.mkdir(parents=True, exist_ok=True)
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            (reports / f"{stamp}-{args.command}.md").write_text(text, encoding="utf-8")
        print(json.dumps({**public(report), **extra}, indent=2) if args.json else text)
        states = {c["state"] for c in report["components"]}
        live_ok = all(p["result"] in (PASS, UNAVAILABLE) for p in extra.get("live", []))
        # MANUAL (ChatGPT) stays listed under "Needs attention" but is not an installation failure.
        return 0 if states <= {PASS, UNAVAILABLE, MANUAL} and live_ok else 2
    except (SetupError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        if args.command == "apply" and pending_path(env).is_file():
            print("Recovery: run `python -B deployment/setup/aiws_setup.py rollback` "
                  "with the same --root, if used; review any skipped paths and backup copies.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
