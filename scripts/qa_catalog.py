"""Create/check a real SQLite recipe in an isolated QA directory.
Never operates on the user's normal catalog. Used by native reinstall tests.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from desktop_core import catalogo, cenario, processar


def run(mode, directory):
    root = Path(directory).resolve()
    parent = Path(os.environ.get('RUNNER_TEMP', tempfile.gettempdir())).resolve()
    if root == parent or not root.is_relative_to(parent):
        raise ValueError('Use a dedicated QA subdirectory under RUNNER_TEMP.')
    data = root / 'dados'
    snapshot = root / 'expected.json'
    db = data / 'catalogo.sqlite3'
    previous = os.environ.get('FABRICA_DADOS')
    try:
        os.environ['FABRICA_DADOS'] = str(data)
        if mode == 'seed':
            root.mkdir(parents=True, exist_ok=False)
            recipe = processar('sintetizar', cenario('sintetizar')[0])
            identifier = catalogo().salvar(recipe)
            rows = catalogo().listar()
            assert len(rows) == 1 and rows[0]['id'] == identifier
            snapshot.write_text(json.dumps({'rows': rows, 'sha256': hashlib.sha256(db.read_bytes()).hexdigest()}, ensure_ascii=False), encoding='utf-8')
        else:
            assert db.is_file() and snapshot.is_file(), 'Catalog or expected snapshot disappeared.'
            expected = json.loads(snapshot.read_text(encoding='utf-8'))
            assert hashlib.sha256(db.read_bytes()).hexdigest() == expected['sha256'], 'Catalog bytes changed during installation.'
            assert catalogo().listar() == expected['rows'], 'Catalog contents changed.'
        print('QA catalog:', mode, 'OK')
    finally:
        if previous is None:
            os.environ.pop('FABRICA_DADOS', None)
        else:
            os.environ['FABRICA_DADOS'] = previous


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('seed', 'check'))
    parser.add_argument('directory')
    args = parser.parse_args()
    run(args.mode, args.directory)
