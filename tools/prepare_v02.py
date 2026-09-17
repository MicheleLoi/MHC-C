"""One-time migration of the eight entries, preserving standalone bodies."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
plugin = ROOT / 'mhc-c'
for path in sorted((plugin / 'skills').glob('*/SKILL.md')):
    name = path.parent.name
    old = path.read_text(encoding='utf-8')
    header, body = old.split('---', 2)[1:]
    target = plugin / 'references' / 'standalone' / f'{name}.md'
    if target.exists():
        raise SystemExit('Migration already ran')
    # Legacy files reference method paths from their old skill location.
    target.write_text(body.lstrip(), encoding='utf-8')
    desc = re.search(r'^description: (.+)$', header, re.M).group(1)
    description = json.loads(desc)
    if name == 'mhc-status':
        description = 'Orient, resume or prepare the conclusion of work. In an explicitly configured Giano project, compare new sources, human recollection, decisions and unresolved tensions, and prepare proposals. Otherwise show the standalone MHC-C project state.'
    if name == 'mhc-onboard':
        description = 'Set up static project metadata, schemas and routing for MHC-C. With an explicit Giano choice, prepare the connection without creating legacy session state. Preserve existing project history and custom schemas.'
    text = f'''---
name: {name}
description: {json.dumps(description, ensure_ascii=False)}
license: AGPL-3.0-only
---

# {name}

Read project instructions and `adapt.md` before choosing a workflow. Resolve
the plugin root as two levels above this file; all resources remain inside it.

1. Run `python PLUGIN/scripts/mhc_context.py --root PROJECT --assistant ASSISTANT
   context --skill {name}`. ASSISTANT is `codex`, `claude`, `cowork` or `chatgpt`
   according to the actual surface. Never impersonate a different assistant.
2. If `mode: giano`, read `PLUGIN/references/giano.md` and follow its section for
   this skill **instead of** the standalone protocol. It includes the bridge;
   do not invoke an additional giano-tracing skill. A blocked context is never
   permission to run the legacy lifecycle. Presence/onboarding/status exceptions
   are defined there; capture requires `ready: true`.
3. If `mode: standalone`, follow `PLUGIN/references/standalone/{name}.md`.
   Paths such as `mhc-c/method/` in that historical protocol refer to this plugin's
   `method/`. Its existing routing and review behavior is retained.
4. If the helper is unavailable, select standalone only after directly verifying
   that neither Giano's marker nor `tracing_backend: giano` is present. If Giano
   was selected, report the missing Python runtime; never recreate old config.

Within either workflow, user instructions and existing authorization prevail.
Do not claim editorial approval, acceptance in Giano or remote witnessing without
their distinct evidence. Method attribution: Michele Loi, AGPL-3.0-only.
'''
    path.write_text(text, encoding='utf-8')

for manifest in [plugin / '.claude-plugin/plugin.json']:
    data = json.loads(manifest.read_text(encoding='utf-8'))
    data.update(version='0.2.0', description='MHC-C — otto skill di cattura e metodo, per Claude e Codex. Raccordo Giano integrato e condizionale; percorso autonomo conservato.')
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
codex = dict(data)
codex['skills'] = './skills/'
codex['interface'] = {'displayName':'MHC-C', 'shortDescription':'Cattura, metodo e raccordo Giano integrato.', 'developerName':'Michele Loi', 'category':'Productivity', 'capabilities':[], 'defaultPrompt':['Use $mhc-status to resume this project.']}
(plugin / '.codex-plugin').mkdir(exist_ok=True)
(plugin / '.codex-plugin/plugin.json').write_text(json.dumps(codex, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
market = ROOT / '.claude-plugin/marketplace.json'
m = json.loads(market.read_text(encoding='utf-8'))
m['plugins'][0]['description'] = data['description']
market.write_text(json.dumps(m, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

bridge = plugin / 'scripts/giano_bridge.py'
s = bridge.read_text(encoding='utf-8').replace('("codex", "chatgpt")', '("codex", "chatgpt", "claude", "cowork")')
bridge.write_text(s, encoding='utf-8')
context = plugin / 'scripts/mhc_context.py'
context.write_text(context.read_text(encoding='utf-8').replace('["intent", "audience", "constraints", "alternatives", "decision", "rationale"]', '["goal", "audience", "constraints", "draft_outline"]'), encoding='utf-8')
