"""Phase 3: Check types and definite variable definitions before execution."""
from lexer import LanguageError

COLORS = set('black white red green blue navy gray grey orange purple yellow pink teal brown cyan magenta beige ivory tomato coral gold silver maroon lime indigo violet'.split())

class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}

    def error(self, node, message):
        raise LanguageError('Semantic', node['line'], node['column'], message)

    def analyze(self, ast):
        self.symbols = {}
        self.block(ast['body'], self.symbols)
        return self.symbols

    def expr_type(self, node, env):
        k = node['kind']
        if k == 'NUMBER': return 'number'
        if k == 'STRING': return 'string'
        if k in ('TRUE', 'FALSE'): return 'boolean'
        if k == 'IDENT':
            if node['value'] not in env:
                self.error(node, f"Undefined variable '{node['value']}'")
            return env[node['value']]
        if k == 'NEG':
            if self.expr_type(node['expr'], env) != 'number':
                self.error(node, 'Unary minus requires a number')
            return 'number'
        a = self.expr_type(node['left'], env)
        b = self.expr_type(node['right'], env)
        if k in ('==', '!='):
            if a != b: self.error(node, 'Comparison requires matching types')
            return 'boolean'
        if k in ('<', '>', '<=', '>='):
            if a != 'number' or b != 'number': self.error(node, 'Ordering requires numbers')
            return 'boolean'
        if k == '+' and a == b == 'string': return 'string'
        if a != 'number' or b != 'number': self.error(node, f'Operator {k} requires numbers (or two strings for +)')
        return 'number'

    def block(self, body, env):
        for n in body:
            k = n['kind']
            if k == 'LET':
                kind = self.expr_type(n['expr'], env)
                name = n['name']
                if name in env and env[name] != kind:
                    self.error(n, f"Type mismatch for '{name}': expected {env[name]}, got {kind}")
                env[name] = kind
            elif k in ('TITLE', 'TEXT', 'BUTTON', 'PRINT'):
                self.expr_type(n['expr'], env)
            elif k == 'IMAGE':
                if self.expr_type(n['expr'], env) != 'string': self.error(n, 'IMAGE requires a string path')
            elif k == 'LINK':
                if self.expr_type(n['label'], env) != 'string' or self.expr_type(n['url'], env) != 'string':
                    self.error(n, 'LINK requires two strings')
            elif k in ('COLOR', 'BACKGROUND'):
                if n['color'].lower() not in COLORS: self.error(n, f"Unsupported color '{n['color']}'")
            elif k in ('IF', 'WHILE'):
                if self.expr_type(n['cond'], env) != 'boolean': self.error(n, f'{k} condition must be boolean')
                # Block-local new variables; existing variables can be updated.
                if k == 'IF':
                    self.block(n['yes'], env.copy())
                    self.block(n['no'], env.copy())
                else:
                    self.block(n['body'], env.copy())
