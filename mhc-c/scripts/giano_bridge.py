"""Local Giano proposal adapter. No network, notary calls, or register writes."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

TYPES = ("presenza", "dove-eravamo", "voce", "esito-seduta")
MARKER = "<!-- giano-istruzioni-tracciato "
UUID_RE = re.compile(r"^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$", re.IGNORECASE)


def inside(root: Path, relative: str) -> Path:
    path = root / relative
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Path leaves the selected project: {relative}")
    return path


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Incomplete/invalid record: {path.name}:{line_number}; retry after Giano finishes writing") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Unexpected record: {path.name}:{line_number}")
        rows.append(row)
    return rows


def root_path(root: Path) -> Path:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Select a project folder, not a document")
    return root


def status(root: Path) -> dict:
    root = root_path(root)
    instructions = inside(root, "istruzioni.md")
    text = instructions.read_text(encoding="utf-8-sig") if instructions.exists() else ""
    # A register directory alone could be the old MHC register. Do not confuse them.
    initialized = MARKER in text
    sessions_dir = inside(root, "registro/sessioni")
    sessions = []
    if initialized and sessions_dir.exists():
        for path in sorted(sessions_dir.glob("*.jsonl")):
            inside(root, str(path.relative_to(root)))
            rows = read_rows(path)
            opening = next((row for row in rows if row.get("evento") == "apertura"), None)
            if opening is None:
                continue
            if opening.get("sid") != path.stem:
                raise ValueError(f"Session identity mismatch: {path.name}")
            closing = next((row for row in rows if row.get("evento") == "chiusura"), None)
            sessions.append({"sid": path.stem, "closed": closing is not None,
                             "records": rows, "file": str(path)})
    open_sessions = [session["sid"] for session in sessions if not session["closed"]]
    outcomes = read_rows(inside(root, "registro/esiti-proposte.jsonl")) if initialized else []
    proposals_dir = inside(root, "proposte")
    names = sorted(path.name for path in proposals_dir.glob("*.md")) if initialized and proposals_dir.exists() else []
    return {"root": str(root), "giano_tracing_initialized": initialized,
            "open_sessions_on_disk": open_sessions,
            "active_session": open_sessions[0] if len(open_sessions) == 1 else None,
            "ambiguous_sessions": len(open_sessions) > 1,
            "sessions": sessions[-5:], "proposal_files": names,
            "outcomes": outcomes,
            "note": "On-disk observations only; an open record does not prove Giano is currently running. No notary verification performed."}


def one_line(value: str, field: str) -> str:
    if not value.strip() or any(char in value for char in ("\r", "\n", "\0")):
        raise ValueError(f"{field} must be a non-empty single line")
    return value.strip()


def propose(
    root: Path,
    kind: str,
    title: str,
    body: str,
    assistant: str = "codex",
    codex_thread: str | None = None,
) -> dict:
    if assistant not in ("codex", "chatgpt", "claude", "cowork"):
        raise ValueError("Unsupported assistant identity")
    if kind not in TYPES:
        raise ValueError("Unsupported proposal type")
    title = one_line(title, "title")
    if not body.strip() or "\0" in body:
        raise ValueError("Proposal body must contain text without NUL characters")
    if assistant == "codex" and kind == "presenza":
        codex_thread = codex_thread or os.environ.get("CODEX_THREAD_ID")
        if not codex_thread or not UUID_RE.fullmatch(codex_thread):
            raise ValueError(
                "Codex presence requires the current CODEX_THREAD_ID; "
                "do not guess or reuse a task identifier"
            )
        codex_thread = codex_thread.lower()
    elif codex_thread is not None:
        raise ValueError("--codex-thread belongs only to a Codex presence")
    root = root_path(root)
    snapshot = status(root)
    if not snapshot["giano_tracing_initialized"]:
        raise ValueError("Open this folder as a tracked case in Giano first. This adapter does not initialize or replace Giano.")
    if snapshot["ambiguous_sessions"]:
        raise ValueError("Multiple unclosed session records: resolve/reopen the case in Giano first")
    session = snapshot["active_session"]
    if kind != "presenza" and session is None:
        raise ValueError("No open Giano session. Submit presence, then wait for Giano's actual session record")
    if session is not None:
        one_line(session, "session")
    directory = inside(root, "proposte")
    directory.mkdir(exist_ok=True)
    inside(root, "proposte")
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:55] or kind
    name = f"{datetime.now().astimezone():%Y%m%d-%H%M%S}_{slug}-{uuid.uuid4().hex[:8]}.md"
    final = directory / name
    header = f"---\ntipo: {kind}\nproponente: assistente-{assistant}\ntitolo: {title}\n"
    if session:
        header += f"seduta: {session}\n"
    if codex_thread:
        header += f"conversazione_codex: {codex_thread}\n"
    content = header + "---\n\n" + body.strip() + "\n"
    # Publish a complete file, with atomic no-overwrite semantics. Hidden staging
    # files do not enter Giano's proposal queue. No replacement fallback.
    descriptor, temp_name = tempfile.mkstemp(prefix=".giano-draft-", suffix=".tmp", dir=directory)
    temporary = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, final)
    finally:
        temporary.unlink(missing_ok=True)
    return {"file": str(final), "type": kind, "session": session,
            "codex_thread": codex_thread,
            "codex_binding_complete": bool(codex_thread and session),
            "state": "submitted", "accepted": False,
            "note": "Giano must observe the file. Presence is a handshake; other proposals require the user's decision in Giano."}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    submit = commands.add_parser("propose")
    submit.add_argument("--type", choices=TYPES, required=True)
    submit.add_argument("--title", required=True)
    submit.add_argument("--assistant", choices=("codex", "chatgpt", "claude", "cowork"), default="codex")
    submit.add_argument("--codex-thread", help="Current Codex task UUID; defaults to CODEX_THREAD_ID")
    submit.add_argument("--body-file", type=Path, help="UTF-8 body file; omit to read stdin")
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            result = status(args.root)
        else:
            body = args.body_file.read_text(encoding="utf-8-sig") if args.body_file else sys.stdin.read()
            result = propose(
                args.root, args.type, args.title, body, args.assistant, args.codex_thread
            )
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "submitted": False}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
