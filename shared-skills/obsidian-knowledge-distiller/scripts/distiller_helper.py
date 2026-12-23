#!/usr/bin/env python3
"""
Cross-platform, zero-dependency helper for the `obsidian-knowledge-distiller` skill.

Features:
- Auto-discovers Obsidian Vault(s) across Windows, macOS, and Linux (obsidian.json).
- Auto-discovers local AI tool conversation logs (Codex, Qoder, Claude Code, Antigravity/Orca, generic).
- Keeps machine-local config & per-file incremental cursors in ~/.config/obsidian-knowledge-distiller/
  so multi-computer Vault sync never causes cross-machine skipping or overwrites.
- Extracts clean user/assistant turns, strips tool payloads / long code blocks / self-ingestion runs,
  and redacts common secrets before handing compact context to the LLM.
- Indexes existing Obsidian notes (title, aliases, tags, status, summary) for accurate [[wikilinks]].
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import socket
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


APP_DIR_NAME = "obsidian-knowledge-distiller"

DEFAULT_VAULT_DIRS: Dict[str, Any] = {
    "daily_brief": "Knowledge/00_Inbox/Daily_Brief",
    "business_logic": "Knowledge/02_Areas/Business_Logic",
    "ideas": "Knowledge/03_Atoms/Ideas",
    "personal_os": "Knowledge/03_Atoms/Personal_OS",
    "index_roots": ["Knowledge/02_Areas", "Knowledge/03_Atoms"],
}

DEFAULT_LIMITS = {
    "default_lookback_hours": 24,
    "max_turn_chars": 1800,
    "max_session_chars": 12000,
    "max_total_chars": 80000,
}

# Patterns that indicate an automated run of THIS skill (prevents self-ingestion loops).
SELF_INGESTION_MARKERS = (
    "distiller_helper.py",
    "obsidian-knowledge-distiller",
)

# Trivial one-word/short acknowledgements that add no distillation value.
TRIVIAL_TURNS = {
    "ok", "okay", "yes", "no", "y", "n", "sure", "thanks", "thx", "done",
    "continue", "go", "go ahead", "proceed", "lgtm",
    "好", "好的", "行", "可以", "继续", "谢谢", "收到", "明白", "了解", "嗯", "确认", "1", "2",
}

# Secret redaction regexes (best-effort safety net).
SECRET_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"), "<REDACTED_PRIVATE_KEY>"),
    (re.compile(r"\b(sk-[A-Za-z0-9_-]{20,})\b"), "<REDACTED_API_KEY>"),
    (re.compile(r"\b(sk-ant-[A-Za-z0-9_-]{20,})\b"), "<REDACTED_API_KEY>"),
    (re.compile(r"\b(ak_[A-Za-z0-9_-]{16,})\b"), "<REDACTED_API_KEY>"),
    (re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"), "<REDACTED_GITHUB_TOKEN>"),
    (re.compile(r"\b(AKIA[0-9A-Z]{16})\b"), "<REDACTED_AWS_KEY>"),
    (re.compile(r"\b(xox[baprs]-[A-Za-z0-9-]{10,})\b"), "<REDACTED_SLACK_TOKEN>"),
    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1<REDACTED_TOKEN>"),
    (re.compile(r"(?i)((?:api[_-]?key|secret[_-]?key|access[_-]?token|password|passwd|pwd)\s*[:=]\s*['\"]?)([^\s'\",;]{6,})"), r"\1<REDACTED>"),
    (re.compile(r"(?i)(--?(?:password|passwd|pass|token|secret)\s+['\"]?)([^\s'\"]{4,})"), r"\1<REDACTED>"),
    (re.compile(r"(?i)(redis-cli\b[^\n]*?\s-a\s+['\"]?)([^\s'\"]+)"), r"\1<REDACTED>"),
    (re.compile(r"(?i)((?:postgres|mysql|mongodb|redis)://[^:\s/]+:)([^@\s/]+)(@)"), r"\1<REDACTED>\3"),
]

CODE_FENCE_RE = re.compile(r"```([A-Za-z0-9_+-]*)\n([\s\S]*?)```", re.MULTILINE)

# Memory files that are pure index files, local paths, or internal infra/env maps (skip by default).
MEMORY_SKIP_FILENAMES = {
    "memory.md",
    "readme.md",
    "index.md",
}
MEMORY_INFRA_NAME_RE = re.compile(
    r"(?:source-location|project-mapping|project-portfolio-map|local-.*toolchain|maven-local|"
    r"k8s|nacos|nexus|jenkins|uti-app-env|zentao-plugin|assets-backup|cron-automations)",
    re.IGNORECASE,
)
SYSTEM_XML_NOISE_RE = re.compile(
    r"<(?:system-reminder|environment_context|local-command-caveat|command-name|command-message|command-args|ADDITIONAL_METADATA|USER_SETTINGS_CHANGE|SYSTEM_MESSAGE)>[\s\S]*?</(?:system-reminder|environment_context|local-command-caveat|command-name|command-message|command-args|ADDITIONAL_METADATA|USER_SETTINGS_CHANGE|SYSTEM_MESSAGE)>",
    re.IGNORECASE,
)


def ensure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def get_app_dir() -> Path:
    custom_cfg = os.environ.get("OBSIDIAN_DISTILLER_CONFIG")
    if custom_cfg:
        return Path(custom_cfg).expanduser().resolve().parent
    return Path.home() / ".config" / APP_DIR_NAME


def get_config_path(override: Optional[str] = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    env_cfg = os.environ.get("OBSIDIAN_DISTILLER_CONFIG")
    if env_cfg:
        return Path(env_cfg).expanduser().resolve()
    return get_app_dir() / "config.json"


def get_state_path(config_path: Path) -> Path:
    env_state = os.environ.get("OBSIDIAN_DISTILLER_STATE")
    if env_state:
        return Path(env_state).expanduser().resolve()
    return config_path.parent / "state.json"


def get_pending_state_path(state_path: Path) -> Path:
    return state_path.parent / "pending_state.json"


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def read_json_safe(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None


def discover_obsidian_vaults() -> List[Dict[str, Any]]:
    system = platform.system().lower()
    home = Path.home()
    candidates: List[Path] = []

    if system == "windows":
        appdata = os.environ.get("APPDATA")
        if appdata:
            candidates.append(Path(appdata) / "obsidian" / "obsidian.json")
        candidates.append(home / "AppData" / "Roaming" / "obsidian" / "obsidian.json")
    elif system == "darwin":
        candidates.append(home / "Library" / "Application Support" / "obsidian" / "obsidian.json")
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        if xdg:
            candidates.append(Path(xdg) / "obsidian" / "obsidian.json")
        candidates.append(home / ".config" / "obsidian" / "obsidian.json")
        candidates.append(home / ".var" / "app" / "md.obsidian.Obsidian" / "config" / "obsidian" / "obsidian.json")

    vaults: List[Dict[str, Any]] = []
    seen_paths = set()
    for cfg_file in candidates:
        data = read_json_safe(cfg_file)
        if not data or not isinstance(data.get("vaults"), dict):
            continue
        for vid, info in data["vaults"].items():
            if not isinstance(info, dict):
                continue
            vpath = info.get("path")
            if not vpath:
                continue
            norm = str(Path(vpath).expanduser())
            if norm in seen_paths:
                continue
            seen_paths.add(norm)
            vaults.append({
                "id": vid,
                "path": norm,
                "exists": Path(norm).is_dir(),
                "open": bool(info.get("open", False)),
                "ts": int(info.get("ts", 0) or 0),
            })

    vaults.sort(key=lambda v: (v["exists"], v["open"], v["ts"]), reverse=True)
    return vaults


def discover_log_sources() -> List[Dict[str, Any]]:
    system = platform.system().lower()
    home = Path.home()

    if system == "windows":
        appdata = Path(os.environ.get("APPDATA", str(home / "AppData" / "Roaming")))
        orca_agy = appdata / "orca" / "agy-sessions"
    elif system == "darwin":
        orca_agy = home / "Library" / "Application Support" / "orca" / "agy-sessions"
    else:
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", str(home / ".config")))
        orca_agy = xdg / "orca" / "agy-sessions"

    candidates = [
        ("codex", "codex", home / ".codex" / "sessions"),
        ("qoder", "qoder", home / ".qoder" / "projects"),
        ("claude", "claude", home / ".claude" / "projects"),
        ("antigravity_orca", "antigravity", orca_agy),
        ("antigravity_local", "antigravity", home / ".gemini" / "antigravity" / "brain"),
        # Curated tool memory directories (incremental mtime/size tracking + infra/index noise filter)
        ("qoder_memory", "memory", home / ".qoder" / "memory"),
        ("claude_memory", "claude_memory", home / ".claude" / "projects"),
        ("codex_memory", "memory", home / ".codex" / "memories"),
    ]

    found: List[Dict[str, Any]] = []
    for name, stype, path in candidates:
        if path.is_dir():
            found.append({
                "name": name,
                "type": stype,
                "path": str(path),
                "enabled": True,
            })
    return found


def load_or_build_config(config_path: Path, auto_create: bool = False) -> Tuple[Dict[str, Any], List[Dict[str, Any]], bool]:
    detected_vaults = discover_obsidian_vaults()
    existing = read_json_safe(config_path)
    created = False

    if existing:
        cfg = existing
        cfg.setdefault("machine_name", socket.gethostname())
        cfg.setdefault("vault_dirs", dict(DEFAULT_VAULT_DIRS))
        for k, v in DEFAULT_VAULT_DIRS.items():
            cfg["vault_dirs"].setdefault(k, v)
        for k, v in DEFAULT_LIMITS.items():
            cfg.setdefault(k, v)
        cfg.setdefault("sources", [])
    else:
        default_vault = detected_vaults[0]["path"] if detected_vaults else ""
        cfg = {
            "machine_name": socket.gethostname(),
            "obsidian_vault": default_vault,
            "vault_dirs": dict(DEFAULT_VAULT_DIRS),
            "sources": discover_log_sources(),
            **DEFAULT_LIMITS,
        }
        if auto_create:
            atomic_write_json(config_path, cfg)
            created = True

    env_vault = os.environ.get("OBSIDIAN_VAULT_PATH")
    if env_vault:
        cfg["obsidian_vault"] = str(Path(env_vault).expanduser())

    return cfg, detected_vaults, created


def redact_secrets(text: str) -> str:
    for pattern, repl in SECRET_PATTERNS:
        text = pattern.sub(repl, text)
    return text


def clean_turn_text(text: str, max_chars: int) -> str:
    if not text:
        return ""
    text = SYSTEM_XML_NOISE_RE.sub("", text)
    # Strip <USER_REQUEST> wrapper tags while preserving inner user prompt.
    text = re.sub(r"</?USER_REQUEST>", "", text, flags=re.IGNORECASE)

    def _compact_fence(match: re.Match) -> str:
        lang = match.group(1) or "code"
        body = match.group(2)
        lines = body.splitlines()
        if len(lines) <= 12 and len(body) <= 500:
            return match.group(0)
        preview = "\n".join(lines[:3]).strip()
        return f"[{lang} code block omitted ({len(lines)} lines); starts with: {preview[:120]}]"

    text = CODE_FENCE_RE.sub(_compact_fence, text)
    text = redact_secrets(text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    if len(text) > max_chars:
        half = max(200, max_chars // 2 - 30)
        text = text[:half].rstrip() + f"\n... [truncated {len(text) - 2 * half} chars] ...\n" + text[-half:].lstrip()
    return text


def is_trivial_turn(text: str) -> bool:
    norm = re.sub(r"[\s.!?,。！？，]+", "", text.lower())
    return (not norm) or (norm in TRIVIAL_TURNS)


def iter_source_files(source: Dict[str, Any]) -> Iterable[Path]:
    root = Path(source["path"]).expanduser()
    if not root.exists():
        return []
    stype = source.get("type", "generic").lower()

    if stype in ("codex", "qoder", "claude"):
        return root.rglob("*.jsonl")
    if stype == "antigravity":
        # Match compact transcript.jsonl only; explicitly skip transcript_full.jsonl.
        return (p for p in root.rglob("transcript.jsonl") if p.name == "transcript.jsonl")
    if stype == "memory":
        return (
            p for p in root.rglob("*.md")
            if p.is_file()
            and p.name.lower() not in MEMORY_SKIP_FILENAMES
            and not MEMORY_INFRA_NAME_RE.search(p.name)
        )
    if stype == "claude_memory":
        return (
            p for p in root.rglob("*.md")
            if p.is_file()
            and p.parent.name.lower() == "memory"
            and p.name.lower() not in MEMORY_SKIP_FILENAMES
            and not MEMORY_INFRA_NAME_RE.search(p.name)
        )
    # Generic: collect jsonl, json, md, txt
    exts = {".jsonl", ".json", ".md", ".txt"}
    return (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts)


def extract_text_from_blocks(content: Any, allowed_types: Tuple[str, ...]) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                itype = item.get("type")
                if itype in allowed_types:
                    txt = item.get("text") or item.get("content") or ""
                    if isinstance(txt, str) and txt.strip():
                        parts.append(txt)
        return "\n".join(parts)
    return ""


def parse_codex_lines(lines: List[str]) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    turns: List[Dict[str, str]] = []
    meta: Dict[str, Any] = {}
    saw_response_msg = False
    event_fallback: List[Dict[str, str]] = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        otype = obj.get("type")
        payload = obj.get("payload")
        ts = obj.get("timestamp", "")

        if otype == "session_meta" and isinstance(payload, dict):
            if payload.get("cwd"):
                meta["cwd"] = payload["cwd"]
            if payload.get("session_id"):
                meta["session_id"] = payload["session_id"]
        elif otype == "response_item" and isinstance(payload, dict):
            if payload.get("type") == "message":
                role = payload.get("role")
                if role in ("user", "assistant"):
                    text = extract_text_from_blocks(
                        payload.get("content"),
                        ("input_text", "output_text", "text"),
                    )
                    if text.strip():
                        # Skip Codex system instruction echoes injected as user turns.
                        stripped = text.lstrip()
                        if role == "user" and (
                            stripped.startswith("# AGENTS.md instructions")
                            or stripped.startswith("<environment_context>")
                            or stripped.startswith("<INSTRUCTIONS>")
                        ):
                            continue
                        saw_response_msg = True
                        turns.append({"role": role, "text": text, "ts": str(ts)})
        elif otype == "event_msg" and isinstance(payload, dict):
            ptype = payload.get("type")
            if ptype == "user_message" and isinstance(payload.get("message"), str):
                event_fallback.append({"role": "user", "text": payload["message"], "ts": str(ts)})
            elif ptype == "agent_message" and isinstance(payload.get("message"), str):
                event_fallback.append({"role": "assistant", "text": payload["message"], "ts": str(ts)})

    return (turns if saw_response_msg else event_fallback), meta


def parse_claude_qoder_lines(lines: List[str]) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    turns: List[Dict[str, str]] = []
    meta: Dict[str, Any] = {}

    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue

        if obj.get("cwd") and "cwd" not in meta:
            meta["cwd"] = obj["cwd"]
        if obj.get("sessionId") and "session_id" not in meta:
            meta["session_id"] = obj["sessionId"]

        if obj.get("isMeta") or obj.get("isSidechain"):
            continue
        if "toolUseResult" in obj:
            continue

        otype = obj.get("type")
        if otype not in ("user", "assistant"):
            continue
        msg = obj.get("message")
        if not isinstance(msg, dict):
            continue
        role = msg.get("role") or otype
        if role not in ("user", "assistant"):
            continue

        content = msg.get("content")
        # For user messages with list content, skip if all blocks are tool_result.
        if isinstance(content, list) and content and all(
            isinstance(b, dict) and b.get("type") == "tool_result" for b in content
        ):
            continue

        text = extract_text_from_blocks(content, ("text", "input_text", "output_text"))
        if text.strip():
            turns.append({"role": role, "text": text, "ts": str(obj.get("timestamp", ""))})

    return turns, meta


def parse_antigravity_lines(lines: List[str]) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    turns: List[Dict[str, str]] = []
    meta: Dict[str, Any] = {}

    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue

        otype = obj.get("type")
        content = obj.get("content")
        ts = str(obj.get("created_at", ""))

        if otype == "USER_INPUT" and isinstance(content, str) and content.strip():
            turns.append({"role": "user", "text": content, "ts": ts})
        elif otype == "PLANNER_RESPONSE" and isinstance(content, str) and content.strip():
            turns.append({"role": "assistant", "text": content, "ts": ts})

    return turns, meta


def parse_memory_file(path: Path, lines: List[str]) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    raw = "".join(lines).strip()
    if not raw:
        return [], {}
    meta: Dict[str, Any] = {"memory_file": path.name}
    return [{"role": "memory", "text": f"[Memory File: {path.name}]\n{raw}", "ts": ""}], meta


def parse_generic_file(path: Path, lines: List[str], start_line: int) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    meta: Dict[str, Any] = {}
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        turns: List[Dict[str, str]] = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if isinstance(obj, dict):
                role = obj.get("role") or obj.get("type") or "user"
                if role not in ("user", "assistant"):
                    role = "user"
                content = obj.get("content") or obj.get("text") or obj.get("message")
                if isinstance(content, dict):
                    content = content.get("content") or content.get("text")
                text = extract_text_from_blocks(content, ("text", "input_text", "output_text"))
                if text.strip():
                    turns.append({"role": role, "text": text, "ts": str(obj.get("timestamp", ""))})
        return turns, meta

    raw = "".join(lines)
    if suffix == ".json" and start_line == 0:
        try:
            data = json.loads(raw)
            msgs = data if isinstance(data, list) else data.get("messages", []) if isinstance(data, dict) else []
            if isinstance(msgs, list):
                turns = []
                for m in msgs:
                    if isinstance(m, dict):
                        role = m.get("role", "user")
                        if role not in ("user", "assistant"):
                            continue
                        text = extract_text_from_blocks(m.get("content") or m.get("text"), ("text",))
                        if text.strip():
                            turns.append({"role": role, "text": text, "ts": str(m.get("timestamp", ""))})
                if turns:
                    return turns, meta
        except Exception:
            pass

    if raw.strip():
        return [{"role": "note", "text": raw, "ts": ""}], meta
    return [], meta


def is_self_distillation_session(raw_lines: List[str], turns: List[Dict[str, str]]) -> bool:
    # Check raw file snippet for direct invocation of distiller_helper.py
    sample_raw = "\n".join(raw_lines[:150])
    if "distiller_helper.py" in sample_raw:
        return True
    # Also check if assistant output looks like an automated distillation run
    combined = "\n".join(t["text"][:500] for t in turns[:10])
    if all(m in combined for m in ("00_Inbox/Daily_Brief", "auto-draft")) and any(
        m in combined for m in SELF_INGESTION_MARKERS
    ):
        return True
    return False


def cmd_init(args: argparse.Namespace) -> int:
    config_path = get_config_path(args.config)
    state_path = get_state_path(config_path)
    cfg, detected_vaults, created = load_or_build_config(config_path, auto_create=False)

    changed = created or not config_path.exists()

    if args.force:
        cfg["sources"] = discover_log_sources()
        if detected_vaults and not args.vault:
            cfg["obsidian_vault"] = detected_vaults[0]["path"]
        changed = True
    else:
        # Merge any newly discovered sources not yet in config (keyed by name + type + path)
        existing_keys = {
            (s.get("name"), s.get("type"), str(Path(s["path"]).expanduser()))
            for s in cfg.get("sources", [])
        }
        for src in discover_log_sources():
            skey = (src["name"], src["type"], str(Path(src["path"]).expanduser()))
            if skey not in existing_keys:
                cfg.setdefault("sources", []).append(src)
                changed = True

    if args.vault:
        cfg["obsidian_vault"] = str(Path(args.vault).expanduser().resolve())
        changed = True

    if args.machine_name:
        cfg["machine_name"] = args.machine_name
        changed = True

    if args.add_source:
        for spec in args.add_source:
            parts = spec.split(":", 2)
            if len(parts) != 3:
                print(f"Invalid --add-source format (expected name:type:path): {spec}", file=sys.stderr)
                return 2
            sname, stype, spath = parts
            cfg.setdefault("sources", []).append({
                "name": sname.strip(),
                "type": stype.strip(),
                "path": str(Path(spath.strip()).expanduser()),
                "enabled": True,
            })
            changed = True

    if changed:
        atomic_write_json(config_path, cfg)

    vault_path = Path(cfg["obsidian_vault"]) if cfg.get("obsidian_vault") else None
    report = {
        "status": "ok" if (vault_path and vault_path.is_dir()) else "needs_vault_path",
        "config_path": str(config_path),
        "state_path": str(state_path),
        "created_or_updated": changed,
        "machine_name": cfg["machine_name"],
        "obsidian_vault": cfg["obsidian_vault"],
        "obsidian_vault_exists": bool(vault_path and vault_path.is_dir()),
        "detected_vaults": detected_vaults,
        "multiple_vaults_found": len([v for v in detected_vaults if v["exists"]]) > 1,
        "vault_dirs": cfg["vault_dirs"],
        "sources": [
            {
                **s,
                "exists": Path(s["path"]).expanduser().is_dir(),
            }
            for s in cfg.get("sources", [])
        ],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "ok" else 1


def cmd_ensure_dirs(args: argparse.Namespace) -> int:
    config_path = get_config_path(args.config)
    cfg, _, _ = load_or_build_config(config_path, auto_create=True)
    vault_str = cfg.get("obsidian_vault", "")
    if not vault_str or not Path(vault_str).is_dir():
        print(json.dumps({
            "status": "error",
            "message": "Obsidian vault not configured or directory does not exist. Run `init --vault <path>` first.",
            "obsidian_vault": vault_str,
        }, ensure_ascii=False, indent=2))
        return 1

    vault = Path(vault_str)
    resolved: Dict[str, str] = {"obsidian_vault": str(vault)}
    created_dirs: List[str] = []
    for key in ("daily_brief", "business_logic", "ideas", "personal_os"):
        rel = cfg["vault_dirs"][key]
        target = vault / rel
        if not target.exists():
            target.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(target))
        resolved[key] = str(target)

    print(json.dumps({
        "status": "ok",
        "machine_name": cfg["machine_name"],
        "resolved_dirs": resolved,
        "created_dirs": created_dirs,
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    config_path = get_config_path(args.config)
    state_path = get_state_path(config_path)
    pending_path = get_pending_state_path(state_path)

    cfg, _, _ = load_or_build_config(config_path, auto_create=True)
    state = read_json_safe(state_path) or {
        "machine_name": cfg["machine_name"],
        "last_run_at": None,
        "last_run_epoch": None,
        "files": {},
    }

    now_epoch = time.time()
    lookback_hours = args.since_hours if args.since_hours is not None else float(cfg.get("default_lookback_hours", 24))

    if args.since_hours is not None:
        cutoff_epoch = now_epoch - lookback_hours * 3600.0
    elif state.get("last_run_epoch"):
        cutoff_epoch = float(state["last_run_epoch"])
    else:
        cutoff_epoch = now_epoch - lookback_hours * 3600.0

    max_turn_chars = int(args.max_turn_chars or cfg.get("max_turn_chars", 1800))
    max_session_chars = int(args.max_session_chars or cfg.get("max_session_chars", 12000))
    max_total_chars = int(args.max_total_chars or cfg.get("max_total_chars", 80000))

    prev_files: Dict[str, Any] = dict(state.get("files", {}))
    next_files: Dict[str, Any] = dict(prev_files)

    source_filter = set(args.source) if args.source else None
    active_sources = [
        s for s in cfg.get("sources", [])
        if s.get("enabled", True)
        and Path(s["path"]).expanduser().is_dir()
        and (source_filter is None or s["name"] in source_filter)
    ]

    candidate_files: List[Tuple[float, Dict[str, Any], Path]] = []
    for src in active_sources:
        for fpath in iter_source_files(src):
            try:
                st = fpath.stat()
            except OSError:
                continue
            if st.st_size == 0:
                continue
            key = str(fpath.resolve())
            prev = prev_files.get(key)
            if args.since_hours is None and prev:
                if st.st_mtime <= float(prev.get("mtime", 0)) and st.st_size <= int(prev.get("size", 0)):
                    continue
            else:
                if st.st_mtime < cutoff_epoch:
                    continue
            candidate_files.append((st.st_mtime, src, fpath))

    # Process most recently modified sessions first so budget favors latest context.
    candidate_files.sort(key=lambda item: item[0], reverse=True)

    sessions: List[Dict[str, Any]] = []
    skipped_self = 0
    total_chars_used = 0
    truncated_sessions = 0

    for mtime, src, fpath in candidate_files:
        key = str(fpath.resolve())
        try:
            st = fpath.stat()
            all_lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        except OSError:
            continue

        stype = src.get("type", "generic").lower()
        prev = prev_files.get(key)
        start_line = 0
        # Memory markdown files are edited in-place, so always re-read full file on change.
        if stype not in ("memory", "claude_memory") and args.since_hours is None and prev:
            prev_lines = int(prev.get("lines_processed", 0))
            if 0 < prev_lines <= len(all_lines) and st.st_size >= int(prev.get("size", 0)):
                start_line = prev_lines

        new_lines = all_lines[start_line:]
        next_files[key] = {
            "mtime": st.st_mtime,
            "size": st.st_size,
            "lines_processed": len(all_lines),
            "source": src["name"],
            "last_seen": dt.datetime.fromtimestamp(now_epoch).isoformat(timespec="seconds"),
        }
        if not new_lines:
            continue

        if stype == "codex":
            raw_turns, meta = parse_codex_lines(new_lines)
        elif stype in ("qoder", "claude"):
            raw_turns, meta = parse_claude_qoder_lines(new_lines)
        elif stype == "antigravity":
            raw_turns, meta = parse_antigravity_lines(new_lines)
        elif stype in ("memory", "claude_memory"):
            raw_turns, meta = parse_memory_file(fpath, all_lines)
        else:
            raw_turns, meta = parse_generic_file(fpath, new_lines, start_line)

        if not raw_turns:
            continue

        if not args.include_self and is_self_distillation_session(all_lines, raw_turns):
            skipped_self += 1
            continue

        cleaned_turns: List[Dict[str, str]] = []
        session_chars = 0
        for t in raw_turns:
            cleaned = clean_turn_text(t["text"], max_turn_chars)
            if not cleaned or is_trivial_turn(cleaned):
                continue
            if session_chars + len(cleaned) > max_session_chars:
                remaining = max_session_chars - session_chars
                if remaining > 200:
                    cleaned_turns.append({
                        "role": t["role"],
                        "ts": t.get("ts", ""),
                        "text": cleaned[:remaining].rstrip() + "\n... [session budget reached]",
                    })
                    session_chars += remaining
                break
            cleaned_turns.append({
                "role": t["role"],
                "ts": t.get("ts", ""),
                "text": cleaned,
            })
            session_chars += len(cleaned)

        if not cleaned_turns:
            continue

        # Require at least one user, generic note, or memory entry with meaningful length
        meaningful = any(
            t["role"] in ("user", "note", "memory") and len(t["text"]) >= 12
            for t in cleaned_turns
        )
        if not meaningful:
            continue

        if total_chars_used + session_chars > max_total_chars:
            truncated_sessions += 1
            # Do not advance cursor for files we could not fit in this batch!
            if prev:
                next_files[key] = prev
            else:
                next_files.pop(key, None)
            continue

        total_chars_used += session_chars
        sessions.append({
            "source": src["name"],
            "source_type": stype,
            "file": str(fpath),
            "mtime": dt.datetime.fromtimestamp(mtime).isoformat(timespec="seconds"),
            "cwd": meta.get("cwd", ""),
            "incremental_from_line": start_line,
            "turns_count": len(cleaned_turns),
            "chars": session_chars,
            "turns": cleaned_turns,
        })

    # Stage pending cursor (only promoted to state.json when `commit-state` is run).
    pending_state = {
        "machine_name": cfg["machine_name"],
        "last_run_at": dt.datetime.fromtimestamp(now_epoch).isoformat(timespec="seconds"),
        "last_run_epoch": now_epoch,
        "files": next_files,
    }
    atomic_write_json(pending_path, pending_state)

    summary = {
        "machine_name": cfg["machine_name"],
        "cutoff_at": dt.datetime.fromtimestamp(cutoff_epoch).isoformat(timespec="seconds"),
        "scanned_sources": [s["name"] for s in active_sources],
        "candidate_files": len(candidate_files),
        "new_sessions": len(sessions),
        "skipped_self_sessions": skipped_self,
        "deferred_sessions_over_budget": truncated_sessions,
        "total_chars": total_chars_used,
        "pending_state_path": str(pending_path),
    }

    if args.format == "json":
        output_text = json.dumps({"summary": summary, "sessions": sessions}, ensure_ascii=False, indent=2)
    else:
        lines_out = [
            "# 增量对话采集结果",
            "",
            f"- **设备 (machine)**: `{summary['machine_name']}`",
            f"- **回溯起点 (cutoff)**: `{summary['cutoff_at']}`",
            f"- **已扫描来源**: `{', '.join(summary['scanned_sources']) or '无'}`",
            f"- **候选变更文件数**: `{summary['candidate_files']}`",
            f"- **有效新增会话数 (new_sessions)**: `{summary['new_sessions']}`",
            f"- **已排除本 Skill 自运行会话**: `{summary['skipped_self_sessions']}`",
            f"- **超预算延后至下批处理**: `{summary['deferred_sessions_over_budget']}`",
            f"- **提取总字符数**: `{summary['total_chars']}`",
            "",
        ]
        if not sessions:
            lines_out.append("> 无新增对话，跳过沉淀。")
        else:
            for idx, sess in enumerate(sessions, 1):
                lines_out.append(f"---")
                lines_out.append(f"## Session {idx} | source: `{sess['source']}` | mtime: `{sess['mtime']}`")
                if sess["cwd"]:
                    lines_out.append(f"- **cwd**: `{sess['cwd']}`")
                lines_out.append(f"- **file**: `{Path(sess['file']).name}` (from line {sess['incremental_from_line']})")
                lines_out.append("")
                for t in sess["turns"]:
                    label = {
                        "user": "USER",
                        "assistant": "ASSISTANT",
                        "memory": "MEMORY",
                    }.get(t["role"], "NOTE")
                    lines_out.append(f"### [{label}]")
                    lines_out.append(t["text"])
                    lines_out.append("")
        output_text = "\n".join(lines_out)

    if args.output:
        out_path = Path(args.output).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_text, encoding="utf-8")
        print(json.dumps({**summary, "output_file": str(out_path)}, ensure_ascii=False, indent=2))
    else:
        print(output_text)
    return 0


def parse_frontmatter(md_text: str) -> Tuple[Dict[str, Any], str]:
    if not md_text.startswith("---"):
        return {}, md_text
    match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?", md_text)
    if not match:
        return {}, md_text
    fm_raw = match.group(1)
    body = md_text[match.end():]
    meta: Dict[str, Any] = {}
    for line in fm_raw.splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            items = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
            meta[k] = items
        else:
            meta[k] = v.strip("'\"")
    return meta, body


def extract_fallback_summary(body: str) -> str:
    for line in body.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("```") or s.startswith("---"):
            continue
        s = re.sub(r"^[-*]\s+", "", s)
        return s[:120]
    return ""


def cmd_index(args: argparse.Namespace) -> int:
    config_path = get_config_path(args.config)
    cfg, _, _ = load_or_build_config(config_path, auto_create=True)
    vault_str = cfg.get("obsidian_vault", "")
    if not vault_str or not Path(vault_str).is_dir():
        print("Error: Obsidian vault not found. Run `init --vault <path>` first.", file=sys.stderr)
        return 1

    vault = Path(vault_str)
    roots = cfg["vault_dirs"].get("index_roots", ["02_Areas", "03_Atoms"])
    notes: List[Dict[str, Any]] = []

    for root_rel in roots:
        root_dir = vault / root_rel
        if not root_dir.is_dir():
            continue
        for md in sorted(root_dir.rglob("*.md")):
            try:
                text = md.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            fm, body = parse_frontmatter(text)
            summary = fm.get("summary") or extract_fallback_summary(body)
            notes.append({
                "note_name": md.stem,
                "rel_path": str(md.relative_to(vault)).replace("\\", "/"),
                "type": fm.get("type", ""),
                "status": fm.get("status", ""),
                "tags": fm.get("tags", []),
                "aliases": fm.get("aliases", []),
                "summary": summary,
            })

    if args.max_notes and len(notes) > args.max_notes:
        notes = notes[: args.max_notes]

    if args.format == "json":
        print(json.dumps({"vault": str(vault), "count": len(notes), "notes": notes}, ensure_ascii=False, indent=2))
    else:
        print(f"# 现有知识库双链索引（共 {len(notes)} 篇）\n")
        if not notes:
            print("> 暂无已有笔记。")
        else:
            print("| 双链引用 | 路径 | 类型 | 状态 | 标签 / 别名 | 摘要 |")
            print("| :--- | :--- | :--- | :--- | :--- | :--- |")
            for n in notes:
                tags = ", ".join(n["tags"]) if isinstance(n["tags"], list) else str(n["tags"])
                aliases = ", ".join(n["aliases"]) if isinstance(n["aliases"], list) else str(n["aliases"])
                ta = " / ".join(x for x in (tags, aliases) if x)
                summary = str(n["summary"]).replace("|", "\\|").replace("\n", " ")
                print(f"| [[{n['note_name']}]] | `{n['rel_path']}` | {n['type']} | {n['status']} | {ta} | {summary} |")
    return 0


def cmd_commit_state(args: argparse.Namespace) -> int:
    config_path = get_config_path(args.config)
    state_path = get_state_path(config_path)
    pending_path = get_pending_state_path(state_path)

    if args.discard:
        if pending_path.exists():
            pending_path.unlink()
        print(json.dumps({"status": "discarded", "state_path": str(state_path)}, ensure_ascii=False))
        return 0

    pending = read_json_safe(pending_path)
    if not pending:
        print(json.dumps({"status": "noop", "message": "No pending state found."}, ensure_ascii=False))
        return 0

    # Prune state entries whose files no longer exist on disk to keep state.json tidy.
    files_map = pending.get("files", {})
    cleaned_files = {k: v for k, v in files_map.items() if Path(k).exists()}
    pending["files"] = cleaned_files

    atomic_write_json(state_path, pending)
    try:
        pending_path.unlink()
    except OSError:
        pass

    print(json.dumps({
        "status": "committed",
        "state_path": str(state_path),
        "last_run_at": pending.get("last_run_at"),
        "tracked_files": len(cleaned_files),
    }, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Obsidian Knowledge Distiller helper CLI")
    parser.add_argument("--config", help="Override config.json path", default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Auto-discover Obsidian Vault & AI log sources and save config.json")
    p_init.add_argument("--vault", help="Explicit Obsidian Vault path")
    p_init.add_argument("--machine-name", help="Custom machine display name")
    p_init.add_argument("--add-source", action="append", help="Add custom source as name:type:path")
    p_init.add_argument("--force", action="store_true", help="Re-detect all sources and overwrite defaults")
    p_init.set_defaults(func=cmd_init)

    p_dirs = sub.add_parser("ensure-dirs", help="Create configured Obsidian target directories if missing")
    p_dirs.set_defaults(func=cmd_ensure_dirs)

    p_col = sub.add_parser("collect", help="Incrementally collect & clean new AI conversations")
    p_col.add_argument("--since-hours", type=float, default=None, help="Override lookback window in hours")
    p_col.add_argument("--source", action="append", help="Filter to specific source name(s)")
    p_col.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_col.add_argument("--output", help="Write digest to file instead of stdout")
    p_col.add_argument("--max-turn-chars", type=int, default=None)
    p_col.add_argument("--max-session-chars", type=int, default=None)
    p_col.add_argument("--max-total-chars", type=int, default=None)
    p_col.add_argument("--include-self", action="store_true", help="Include sessions that ran this distiller")
    p_col.set_defaults(func=cmd_collect)

    p_idx = sub.add_parser("index", help="Build wikilink index of existing Obsidian notes")
    p_idx.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_idx.add_argument("--max-notes", type=int, default=500)
    p_idx.set_defaults(func=cmd_index)

    p_com = sub.add_parser("commit-state", help="Promote pending cursor to state.json after successful write")
    p_com.add_argument("--discard", action="store_true", help="Discard pending cursor (for dry-runs)")
    p_com.set_defaults(func=cmd_commit_state)

    return parser


def main() -> int:
    ensure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
