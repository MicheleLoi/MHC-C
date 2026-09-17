"""Build one reproducible MHC-C package for Cowork, Codex and Claude Code."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'mhc-c'

def build(destination):
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / 'mhc-c.zip'
    content = {p.relative_to(PLUGIN).as_posix(): p.read_bytes().replace(b'\r\n', b'\n')
               for p in sorted(PLUGIN.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.pyo')}
    content['LICENSE'] = (ROOT/'LICENSE').read_bytes().replace(b'\r\n', b'\n')
    content['SETUP.md'] = (ROOT/'SETUP.md').read_bytes().replace(b'\r\n', b'\n')
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_STORED) as z:
        for name,data in sorted(content.items()):
            info=zipfile.ZipInfo('mhc-c/'+name,(2026,9,17,0,0,0))
            info.external_attr=0o100644 << 16
            z.writestr(info,data)
    hashes={'mhc-c.zip':hashlib.sha256(path.read_bytes()).hexdigest()}
    (destination/'SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
    return hashes

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'dist')
    print(json.dumps(build(parser.parse_args().output),indent=2))
