#!/usr/bin/env python3
"""Bundle pinned native distributions at build time; never download code in Minecraft.

Large archives live in the Gradle cache/build output, not Git. The lock pins both
release paths and SHA-256. Original distributions (including their notices) are
kept intact in the JAR. Only required executables/DLLs are installed at runtime.
"""
from pathlib import Path, PurePosixPath
import hashlib
import json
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


def package(lock, output, cache):
    cache.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    lines = ['id=' + hashlib.sha256(json.dumps(lock, sort_keys=True).encode()).hexdigest()[:20],
             'platform=windows-x86_64']
    native = []
    names = set()
    for index, asset in enumerate(lock['assets']):
        archive = fetch(asset, cache)
        shutil.copyfile(archive, output / asset['name'])
        prefix = f'archive.{index}.'
        lines.extend([prefix + 'name=' + asset['name'], prefix + 'sha256=' + asset['sha256'],
                      prefix + 'size=' + str(archive.stat().st_size), prefix + 'kind=' + asset['kind']])
        for name, entry, size, digest in inventory(asset, archive):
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
    shutil.copyfile(ROOT / 'docs/THIRD_PARTY_MUSIC.md', output / 'THIRD_PARTY_MUSIC.md')
    shutil.copytree(ROOT / 'docs/licenses/music', output / 'licenses', dirs_exist_ok=True)
    print('Embedded music runtime: ' + str(len(native)) + ' verified executable/DLL files')


def main():
    lock = json.loads(LOCK.read_text())
    home = Path(os.environ.get('GRADLE_USER_HOME', str(Path.home() / '.gradle')))
    package(lock, OUTPUT, home / 'caches/gripeverde-music-runtime')


if __name__ == '__main__':
    main()
