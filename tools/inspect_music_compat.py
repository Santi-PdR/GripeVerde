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
    for offset in range(0, len(text), 45000):
        part = text[offset:offset + 45000].replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print('::notice title=Optional sound button inspection::' + part)


def main():
    jar = Path(sys.argv[1])
    report('Archive: ' + jar.name + '\nSHA-256: ' + hashlib.file_digest(jar.open('rb'), 'sha256').hexdigest())
    with zipfile.ZipFile(jar) as archive:
        report(archive.read('META-INF/mods.toml').decode('utf-8'))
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
            report(result.stdout)


if __name__ == '__main__':
    main()
