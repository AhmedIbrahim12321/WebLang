import unittest
from pathlib import Path
from compiler import compile_source

class CompilerTests(unittest.TestCase):
    def run_body(self, body):
        return compile_source('PAGE "Test"\n' + body + '\nEND')

    def test_demo(self):
        r = compile_source((Path(__file__).parent / 'examples/demo.web').read_text())
        self.assertEqual(r.error, '')
        self.assertEqual(r.console, ['20'])
        self.assertEqual(r.values['i'], 4)
        self.assertIn('Success!', r.html)
        self.assertNotIn('Try again', r.html)
        for i in (1, 2, 3): self.assertIn(f'>{i}</p>', r.html)

    def test_precedence(self):
        r = self.run_body('PRINT 2 + 3 * 4\nPRINT (2 + 3) * 4\nPRINT -2 * 3')
        self.assertEqual(r.console, ['14', '20', '-6'])

    def test_lexical(self): self.assertIn('Lexical Error', self.run_body('PRINT @').error)
    def test_syntax(self): self.assertIn('Syntax Error', compile_source('PAGE "x"\nTEXT "y"').error)
    def test_undefined(self): self.assertIn('Undefined variable', self.run_body('TEXT x').error)
    def test_types(self): self.assertIn('Type mismatch', self.run_body('LET x = 1\nLET x = "s"').error)
    def test_zero(self): self.assertIn('Division by zero', self.run_body('PRINT 1 / 0').error)
    def test_loop_limit(self): self.assertIn('Execution limit', self.run_body('WHILE TRUE DO\nEND').error)
    def test_scope(self): self.assertIn('Undefined variable', self.run_body('IF TRUE THEN\nLET x = 1\nEND\nPRINT x').error)
    def test_html_escape(self): self.assertIn('&lt;script&gt;', self.run_body('TEXT "<script>"').html)
    def test_color(self): self.assertIn('Unsupported color', self.run_body('COLOR nonsense').error)
    def test_link(self): self.assertIn('Generation Error', self.run_body('LINK "bad" "javascript:alert(1)"').error)

if __name__ == '__main__': unittest.main()
