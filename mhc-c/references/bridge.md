---
name: giano-tracing
description: Work in a local project tracked by Giano, including research projects. Read its instructions and history, submit presence and draft proposals, and verify the user's decisions in Giano. Use when the user asks to resume a Giano tracked project, record a decision, reconstruct previous work, or close a working session. Requires ChatGPT Work Local or another approved local filesystem runtime; it does not provide cloud access to the user's computer.
---

# Giano tracing for Codex and ChatGPT Work Local

Use the existing Giano product as the owner of tracking and attestations. You
are the working assistant, not the notary. MHC-C 0.2's integrated Giano protocol
may call this same bridge; never run both entry workflows for one task.
Do not start legacy MHC-H/MHC-C lifecycle orchestration, call their harness,
fabricate SIDs, or write their lifecycle records.
This workflow does not anonymize, pseudonymize, or change experimental models.

The protocol comes from Giano's `skills/mhc-giano/SKILL.md` and proposal parser.
The Italian protocol keys are retained for compatibility. Identify yourself as
`assistente-codex` in Codex, or `assistente-chatgpt` in ChatGPT Work: the product
accepts this field as free text. Never identify yourself as Claude or Cowork
merely to match older examples.

## Establish the real project

1. Use **Codex local** or **ChatGPT Work Local** with access to the user's chosen folder. Opening a
   cloud chat in the desktop app does not grant local file access. If the folder
   is unavailable, explain that limitation; do not fabricate a local connection.
2. Read project instructions and `istruzioni.md`. A directory named `registro`
   is not proof of Giano: older MHC workspaces can have a different register.
3. Run the helper's read-only `status`. If Giano has not initialized tracking,
   ask the user to open the project folder in Giano as **Fascicolo tracciato**.
   Do not create Giano's instructions, register, private state, or notary files.
4. Existing research journals, datasets, preregistrations, Git history, and old
   governance records remain evidence. Do not erase, rename, or rewrite them to
   make a new workflow look complete. Historical entries remain historical;
   they do not become retrospectively notarized by Giano.

## Ownership

| Path | Assistant action |
| --- | --- |
| `istruzioni.md` | Read the product's instructions. |
| `registro/registro-cowork.jsonl` | Read file/session events; the legacy filename does not identify the current assistant. |
| `registro/sessioni/*.jsonl` | Read the actual session ID and recorded lifecycle. |
| `registro/giornale.md` | Read entries accepted by the user. Never edit. |
| `registro/esiti-proposte.jsonl` | Read proposal outcomes. Never edit. |
| `proposte/*.md` | Submit new proposals; never overwrite or delete existing ones. |
| Research/work files | Edit only within the user's task; preserve append-only requirements. |

Giano owns all of `registro/`, its private state and credentials, Git tracking,
and notary requests. Do not replace those operations with an assistant-run
commit, a receipt you wrote yourself, or a direct notary call. The user approves
proposals **in Giano**, not through your interpretation of agreement in chat.

## Start, work, close

At the start, read the recent history, then submit one `presenza` proposal. This
is a handshake, not a journal entry. Giano may open a session in response. Read
back the actual session file before reporting its ID. An unclosed file is not
proof that Giano is currently running; do not keep posting presence if it is
not responding. Never invent a replacement session ID.

In Codex, the helper reads `CODEX_THREAD_ID` and puts it in the presence as
`conversazione_codex`. After Giano has created or exposed the actual SID, submit
one second presence: it carries both that SID and the same task ID. This second
handshake is what lets Giano select the exact local rollout at closure. Check
`codex_binding_complete: true` in the helper result. If the environment does not
expose a valid ID, stop the binding and report it; never select a recent task.
ChatGPT Work does not use this field because its conversation source has not
been verified.

Reconstruct where the project stood using its scientific journal and Giano's
history, distinguishing old MHC records from current Giano records. Explain
pending questions and proposals. Let the user correct the account; submit the
corrected reconstruction as `dove-eravamo`.

For a decision worth preserving, draft its title, decision, reasons, and
relevant file references in chat. After the user's corrections, submit `voce`.
The proposal is **submitted**, not accepted. Continue the authorized work while
the user decides in Giano. Do not click approval on the user's behalf merely
because the proposal text was agreed in chat.

Read the outcome for the exact proposal filename:

- `agli-atti`: verify the corresponding entry in `registro/giornale.md` before
  saying it is in the journal. This alone does not prove remote notarization.
- `rifiutata`: report the rejection and any reason; do not resubmit unchanged.
- `decaduta`: report that it expired on session closure and remains historical.
- no outcome: report it as pending/unobserved, never accepted or notarized.

At the end, draft and submit `esito-seduta`, identify unresolved proposals, and
remind the user to close the session in Giano. Only Giano can record closure and
send its attestation. Do not treat queued/offline/not-configured as witnessed.

## Helper

Resolve `scripts/giano_bridge.py` from the plugin root. The helper
uses Python 3.10+ and the standard library. It has two commands, no network
access, no registry-writing command and no notary credentials.

```text
python <plugin>/scripts/giano_bridge.py --root <project-folder> status
python <plugin>/scripts/giano_bridge.py --root <project-folder> propose --type presenza --title "Codex connected" --body-file <UTF-8-file>
# after `status` reports the actual SID, run the same presence command once more
python <plugin>/scripts/giano_bridge.py --root <project-folder> propose --type voce --title "Decision title" --body-file <UTF-8-file>
```

Use a structured body file or stdin, not shell interpolation of user text.
The default assistant identity is Codex. In ChatGPT Work pass `--assistant chatgpt`;
in Claude Code pass `--assistant claude`, in Cowork pass `--assistant cowork`.
The helper publishes complete files without replacing an existing proposal.
It does not initialize an untracked project. Invalid or ambiguous session
records must be resolved in Giano. If the filesystem cannot publish the file,
report that error; do not write into the register as a fallback.

## Limits to disclose

File tracking, human-approved journal entries, remote attestations, and
conversation capture are distinct. A Giano build that includes the Codex
adapter can export the exact textual user/assistant message blocks found in the
bound local rollout. The exported scope is the whole Codex task, including text
before the Giano session; it excludes internal reasoning, tool records, system
and developer messages, and attachment contents, and says so in its
frontmatter. It is therefore a provenance-labelled textual capture, not a
complete multimedia transcript. Giano build `4cec111` predates this adapter.
ChatGPT Work conversation capture remains unverified. Never substitute a
summary for source text.

The notary backend currently used by Giano is shared infrastructure. Replacing
the old MHC assistant workflow does not authorize shutting down that service.
