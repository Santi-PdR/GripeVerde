#!/usr/bin/env python3
"""Read the optional mod's metadata and javap its sound-screen injection, never load it.

GitHub annotations expose the short report via the checks API when artifact/log
hosts are inaccessible. Large input JARs and reports stay in runner temp storage.
"""
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile


def report(text):
    for offset in range(0, len(text), 2800):
        part = text[offset:offset + 2800].replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print('::notice title=Optional sound button inspection::' + part)


def main():
    jar = Path(sys.argv[1])
    report('Archive: ' + jar.name + '\nSHA-256: ' + hashlib.file_digest(jar.open('rb'), 'sha256').hexdigest())
    with zipfile.ZipFile(jar) as archive:
        report('Metadata: ' + '\n'.join(line for line in archive.read('META-INF/mods.toml').decode('utf-8').splitlines() if line.startswith(('modId=', 'version=', 'license='))))
        matches = []
        for entry in archive.infolist():
            if not entry.filename.endswith('.class') or entry.file_size > 2 * 1024 * 1024:
                continue
            data = archive.read(entry)
            if b'SoundOptionsScreen' in data or (b'ScreenEvent$Init' in data and b'music' in data.lower()):
                matches.append(entry.filename[:-6].replace('/', '.'))
        if len(matches) > 20:
            raise RuntimeError('Too many candidate classes; narrow the inspection first')
        report('Injection candidates: ' + repr(matches))
        for name in matches:
            result = subprocess.run(['javap', '-classpath', str(jar), '-p', '-c', '-constants', name],
                                    capture_output=True, text=True, check=True, timeout=30)
            text = result.stdout
            start = text.find('  public static void onScreenRender(')
            end = text.find('  public static void onClick(')
            if 0 <= start < end:
                text = text[:start] + text[end:]
            report(text)
    import urllib.request
    checks = [
        ('yt-dlp', 'https://github.com/yt-dlp/yt-dlp/releases/download/2026.10.26/SHA2-256SUMS', 'yt-dlp.exe'),
        ('deno', 'https://github.com/denoland/deno/releases/download/v2.9.8/deno-x86_64-pc-windows-msvc.zip.sha256sum', 'deno'),
        ('ffmpeg', 'https://github.com/BtbN/FFmpeg-Builds/releases/download/autobuild-2026-10-31-12-59/checksums.sha256', 'ffmpeg-n8.1.3-27-g8dca1586f4-win64-lgpl-shared-8.1.zip'),
    ]
    for name, url, needle in checks:
        with urllib.request.urlopen(url, timeout=30) as response:
            lines = response.read(65536).decode().splitlines()
        report(name + ' upstream checksum: ' + '\n'.join(lines if name == 'deno' else [line for line in lines if needle in line]))


if __name__ == '__main__':
    main()
