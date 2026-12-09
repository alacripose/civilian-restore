from pathlib import Path
path = Path(ROOT / 'artifacts/cua-devkit' / 'probe_out.txt') if False else None
import pathlib, sys
target = pathlib.Path(__file__).resolve().parents[2] / 'artifacts' / 'cua-devkit' / 'probe_out.txt'
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text('probe ran at ' + sys.argv[0].split('/')[-1] + '\n', encoding='utf-8')
print('probe ok')
