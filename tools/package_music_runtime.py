#!/usr/bin/env python3
"""Bundle pinned native distributions at build time; never download code in Minecraft.

Large archives live in the Gradle cache/build output, not Git. The lock pins both
release paths and SHA-256. All distribution contents (including notices) remain unmodified; ZIPs are
losslessly repacked as stored ZIP streams inside XZ to avoid double compression. Only required executables/DLLs are installed at runtime.
"""
from pathlib import Path, PurePosixPath
import hashlib
import json
import lzma
import tempfile
import os
import re
import shutil
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'tools/music-runtime.lock.json'
OUTPUT = ROOT / 'build/generated/musicRuntime/gripeverde/music-runtime'
MAX_ARCHIVE = 256 * 1024 * 1024


def sha256(path):
    with Path(path).open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def fetch(asset, cache):
    expected = asset['sha256']
    if not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('Invalid locked SHA-256')
    target = cache / expected
    if target.is_file() and sha256(target) == expected:
        return target
    url = asset['url']
    if not url.startswith('https://github.com/') or '/releases/download/' not in url:
        raise ValueError('Only explicitly pinned GitHub release assets are accepted')
    temporary = cache / (expected + '.part')
    try:
        with urllib.request.urlopen(url, timeout=90) as response, temporary.open('wb') as destination:
            total = 0
            while chunk := response.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_ARCHIVE:
                    raise ValueError('Runtime archive too large')
                destination.write(chunk)
        if sha256(temporary) != expected:
            raise ValueError('Runtime checksum mismatch: ' + asset['name'])
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return target


def inventory(asset, path):
    if asset['kind'] == 'raw':
        return [(asset['name'], asset['name'], path.stat().st_size, sha256(path))]
    files = []
    with zipfile.ZipFile(path) as archive:
        total = sum(info.file_size for info in archive.infolist())
        if total > 1024 * 1024 * 1024:
            raise ValueError('Unpacked runtime too large')
        for info in archive.infolist():
            name = PurePosixPath(info.filename).name
            selected = name == 'deno.exe' if asset['name'] == 'deno.zip' else (
                '/bin/' in '/' + info.filename and (name in ('ffmpeg.exe', 'ffprobe.exe') or name.endswith('.dll')))
            if not selected:
                continue
            if not re.fullmatch('[A-Za-z0-9_.-]+', name) or info.file_size > MAX_ARCHIVE:
                raise ValueError('Unsafe native filename/size')
            with archive.open(info) as source:
                digest = hashlib.file_digest(source, 'sha256').hexdigest()
            files.append((name, info.filename, info.file_size, digest))
    return files


def compact_zip(source, destination):
    """Retain every entry byte, including upstream notices, with solid XZ/BCJ."""
    with tempfile.TemporaryDirectory(prefix='gv-runtime-', dir=destination.parent) as temp:
        stored = Path(temp) / 'distribution.zip'
        with zipfile.ZipFile(source) as original, zipfile.ZipFile(stored, 'w', compression=zipfile.ZIP_STORED) as target:
            target.comment = original.comment
            for entry in original.infolist():
                info = zipfile.ZipInfo(entry.filename, entry.date_time)
                info.external_attr = entry.external_attr
                info.comment = entry.comment
                with original.open(entry) as inp, target.open(info, 'w', force_zip64=True) as out:
                    shutil.copyfileobj(inp, out, 1024 * 1024)
        with stored.open('rb') as inp, lzma.open(destination, 'wb', filters=[
                {'id': lzma.FILTER_X86}, {'id': lzma.FILTER_LZMA2, 'preset': 6}]) as out:
            shutil.copyfileobj(inp, out, 1024 * 1024)


def package(lock, output, cache):
    if lock.get('platform') != 'windows-x86_64':
        raise ValueError('Unsupported runtime platform')
    for asset in lock['assets']:
        if asset['kind'] not in ('raw', 'zip') or not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]*', asset['name']):
            raise ValueError('Unsafe runtime archive name/kind')
    cache.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    decoder = ROOT / 'tools/vendor/xz-1.10.jar'
    decoder_info = json.loads((ROOT / 'tools/vendor/xz-1.10.json').read_text())
    if sha256(decoder) != decoder_info['jar_sha256'] or decoder.stat().st_size != decoder_info['jar_size']:
        raise ValueError('Embedded decoder checksum mismatch')
    shutil.copyfile(decoder, output / 'xz-decoder.jar')
    # Native versions/hashes are unchanged: reuse an already verified extraction.
    lines = ['id=' + hashlib.sha256(json.dumps(lock, sort_keys=True).encode()).hexdigest()[:20],
             'platform=windows-x86_64', 'decoder.name=xz-decoder.jar',
             'decoder.size=' + str(decoder.stat().st_size), 'decoder.sha256=' + decoder_info['jar_sha256']]
    native = []
    names = set()
    report = []
    expected_outputs = {'bundle.properties', 'provenance.json', 'THIRD_PARTY_MUSIC.md',
                        'xz-decoder.jar', 'compression-report.json', 'decoder-provenance.json', 'licenses'}
    for index, asset in enumerate(lock['assets']):
        archive = fetch(asset, cache)
        contents = inventory(asset, archive)
        packed_name = asset['name'] + ('.xz' if asset['kind'] == 'zip' else '')
        packed = output / packed_name
        temporary = output / (packed_name + '.part')
        try:
            if asset['kind'] == 'zip':
                compact_zip(archive, temporary)
            else:
                shutil.copyfile(archive, temporary)
            temporary.replace(packed)
        finally:
            temporary.unlink(missing_ok=True)
        expected_outputs.add(packed_name)
        report.append(dict(name=asset['name'], upstream_bytes=archive.stat().st_size,
                           packaged_bytes=packed.stat().st_size, sha256=sha256(packed)))
        prefix = f'archive.{index}.'
        lines.extend([prefix + 'name=' + packed_name, prefix + 'sha256=' + sha256(packed),
                      prefix + 'size=' + str(packed.stat().st_size),
                      prefix + 'kind=' + ('zip.xz' if asset['kind'] == 'zip' else asset['kind'])])
        for name, entry, size, digest in contents:
            if name in names:
                raise ValueError('Duplicate native filename')
            names.add(name)
            native.append((index, name, entry, size, digest))
    if not {'yt-dlp.exe', 'ffmpeg.exe', 'ffprobe.exe', 'deno.exe'} <= names:
        raise ValueError('Missing embedded music executable')
    lines.extend(['archive.count=' + str(len(lock['assets'])), 'file.count=' + str(len(native))])
    for index, (source, name, entry, size, digest) in enumerate(native):
        prefix = f'file.{index}.'
        lines.extend([prefix + 'archive=' + str(source), prefix + 'name=' + name,
                      prefix + 'entry=' + entry, prefix + 'size=' + str(size), prefix + 'sha256=' + digest])
    (output / 'bundle.properties').write_text('\n'.join(lines) + '\n', encoding='ascii')
    (output / 'provenance.json').write_text(json.dumps(lock, indent=2) + '\n')
    (output / 'decoder-provenance.json').write_text(json.dumps(decoder_info, indent=2) + '\n')
    summary = dict(archives=report, upstream_bytes=sum(a['upstream_bytes'] for a in report),
                   packaged_bytes=sum(a['packaged_bytes'] for a in report) + decoder.stat().st_size)
    (output / 'compression-report.json').write_text(json.dumps(summary, indent=2) + '\n')
    # Remove obsolete upstream ZIPs from incremental Gradle builds, never cache downloads.
    for child in output.iterdir():
        if child.name not in expected_outputs:
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    print('Runtime archive bytes: ' + str(summary['upstream_bytes']) + ' -> '
          + str(summary['packaged_bytes']) + ' (including embedded decoder)')
    shutil.copyfile(ROOT / 'docs/THIRD_PARTY_MUSIC.md', output / 'THIRD_PARTY_MUSIC.md')
    shutil.copytree(ROOT / 'docs/licenses/music', output / 'licenses', dirs_exist_ok=True)
    print('Embedded music runtime: ' + str(len(native)) + ' verified executable/DLL files')


def main():
    lock = json.loads(LOCK.read_text())
    home = Path(os.environ.get('GRADLE_USER_HOME', str(Path.home() / '.gradle')))
    package(lock, OUTPUT, home / 'caches/gripeverde-music-runtime')


if __name__ == '__main__':
    main()
