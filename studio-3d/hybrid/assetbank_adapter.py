"""Bridge a private quarantined asset bank to the Hybrid engine for internal QA only."""
import argparse
import json
from pathlib import Path
from engine import assemble


def convert(manifest, recipe):
    if recipe.get('mode') != 'test' or recipe.get('purpose') != 'source_internal_qa':
        raise ValueError('Quarantine: production and cross-client use blocked')
    if manifest.get('default_allow_cross_client') is not False:
        raise ValueError('Missing explicit quarantine policy')
    if recipe.get('client') != manifest.get('source_client') or not manifest.get('source_client'):
        raise ValueError('Quarantine: client mismatch')
    assets = []
    for a in manifest['assets']:
        if a.get('status') != 'QUARENTENA' or a.get('qa') not in ('decode_ok', 'metadata_and_sample_ok'):
            continue
        assets.append({'id': a['id'], 'path': a['arquivo'], 'sha256': a['sha256'],
                       'status': 'candidate', 'source': a['origem'], 'native_height': int(a['resolucao'].split('x')[1])})
    return {'assets': assets}


def render(root, manifest, recipe, output):
    return assemble(root, convert(manifest, recipe), recipe, output)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'manifest', 'recipe', 'output'):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    print(json.dumps(render(args.root, json.loads(args.manifest.read_text(encoding='utf-8')),
                            json.loads(args.recipe.read_text(encoding='utf-8')), args.output), indent=2))
