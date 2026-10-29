"""Verify pre-existing files and frozen acceptance without modifying either."""
import hashlib,json
from pathlib import Path
from evaluations.m2_3.fixture_support import ROOT
OUT=Path(__file__).resolve().parent

def verify():
    preserved=json.loads((OUT/'preserved_hashes.json').read_text(encoding='utf8'))
    protected=json.loads((OUT/'protected_hashes.json').read_text(encoding='utf8'))['sha256']
    for path,expected in {**preserved,**protected}.items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
    print(json.dumps({'preserved_files_checked':len(preserved),'protected_files_checked':len(protected),'changed':0}))
if __name__=='__main__':verify()
