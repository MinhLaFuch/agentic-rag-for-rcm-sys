"""Export the upstream gallery contract and probe the isolated agent environment."""

import json
import subprocess
from pathlib import Path

import pyarrow as pa
import pyarrow.feather as feather

from .upstream import verify_checkout


def export_gallery(catalog, output):
    output.mkdir(parents=True, exist_ok=True)
    ordered = sorted(catalog)
    crosswalk = {item: index for index, item in enumerate(ordered, start=1)}
    gallery = pa.table(dict(id=list(crosswalk.values()), title=[catalog[i][1] for i in ordered],
                            visited_num=[catalog[i][2] for i in ordered]))
    feather.write_feather(gallery, output / 'items.feather')
    (output / 'id_crosswalk.json').write_text(json.dumps(crosswalk), encoding='utf-8')
    return crosswalk


def startup_probe(checkout, python):
    verify_checkout(checkout, 'interecagent')
    app = checkout / 'InteRecAgent'
    result = subprocess.run([str(Path(python).resolve()), 'app.py', '--help'], cwd=app,
                            capture_output=True, text=True, timeout=60)
    resources = {domain: (app / 'resources' / domain / 'settings.json').is_file()
                 for domain in ('game', 'movie', 'beauty_product')}
    return dict(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr, resources=resources)
