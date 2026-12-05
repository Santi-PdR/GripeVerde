#!/usr/bin/env python3
"""Report real built-JAR size separately from native distribution compression."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile


def verify_localized_resources(archive, resources):
    """Compare actual JAR against sources; unique translations must never disappear."""
    resources = Path(resources)
    prefix = 'assets/gripeverde/'
    omitted = []
    names = set(archive.namelist())
    for source in sorted((resources / 'changelog').glob('*.md')):
        family = 'es_es.md' if source.name.startswith('es_') else 'en_us.md' if source.name.startswith('en_') else source.name
        canonical = source.with_name(family)
        duplicate = source != canonical and canonical.is_file() and source.read_bytes() == canonical.read_bytes()
        member = prefix + 'changelog/' + source.name
        if duplicate:
            if member in names:
                raise ValueError('Duplicate regional changelog retained: ' + source.name)
            omitted.append(source.name)
        elif member not in names or archive.read(member) != source.read_bytes():
            raise ValueError('Unique/canonical changelog missing or altered: ' + source.name)
    for source in sorted((resources / 'lang').glob('*.json')):
        member = prefix + 'lang/' + source.name
        if member not in names or archive.read(member) != source.read_bytes():
            raise ValueError('Locale JSON missing or altered: ' + source.name)
    return dict(omitted_identical_changelogs=omitted)


def inspect(jar, resources=None):
    jar = Path(jar)
    with zipfile.ZipFile(jar) as archive:
        locales = verify_localized_resources(archive, resources) if resources is not None else {}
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
                largest_entries=largest, **locales)


def main():
    jars = list(Path('build/libs').glob('gripeverde-*.jar')) if len(sys.argv) == 1 else [Path(sys.argv[1])]
    if len(jars) != 1:
        raise SystemExit('Expected exactly one built mod JAR')
    resources = Path(__file__).resolve().parents[1] / 'src/main/resources/assets/gripeverde'
    result = inspect(jars[0], resources)
    print(json.dumps(result, indent=2))
    print('::notice title=Compact mod footprint::JAR=' + str(result['jar_bytes'])
          + ' bytes; native distributions=' + str(result['upstream_bytes']) + ' -> '
          + str(result['packaged_bytes']) + ' bytes (decoder included); SHA-256=' + result['sha256'])


if __name__ == '__main__':
    main()
