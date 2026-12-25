"""Compile the library packs for EVO archive; keep the source launcher CAS for RAM.

Requires MicroPython v1.12 mpy-cross, not the v1.29 sizing compiler.
The EVO ABI is MPY v5, feature flags 3, with 31-bit small integers.

--lines is a developer build (default output dist/archive-lines, never shipped): the same packs
with line-number tables, so a native or device traceback names lines build/linemap.py can map.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import bundle
import squeeze

COMPILER_REVISION = '1f371947309c5ea6023b6d9065415697cbc75578'
LAUNCHERS = {'CAS.py'}
HEADER = b'M\x05\x03\x1f'


# Every shipped pack: no line-number tables, which stay in the heap with each loaded function
# (docs/notes/PACKAGING.md, "Compiler and ABI"). build/release.py sizes the packs the same way.
OPT = ['-O3']


def compile_archive(package, output, compiler, lines=False):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    source_dir = output / 'source'
    source_dir.mkdir(exist_ok=True)
    for stale in list(output.glob('*.mpy')) + list(output.glob('*.py')):
        stale.unlink()                    # never mix objects from different builds
    man = bundle.load_manifest()
    result = {'schema': 2, 'version': 'packs-v1', 'compilerRevision': COMPILER_REVISION,
              'abi': 'MPY v5.3 / 31-bit small ints', 'runtimeCompilation': False,
              'files': []}
    if lines:
        result['lineTables'] = True       # build/archive_zip.py refuses to ship it
    with zipfile.ZipFile(package) as archive:
        meta = json.loads(archive.read('release.json'))
        if meta.get('format') != 'packs-v1':
            raise ValueError('not a pack release: ' + str(meta.get('format')))
        result['release'] = meta['release']
        for name, info in sorted(meta['files'].items()):
            source = archive.read(name)
            if len(source) != info['bytes'] or hashlib.sha256(source).hexdigest() != info['sha256']:
                raise ValueError('source checksum mismatch: ' + name)
            (source_dir / name).write_bytes(source)
            launcher = name in LAUNCHERS
            module = name[:-3]
            if launcher:
                target = output / name
                target.write_bytes(source)
            else:
                target = output / (module + '.mpy')
                subprocess.run([str(compiler), '-mcache-lookup-bc', '-msmall-int-bits=31'] +
                               ([] if lines else OPT) +
                               ['-s', module, '-o', str(target), str(source_dir / name)], check=True)
                data = target.read_bytes()
                if data[:4] != HEADER:
                    raise ValueError('wrong EVO bytecode ABI: ' + target.name)
                if not lines:
                    data = squeeze.squeeze(data)
                    target.write_bytes(data)
                if len(data) > man.PACKMAX:
                    raise ValueError('%s is %d bytes, over PACKMAX %d' % (target.name, len(data), man.PACKMAX))
            data = target.read_bytes()
            result['files'].append(dict(name=target.name, module=module,
                kind='source' if launcher else 'bytecode',
                destination='ram' if launcher else 'archive', bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest(), sourceBytes=info['bytes'],
                sourceSha256=info['sha256'], pack=meta['kinds'].get(module, 'launcher')))
    result['totalBytes'] = sum(f['bytes'] for f in result['files'])
    result['ramSourceBytes'] = sum(f['bytes'] for f in result['files'] if f['destination'] == 'ram')
    (output / 'archive.json').write_text(json.dumps(result, indent=2) + '\n', 'ascii')
    (source_dir / 'release.json').write_text(json.dumps(meta, indent=1, sort_keys=True) + '\n',
                                             'ascii')
    print('%d files; %d bytecode/source bytes; %d launcher source bytes in RAM' %
          (len(result['files']), result['totalBytes'], result['ramSourceBytes']))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=ROOT / 'dist/microcas-packs.zip')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--mpy-cross', type=Path, required=True)
    parser.add_argument('--lines', action='store_true',
                        help='developer build with line numbers (default --out dist/archive-lines)')
    args = parser.parse_args()
    out = args.out or ROOT / ('dist/archive-lines' if args.lines else 'dist/archive')
    compile_archive(args.package, out, args.mpy_cross, args.lines)
