# MHC-C 0.2 — capture, method and optional Giano connection

Eight skills for Codex, Claude Code and a bundled Cowork entry: `mhc-status`,
`mhc-onboard`, `mhc-note`, `mhc-trace`, `mhc-modlog`, `mhc-pdl`, `mhc-output`,
`mhc-place`. Author: Michele Loi. AGPL-3.0-only.

MHC-C includes the Giano bridge. A user of this version does not need a second
`giano-tracing` skill. The essential bridge remains a smaller distribution,
generated from the same source.

Projects explicitly select `tracing_backend: giano` in `adapt.md`; then the
helper verifies Giano's marker, actual session and assistant/task binding.
No matching connection means no Giano capture and no fallback to old lifecycle.
Projects without that choice retain the standalone protocol, preserved under
`mhc-c/references/standalone/`. A Giano marker conflicting with adaptation blocks
dispatch until corrected. Existing history and custom schemas remain intact.

Giano owns the register, lifecycle, Git tracking, transcript capture and notary.
MHC-C produces work artifacts, source-based reconstruction, open tensions and
proposals. Editorial review, acceptance in Giano and a remote receipt are distinct.
The assistant never performs the human's ratification gesture to complete a test.

Read the complete [Giano protocol](mhc-c/references/giano.md) and
[minimal bridge](mhc-c/references/bridge.md). The former includes source-first
resumption, comparison with human recollection, unresolved contradictions and
end-of-session capture checks. It does not promise H-equivalent ancestry checks,
re-anchoring, a cross-machine board or automatic branch reconciliation.

## Build and test

Python 3.10+; PyYAML 6.0.3 pure Python is bundled with its MIT license. No pip,
Claude-specific client, notary MCP or network access is required by the helpers.

```text
python -m unittest discover -s tests -v
python tools/build_packages.py
```

Six deterministic zip files and their SHA-256 manifest are created in `dist/`:
Codex, Claude Code and Cowork, each with MHC-C or the essential bridge. Every zip
contains `SETUP.md`. Package metadata exists for both Codex and Claude Code.
Cowork receives a single root entry with the same resources inside its directory.

In Giano the user chooses the assistant and method, prepares the package and
follows its setup. Preparing the file never installs it or activates a project.
Codex's personal plugin flow uses its plugin-creator and a new local task after
installation. Claude Code can load the extracted plugin with
`claude --plugin-dir "PATH/mhc-c"` and invoke `/mhc-c:mhc-status`.
See [Claude's documented local loading](https://code.claude.com/docs/en/plugins)
and [Codex plugin packaging](https://developers.openai.com/plugins/build/plugins).

## Verification boundary

Automated fixture tests check dispatch, session/task mismatch, mixed assistants,
custom schema/routing, reserved paths, immutable history, proposal outcomes and
reproducible packages. They do not establish model reasoning quality or live
user activation. The behavioral scenario in `tests/behavior/` is a separate test.
Real human acceptance/closure, installed runtime behavior, conversation capture
on each assistant and remote notary receipt require distinct evidence.

The [0.1 README](docs/README-0.1-historical.md) is preserved as historical
documentation, not current installation guidance. No project is migrated or
global plugin cache replaced by building these packages.
