import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mhc-c/scripts'))
sys.path.insert(0, str(ROOT / 'tools'))
import mhc_context as m
import giano_reader as b
import build_packages as build

THREAD = '11111111-2222-3333-4444-555555555555'
SID = 'SID-20260917-101500'


class GianoTests(unittest.TestCase):
    def setUp(self):
        (ROOT / '.test-temp').mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT / '.test-temp')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.put('adapt.md', '---\nproject_name: Example\ntracing_backend: giano\n---\n')

    def put(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')

    def ready(self, assistant='codex'):
        self.put('istruzioni.md', b.MARKER + 'version=1 -->')
        self.put(f'registro/sessioni/{SID}.jsonl', json.dumps({'evento':'apertura', 'sid':SID})+'\n')
        self.presence(assistant, THREAD if assistant=='codex' else None)

    def presence(self, assistant, thread=None):
        header = f"---\ntipo: presenza\nproponente: assistente-{assistant}\ntitolo: Ready: here\nseduta: {SID}\n"
        if thread: header += f"conversazione_codex: {thread}\n"
        self.put(f'proposte/presenza-{assistant}.md', header+'---\n\nConnected\n')

    def ctx(self, skill='mhc-note', assistant='codex', thread=THREAD):
        return m.context(self.root, skill, assistant, thread)

    def request(self):
        return {'type':'note', 'title':'Observed result', 'filename':'note.md',
                'content':{'topic':'Test', 'content':'Result', 'references':['source.md']},
                'source_sessions':[{'sid':'OLD-H', 'system':'mhc-h'}]}

    def test_explicit_mode_without_initialization(self):
        self.assertEqual(self.ctx()['blocked_reason'], 'not-initialized')
        self.assertFalse((self.root / '.mhc-config.json').exists())

    def test_old_registry_is_not_giano(self):
        self.put('registro/STATE.md', 'historical')
        self.assertFalse(self.ctx()['ready'])

    def test_standalone_dispatch(self):
        self.put('adapt.md', '---\nproject_name: Legacy\n---\n')
        self.assertEqual(self.ctx()['mode'], 'standalone')
        self.put('adapt.md', '# Old prose adaptation\n')
        self.assertEqual(self.ctx()['mode'], 'standalone')

    def test_all_capture_schemas_and_native_output_preservation(self):
        self.ready()
        self.put('drafts/program.py', 'print("unchanged")\n')
        for kind in m.FOLDERS:
            ctx = self.ctx('mhc-' + kind)
            request = {'type':kind, 'filename':kind+'.md', 'title':kind,
                       'content':{field:'Evidence for '+field for field in ctx['fields']}}
            result = m.capture(self.root, request, thread=THREAD)
            self.assertTrue(Path(result['file']).exists())
        self.assertEqual((self.root/'drafts/program.py').read_text(), 'print("unchanged")\n')
        request['filename'] = 'program.py'
        with self.assertRaises(ValueError): m.capture(self.root, request, thread=THREAD)

    def test_marker_selects_giano_without_manual_adaptation(self):
        self.ready()
        self.put('adapt.md', '---\nproject_name: Legacy\n---\n')
        self.assertTrue(self.ctx()['ready'])
        self.put('adapt.md', '---\ntracing_backend: standalone\n---\n')
        with self.assertRaises(ValueError): self.ctx()

    def test_sid_bound_to_exact_assistant_and_task(self):
        self.ready()
        self.assertTrue(self.ctx()['ready'])
        self.assertFalse(self.ctx(thread='99999999-2222-3333-4444-555555555555')['ready'])
        self.assertFalse(self.ctx(assistant='claude')['ready'])

    def test_claude_connection(self):
        self.ready('claude')
        self.assertTrue(self.ctx(assistant='claude')['ready'])

    def test_mixed_assistants(self):
        self.ready()
        self.presence('claude')
        self.assertFalse(self.ctx()['ready'])

    def test_ambiguous_sessions(self):
        self.ready()
        self.put('registro/sessioni/OTHER.jsonl', json.dumps({'evento':'apertura','sid':'OTHER'})+'\n')
        self.assertEqual(self.ctx()['blocked_reason'], 'ambiguous-session')

    def test_closed_session(self):
        self.ready()
        p = self.root / f'registro/sessioni/{SID}.jsonl'
        p.write_text(p.read_text()+json.dumps({'evento':'chiusura','sid':SID})+'\n')
        self.assertEqual(self.ctx()['blocked_reason'], 'no-open-session')

    def test_custom_schema_and_paths(self):
        self.ready()
        self.put('adapt.md', '---\ntracing_backend: giano\nfolders:\n  notes: 09_notes/\ncontent_schemas:\n  note:\n    fields: [claim, provenance]\n---\n')
        req = self.request()
        req['content'] = {'claim':'A', 'provenance':'B'}
        result = m.capture(self.root, req, thread=THREAD)
        self.assertEqual(Path(result['file']).parent.name, '09_notes')
        self.assertEqual(m.frontmatter(Path(result['file']))['validation'], 'pending_review')

    def test_capture_never_mutates_registry_or_history(self):
        self.ready()
        self.put('.mhc-config.json', '{"current_session":{"sid":"OLD-H"}}')
        self.put('notes/historical.md', 'SID: OLD-H\nvalidated: 2026-01-01')
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = m.capture(self.root, self.request(), thread=THREAD)
        self.assertEqual(m.frontmatter(Path(result['file']))['session_id'], SID)
        self.assertTrue(all(p.read_bytes() == data for p,data in before.items()))
        self.assertFalse(result['accepted_by_giano'])
        with self.assertRaises(FileExistsError): m.capture(self.root, self.request(), thread=THREAD)

    def test_disabled_and_redirected_routes(self):
        self.ready()
        for state in ('disabled', 'redirected'):
            self.put('adapt.md', f'---\ntracing_backend: giano\nskills:\n  mhc-note: {state}\n---\n')
            with self.assertRaises(ValueError): m.capture(self.root, self.request(), thread=THREAD)
        self.put('adapt.md', '---\ntracing_backend: giano\nskills:\n  mhc-note: redirected\nrouting_rules:\n  mhc-note: research/notes\n---\n')
        self.assertIn('research', m.capture(self.root, self.request(), thread=THREAD)['file'])

    def test_reserved_and_escaping_routes(self):
        self.ready()
        for folder in ('registro/', 'Registro/sessioni/', '../outside', 'proposte/', '.git/', '_org/'):
            self.put('adapt.md', f'---\ntracing_backend: giano\nfolders:\n  notes: {folder}\n---\n')
            with self.assertRaises(ValueError): self.ctx()

    def test_malformed_and_duplicate_metadata(self):
        for text in ('---\ntracing_backend: giano\ntracing_backend: standalone\n---', '---\nbad: [\n---', '---\na: &a [*a]\n---'):
            self.put('adapt.md', text)
            with self.assertRaises((ValueError,m.yaml.YAMLError)): self.ctx()

    def test_outcomes_are_distinct(self):
        self.ready()
        rows = [{'file':f'{i}.md','esito':s} for i,s in enumerate(('agli-atti','rifiutata','decaduta'))]
        self.put('registro/esiti-proposte.jsonl', '\n'.join(json.dumps(r) for r in rows))
        self.assertEqual(self.ctx()['snapshot']['outcomes'], rows)

    def test_no_false_editorial_approval(self):
        self.ready()
        req = self.request()
        req['editorial_approval'] = {'evidence':''}
        with self.assertRaises(ValueError): m.capture(self.root, req, thread=THREAD)

    def test_stdlib_and_bundled_yaml_without_site_packages(self):
        result = subprocess.run([sys.executable, '-S', str(ROOT/'mhc-c/scripts/mhc_context.py'), '--root', str(self.root), 'context'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['mode'], 'giano')

    def test_one_reproducible_package_for_all_platforms(self):
        first = build.build(self.root/'one')
        self.assertEqual(first, build.build(self.root/'two'))
        self.assertEqual(list(first), ['mhc-c.zip'])
        import zipfile
        with zipfile.ZipFile(self.root/'one/mhc-c.zip') as z:
            names = z.namelist()
            for name in ('SKILL.md','.codex-plugin/plugin.json','.claude-plugin/plugin.json','scripts/mhc_context.py'):
                self.assertIn('mhc-c/'+name,names)
            self.assertEqual(len([n for n in names if '/skills/' in n and n.endswith('/SKILL.md')]),8)
            self.assertFalse(any('giano_bridge' in n or 'references/bridge.md' in n for n in names))

    def test_cowork_connection(self):
        self.ready('cowork')
        self.assertTrue(self.ctx(assistant='cowork')['ready'])

    def test_context_does_not_create_a_second_connection(self):
        self.ready('cowork')
        before = {p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.ctx(assistant='cowork')
        after = {p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before,after)


if __name__ == '__main__':
    unittest.main()
