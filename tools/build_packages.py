"""Reproducible distributions; generated copies share the exact bridge source."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'mhc-c'


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes().replace(b'\r\n', b'\n') for p in sorted(root.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc', '.pyo')}


def distributions():
    full = files(PLUGIN)
    full['LICENSE'] = (ROOT / 'LICENSE').read_bytes().replace(b'\r\n', b'\n')
    # One skill can be uploaded in Cowork; its resources remain in the same tree.
    cowork = dict(full)
    cowork['SKILL.md'] = b'''---
name: mhc-c
description: Capture notes, traces, revisions and outputs; resume work and prepare its conclusion with MHC-C. Includes a conditional Giano connection when the project explicitly selects Giano. Use in a local shared project folder.
license: AGPL-3.0-only
---

# MHC-C for Cowork

This file is the plugin root. Read the matching entry under skills/:
mhc-status for orientation/resumption/conclusion, mhc-onboard for setup,
mhc-note, mhc-trace, mhc-modlog, mhc-pdl, mhc-output or mhc-place for capture.
Follow that entry's mode dispatch. In helper commands identify as cowork.
The Giano bridge is included; do not install or invoke another tracing skill.
'''
    minimal = {name: full[name] for name in ('scripts/giano_bridge.py', 'references/bridge.md', 'LICENSE')}
    minimal['skills/giano-tracing/SKILL.md'] = b'''---
name: giano-tracing
description: Connect a local assistant to a project tracked by Giano, submit presence and proposals, and read the user's decisions. Use to resume a Giano project, record a decision or prepare session closure. MHC-C 0.2 already includes this bridge.
license: AGPL-3.0-only
---

Read ../../references/bridge.md and follow that protocol. Resolve the plugin root
as two levels above this file. If MHC-C 0.2 is active here, use its integrated
protocol instead; never submit duplicate presences/proposals through both skills.
'''
    manifest = json.loads(full['.codex-plugin/plugin.json'])
    manifest.update(name='giano-tracing', description='Raccordo essenziale con Giano per assistenti locali.')
    manifest['interface'].update(displayName='Giano Tracing', shortDescription='Il raccordo essenziale con Giano.', longDescription='Collega un assistente locale a Giano, deposita presenze e proposte e rilegge gli esiti. Il raccordo è già incluso in MHC-C 0.2.', defaultPrompt=['Use $giano-tracing in this folder.'])
    minimal['.codex-plugin/plugin.json'] = (json.dumps(manifest, indent=2)+'\n').encode()
    cm = {k: v for k, v in manifest.items() if k not in ('interface', 'skills')}
    minimal['.claude-plugin/plugin.json'] = (json.dumps(cm, indent=2)+'\n').encode()
    minimal_cowork = dict(minimal)
    minimal_cowork['SKILL.md'] = minimal['skills/giano-tracing/SKILL.md'].replace(b'../../references/', b'references/').replace(b'as two levels above this file', b'as the directory containing this file')
    packs = {}
    for target in ('codex', 'claude-code', 'cowork'):
        for mode, source, name in [('mhc-c', cowork if target == 'cowork' else full, 'mhc-c'), ('essential', minimal_cowork if target == 'cowork' else minimal, 'giano-tracing')]:
            content = {f'{name}/{k}': v for k, v in source.items()}
            content[f'{name}/SETUP.md'] = setup(target, mode).encode('utf-8')
            packs[f'{target}-{mode}'] = content
    return packs


def setup(target, mode):
    name = 'mhc-c' if mode == 'mhc-c' else 'giano-tracing'
    instruction = {
        'codex': f'''1. Estrai lo zip in una cartella stabile fuori dal fascicolo.
2. In una task Codex locale chiedi: "Usa plugin-creator per registrare e installare
   nel marketplace personale il plugin {name} dalla cartella estratta che ti indico.
   Conserva gli altri plugin. Mostrami il risultato della verifica."
   Il plugin contiene .codex-plugin/plugin.json e skills/; la registrazione
   personale precede il comando `codex plugin add {name}@personal`.
3. Avvia una nuova task locale nella cartella del fascicolo e invoca
   `${'mhc-status' if mode == 'mhc-c' else 'giano-tracing'}`.
   L'installazione è personale; l'attivazione Giano dipende dal progetto.
''',
        'claude-code': f'''1. Estrai lo zip fuori dal fascicolo.
2. Avvia `claude --plugin-dir "PERCORSO_ESTRATTO/{name}"` dalla cartella del
   fascicolo. È il caricamento locale per questa sessione, non un'installazione globale.
3. Invoca `/{name}:{'mhc-status' if mode == 'mhc-c' else 'giano-tracing'}`.
   Non caricare contemporaneamente la vecchia versione dello stesso plugin.
''',
        'cowork': '''1. Carica lo zip in Claude, Impostazioni → Capacità → Skill.
2. Apri una conversazione Cowork con accesso alla cartella del fascicolo.
3. Chiedi di usare la skill caricata per riprendere il lavoro. La presenza deve
   dichiarare assistente-cowork. L'accesso ai file dipende dalla cartella condivisa.
'''
    }[target]
    return f'''# {name} 0.2.0 — {target}

{instruction}
Python 3.10+ necessario per gli helper (`python --version`; su Windows può essere
`py -3`). PyYAML è incluso in MHC-C: nessun pip o vecchio client MHC da installare.
{('In adapt.md seleziona tracing_backend: giano e verifica schemi/cartelle/skill abilitate. Conserva i dati esistenti.' if mode == 'mhc-c' else '')}
In Giano apri la stessa cartella come Fascicolo tracciato. Per la trascrizione,
attiva la relativa opzione. In Codex la presenza deve riportare il vero task UUID;
dopo il SID prodotto da Giano serve la presenza con SID e lo stesso UUID.
Preparazione del pacchetto, installazione, presenza, trascrizione e ricevuta del
notaio sono stati distinti. Il gesto di messa agli atti e chiusura resta umano.
ChatGPT Work non è incluso fra i percorsi di cattura verificati.
MHC-C comprende il raccordo: non serve anche giano-tracing.

Codice e metodi: Michele Loi, AGPL-3.0-only. PyYAML 6.0.3: MIT (licenza inclusa).
'''


def build(destination):
    destination.mkdir(parents=True, exist_ok=True)
    results = {}
    for key, content in distributions().items():
        path = destination / f'{key}-0.2.0.zip'
        with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_STORED) as archive:
            for name, data in sorted(content.items()):
                info = zipfile.ZipInfo(name, (2026, 9, 17, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        results[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (destination / 'SHA256.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
