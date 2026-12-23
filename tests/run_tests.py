import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from check import scan
T = Path(__file__).parent; bad = 0
WANT = {'gsynth': 'gsynth-', 'gsynth130': 'gsynth-', 'deseq2': 'deseq2-', 'nmr': 'willoughby-', 'torch': 'pytorch-', 'era5': 'era5-'}
for kind in ('positive', 'negative', 'unlikely'):
    for d in sorted((T/kind).iterdir()):
        hits = scan(d); ids = [h['id'] for h in hits]
        ok = not ids if kind == 'negative' else (len(ids) == 1 and ids[0].startswith(WANT[d.name.split('_')[0]]) and hits[0]['unlikely'] == (kind == 'unlikely'))
        bad += not ok; print('ok  ' if ok else 'FAIL', kind, d.name, ids)
sys.exit(bad > 0)
