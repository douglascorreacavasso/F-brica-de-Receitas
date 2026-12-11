import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
assert len(r)==12 and all(v is True for v in r.values()),r
print('12/12 motores aprovados')
