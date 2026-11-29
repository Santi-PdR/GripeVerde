#!/usr/bin/env python3
"""Validate actual UI Ogg decoding/levels, not simulated sound-manager calls.

No audio device or listening test. CI requires libsndfile through soundfile/numpy.
"""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / 'src/main/resources/assets/gripeverde/sounds/ui'
REPORT = json.loads((ROOT / 'docs/qa/UI_AUDIO_LEVELS.json').read_text())


class UiAssets(unittest.TestCase):
    def test_inventory_hashes_and_event_coverage(self):
        self.assertEqual(len(REPORT), 22)
        self.assertEqual({row['file'] for row in REPORT}, {p.name for p in AUDIO.glob('*.ogg')})
        events = json.loads((ROOT / 'src/main/resources/assets/gripeverde/sounds.json').read_text())
        refs = {entry['name'].split('/')[-1]+'.ogg' for name, event in events.items() if name.startswith('ui.')
                for entry in event['sounds'] if isinstance(entry, dict)}
        self.assertEqual(refs, {row['file'] for row in REPORT})
        for row in REPORT:
            with self.subTest(file=row['file']):
                self.assertEqual(hashlib.sha256((AUDIO/row['file']).read_bytes()).hexdigest(), row['sha256'])

    def test_actual_decoding_and_peak_headroom(self):
        try:
            import soundfile as sf
            import numpy as np
        except ImportError:
            if '--require-decode' in sys.argv:
                self.fail('soundfile and numpy required for audio decoding in CI')
            self.skipTest('decoder unavailable; CI must decode actual Ogg assets')
        for row in REPORT:
            with self.subTest(file=row['file']):
                samples, rate = sf.read(AUDIO/row['file'])
                self.assertEqual(rate, row['rate'])
                self.assertEqual(samples.ndim, 1, 'UI effects must remain mono/relative')
                self.assertTrue(np.isfinite(samples).all())
                self.assertGreater(len(samples), 0)
                peak = float(np.abs(samples).max())
                self.assertGreaterEqual(peak, 0.60, 'effect regressed to a nearly silent recording')
                self.assertLessEqual(peak, 0.95, 'decoded Vorbis overshoot clips at 0dBFS')
                self.assertAlmostEqual(peak, row['peak'], delta=0.005)
                self.assertAlmostEqual(len(samples)/rate, row['seconds'], delta=0.003)
        print('UI Ogg: all 22 decoded with headroom, stable durations and mono output')

    def test_ci_requires_decoder(self):
        for file in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_ui_assets.py --require-decode', (ROOT/file).read_text())


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-decode'])
