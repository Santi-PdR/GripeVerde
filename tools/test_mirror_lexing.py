#!/usr/bin/env python3
"""Exercise mirror lexical helpers without executing repository-wide checks on import."""
import ast
from pathlib import Path
import re
import unittest

SOURCE = (Path(__file__).resolve().parent / 'verify_mirrors.py').read_text()
TREE = ast.parse(SOURCE)
HELPERS = ast.Module(body=[node for node in TREE.body if isinstance(node, ast.FunctionDef)
                          and node.name in ('_blank', 'strip_for_literals', 'valid_num')], type_ignores=[])
NAMESPACE = {'re': re}
exec(compile(HELPERS, 'mirror_helpers', 'exec'), NAMESPACE)
strip = NAMESPACE['strip_for_literals']


class MirrorLexing(unittest.TestCase):
    def test_strings_cannot_start_comments(self):
        snippets = [
            'if (s.contains("://")) { return 42; }',
            'String url="https://example.org/{("; int n=7;',
            'String text="/* not a comment */"; int n=9;',
            r'String quote="escaped \" // still string"; int n=11;',
            "char slash='/'; char quote='\\''; int n=13;",
        ]
        for snippet in snippets:
            with self.subTest(snippet=snippet):
                cleaned = strip(snippet)
                self.assertEqual(len(cleaned), len(snippet))
                self.assertIn('42' if '42' in snippet else 'int n=', cleaned)
                self.assertEqual(cleaned.count('('), cleaned.count(')'))
                self.assertEqual(cleaned.count('{'), cleaned.count('}'))

    def test_comments_and_text_blocks_preserve_lines(self):
        snippet = 'int a=3; // 0xD20PL {\n/* " 0xBADG (\n more */ int b=5;\nString s="""\n// { 0xBADG\n"""; int c=7;'
        cleaned = strip(snippet)
        self.assertEqual(len(cleaned), len(snippet))
        self.assertEqual([i for i, c in enumerate(cleaned) if c == '\n'],
                         [i for i, c in enumerate(snippet) if c == '\n'])
        self.assertNotIn('0xBAD', cleaned)
        self.assertIn('int b=5;', cleaned)
        self.assertIn('int c=7;', cleaned)

    def test_real_bad_literal_and_imbalance_remain_detectable(self):
        cleaned = strip('String url="https://example.org"; if (ready) { int n=0xD20PL;')
        self.assertIn('0xD20PL', cleaned)
        self.assertFalse(NAMESPACE['valid_num']('0xD20PL'))
        self.assertEqual(cleaned.count('{') - cleaned.count('}'), 1)


if __name__ == '__main__':
    unittest.main()
