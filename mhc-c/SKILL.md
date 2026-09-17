---
name: mhc-c
description: Capture notes, traces, revisions and outputs; resume work and prepare its conclusion with MHC-C. Use in a local project folder. When Giano is present, use its separately loaded bridge; otherwise retain the standalone method.
license: AGPL-3.0-only
---

# MHC-C

This directory is the plugin root. Cowork loads this entry; Codex and Claude
Code discover the same entries under skills/ through their manifests.
Choose mhc-status for orientation/resumption/conclusion, mhc-onboard for setup,
or mhc-note, mhc-trace, mhc-modlog, mhc-pdl, mhc-output, mhc-place for capture.
Read the matching skills/<name>/SKILL.md and follow its mode dispatch.
In helper commands identify as cowork, codex or claude on the actual surface.
The Giano bridge is separately supplied by Giano. Reuse its connection when
present; MHC-C does not install a bridge, start a second session or own the register.
