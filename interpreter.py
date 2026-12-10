"""Phase 4A: Execute the AST, collecting output and page-building commands."""
import operator
from lexer import LanguageError

OPS = {'+': operator.add, '-': operator.sub, '*': operator.mul, '/': operator.truediv,
       '==': operator.eq, '!=': operator.ne, '<': operator.lt, '>': operator.gt,
       '<=': operator.le, '>=': operator.ge}

class Interpreter:
    def __init__(self, max_steps=10000):
        self.values = {}
        self.actions = []
        self.console = []
        self.steps = 0
        self.max_steps = max_steps

    def error(self, n, message):
        raise LanguageError('Runtime', n['line'], n['column'], message)

    def tick(self, n):
        self.steps += 1
        if self.steps > self.max_steps:
            self.error(n, 'Execution limit reached; check for an infinite loop')

    def evaluate(self, n):
        k = n['kind']
        if k == 'IDENT': return self.values[n['value']]
        if k in ('NUMBER', 'STRING', 'TRUE', 'FALSE'): return n['value']
        if k == 'NEG': return -self.evaluate(n['expr'])
        a, b = self.evaluate(n['left']), self.evaluate(n['right'])
        if k == '/' and b == 0: self.error(n, 'Division by zero')
        return OPS[k](a, b)

    def run(self, ast):
        self.block(ast['body'])
        return self.actions, self.console, self.values

    def scoped_block(self, body):
        existing = set(self.values)
        self.block(body)
        for name in set(self.values) - existing:
            del self.values[name]

    def block(self, body):
        for n in body:
            self.tick(n)
            k = n['kind']
            if k == 'LET': self.values[n['name']] = self.evaluate(n['expr'])
            elif k == 'PRINT': self.console.append(str(self.evaluate(n['expr'])))
            elif k == 'IF': self.scoped_block(n['yes'] if self.evaluate(n['cond']) else n['no'])
            elif k == 'WHILE':
                while self.evaluate(n['cond']):
                    self.tick(n)
                    self.scoped_block(n['body'])
            elif k in ('COLOR', 'BACKGROUND'):
                self.actions.append((n, n['color'].lower()))
            elif k == 'LINK': self.actions.append((n, (self.evaluate(n['label']), self.evaluate(n['url']))))
            else: self.actions.append((n, self.evaluate(n['expr'])))
