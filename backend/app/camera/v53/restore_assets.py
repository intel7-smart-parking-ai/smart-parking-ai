"""Restore only reviewed V53 assets; never extract an archive wholesale."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def download(destination):
    distribution = json.loads((ROOT / 'RESTORE_MANIFEST.json').read_text(encoding='utf-8'))['distribution']
    hasher = hashlib.sha256()
    size = 0
    with urllib.request.urlopen(distribution['url'], timeout=60) as response, destination.open('xb') as output:
        while chunk := response.read(1024 * 1024):
            size += len(chunk)
            if size > distribution['bytes']:
                raise ValueError('Download exceeds expected size')
            hasher.update(chunk)
            output.write(chunk)
    if size != distribution['bytes'] or hasher.hexdigest() != distribution['sha256']:
        raise ValueError('Downloaded archive verification failed')


def contained(root, relative):
    p = PurePosixPath(relative)
    if p.is_absolute() or '..' in p.parts or '\\' in relative or ':' in relative:
        raise ValueError('Unsafe manifest path')
    target = (root / relative).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError('Destination escapes root')
    return target


def restore(archive, root, *, apply=False, ocr=False, calibration=False, ocr_python=''):
    root = root.resolve()
    manifest = json.loads((ROOT / 'RESTORE_MANIFEST.json').read_text(encoding='utf-8'))
    entries = [e for e in manifest['files'] if e['group'] == 'core'
               or (ocr and e['group'] == 'ocr') or (calibration and e['group'] == 'calibration')]
    settings = dict(manifest['settings'])
    settings.update(ocr_models='ocr_models' if ocr else '', ocr_python=ocr_python if ocr else '')
    config = (json.dumps(settings, indent=2) + '\n').encode()
    destinations = []
    # Validate every selected input and every destination before writing anything.
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate archive entries')
        for entry in entries:
            info = z.getinfo(entry['source'])
            if info.file_size != entry['bytes']:
                raise ValueError('Size mismatch: ' + entry['source'])
            data = z.read(info)
            if digest(data) != entry['sha256']:
                raise ValueError('SHA256 mismatch: ' + entry['source'])
            target = contained(root, entry['destination'])
            if target.exists() and (not target.is_file() or digest(target.read_bytes()) != entry['sha256']):
                raise ValueError('Refusing to overwrite: ' + entry['destination'])
            destinations.append((target, entry, data))
    config_path = contained(root, 'assets.local.json')
    if config_path.exists() and config_path.read_bytes() != config:
        raise ValueError('Existing assets.local.json differs; restore into a clean folder or merge manually')
    if apply:
        root.mkdir(parents=True, exist_ok=True)
        for target, entry, data in destinations:
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as f:
                f.write(data)
        if not config_path.exists():
            with config_path.open('xb') as f:
                f.write(config)
    result = {'mode': 'restored' if apply else 'verified-only', 'files': len(entries),
              'bytes': sum(e['bytes'] for e in entries), 'ocr': ocr, 'calibration': calibration}
    print(json.dumps(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, nargs='?')
    parser.add_argument('--download', action='store_true', help='Download the pinned GitHub Release assets')
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--apply', action='store_true', help='Write verified assets; default is verification only')
    parser.add_argument('--ocr', action='store_true')
    parser.add_argument('--ocr-python', default='', help='Path to a separately installed OCR Python')
    parser.add_argument('--calibration', action='store_true', help='Only for the original camera position/lighting')
    args = parser.parse_args()
    if bool(args.archive) == bool(args.download):
        parser.error('Provide an archive path or --download, but not both')
    if args.download:
        with tempfile.TemporaryDirectory(prefix='parkon-v53-') as directory:
            archive = Path(directory) / 'assets.zip'
            download(archive)
            restore(archive, args.root, apply=args.apply, ocr=args.ocr,
                    calibration=args.calibration, ocr_python=args.ocr_python)
    else:
        restore(args.archive, args.root, apply=args.apply, ocr=args.ocr,
                calibration=args.calibration, ocr_python=args.ocr_python)
