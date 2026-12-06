#!/usr/bin/env python3
"""Size-report checks with tiny ZIP fixtures; not native runtime benchmarks."""
from pathlib import Path
import json
import tempfile
import unittest
import zipfile
from report_mod_size import inspect, verify_localized_resources


class SizeReport(unittest.TestCase):
    def make_jar(self, path, stale=False, mismatch=False):
        prefix = 'gripeverde/music-runtime/'
        payload = b'compressed fixture'
        report = dict(upstream_bytes=100, packaged_bytes=30,
                      archives=[dict(name='ffmpeg.zip', packaged_bytes=1 if mismatch else len(payload))])
        with zipfile.ZipFile(path, 'w') as jar:
            jar.writestr(prefix + 'compression-report.json', json.dumps(report))
            jar.writestr(prefix + 'ffmpeg.zip.xz', payload)
            if stale:
                jar.writestr(prefix + 'ffmpeg.zip', b'obsolete duplicated payload')

    def test_actual_jar_byte_count_and_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar)
            result = inspect(jar)
            self.assertEqual(result['jar_bytes'], jar.stat().st_size)
            self.assertEqual(len(result['sha256']), 64)
            self.assertEqual(result['packaged_bytes'], 30)

    def test_rejects_stale_upstream_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar, stale=True)
            with self.assertRaisesRegex(ValueError, 'retained'):
                inspect(jar)

    def test_rejects_misreported_payload_size(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar, mismatch=True)
            with self.assertRaisesRegex(ValueError, 'does not match'):
                inspect(jar)

    def test_locale_dedup_preserves_unique_translations_and_json(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'changelog').mkdir()
            (root / 'lang').mkdir()
            documents = {'en_us.md': b'English', 'en_gb.md': b'English',
                         'es_es.md': b'Espanol', 'es_uy.md': b'Espanol', 'es_mx.md': b'Unique'}
            for name, data in documents.items():
                (root / 'changelog' / name).write_bytes(data)
            (root / 'lang/es_uy.json').write_bytes(b'{"keep":"regional"}')
            def make(duplicate=False, missing=False, missing_json=False):
                path = root / 'mod.jar'
                with zipfile.ZipFile(path, 'w') as jar:
                    for name in ('en_us.md', 'es_es.md', 'es_mx.md'):
                        if not (missing and name == 'es_mx.md'):
                            jar.writestr('assets/gripeverde/changelog/' + name, documents[name])
                    if duplicate:
                        jar.writestr('assets/gripeverde/changelog/es_uy.md', documents['es_uy.md'])
                    if not missing_json:
                        jar.writestr('assets/gripeverde/lang/es_uy.json', (root / 'lang/es_uy.json').read_bytes())
                return zipfile.ZipFile(path)
            with make() as jar:
                self.assertEqual(verify_localized_resources(jar, root)['omitted_identical_changelogs'], ['en_gb.md', 'es_uy.md'])
            for kwargs, reason in (({'duplicate': True}, 'Duplicate'), ({'missing': True}, 'Unique'), ({'missing_json': True}, 'JSON')):
                with make(**kwargs) as jar, self.assertRaisesRegex(ValueError, reason):
                    verify_localized_resources(jar, root)


if __name__ == '__main__':
    unittest.main()
