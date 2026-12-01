#!/usr/bin/env python3
"""Report real built-JAR size separately from native distribution compression."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile


def inspect(jar):
    jar = Path(jar)
    with zipfile.ZipFile(jar) as archive:
        prefix = 'gripeverde/music-runtime/'
        report = json.loads(archive.read(prefix + 'compression-report.json'))
        if archive.testzip() is not None:
            raise ValueError('JAR CRC validation failed')
        stale = {prefix + a['name'] for a in report['archives'] if a['name'].endswith('.zip')}
        if stale.intersection(archive.namelist()):
            raise ValueError('Uncompressed upstream ZIP retained beside compact runtime')
        for item in report['archives']:
            name = item['name'] + ('.xz' if item['name'].endswith('.zip') else '')
            info = archive.getinfo(prefix + name)
            if info.file_size != item['packaged_bytes']:
                raise ValueError('Runtime size report does not match JAR')
        if report['upstream_bytes'] > 1024 * 1024 and report['packaged_bytes'] >= report['upstream_bytes']:
            raise ValueError('Compact runtime does not reduce the real native payload')
        entries = sorted(archive.infolist(), key=lambda e: e.compress_size, reverse=True)
        largest = [{'name': e.filename, 'jar_bytes': e.compress_size} for e in entries[:8]]
    with jar.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    return dict(jar_bytes=jar.stat().st_size,
                sha256=digest,
                upstream_bytes=report['upstream_bytes'], packaged_bytes=report['packaged_bytes'],
                largest_entries=largest)


def main():
    jars = list(Path('build/libs').glob('gripeverde-*.jar')) if len(sys.argv) == 1 else [Path(sys.argv[1])]
    if len(jars) != 1:
        raise SystemExit('Expected exactly one built mod JAR')
    result = inspect(jars[0])
    print(json.dumps(result, indent=2))
    print('::notice title=Compact mod footprint::JAR=' + str(result['jar_bytes'])
          + ' bytes; native distributions=' + str(result['upstream_bytes']) + ' -> '
          + str(result['packaged_bytes']) + ' bytes (decoder included); SHA-256=' + result['sha256'])


if __name__ == '__main__':
    main()
