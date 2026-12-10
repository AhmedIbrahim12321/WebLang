"""Phase 2: Recursive descent parser. AST nodes are Python dictionaries."""
from lexer import LanguageError

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    @property
    def current(self):
        return self.tokens[self.i]

    def take(self):
        token = self.current
        self.i += 1
        return token

    def accept(self, kind):
        if self.current.kind == kind:
            return self.take()
        return None

    def expect(self, kind):
        token = self.current
        if token.kind != kind:
            raise LanguageError('Syntax', token.line, token.column, f'Expected {kind}, got {token.kind}')
        return self.take()

    def blanks(self):
        while self.accept('NEWLINE'):
            pass

    def eol(self):
        if self.current.kind != 'EOF':
            self.expect('NEWLINE')
            self.blanks()

    def node(self, token, **fields):
        return dict(kind=token.kind, line=token.line, column=token.column, **fields)

    def parse(self):
        self.blanks()
        start = self.expect('PAGE')
        title = self.expect('STRING').value
        self.eol()
        body = self.block({'END'})
        self.expect('END')
        self.eol()
        self.expect('EOF')
        return self.node(start, title=title, body=body)

    def block(self, stops):
        body = []
        self.blanks()
        while self.current.kind not in stops:
            if self.current.kind == 'EOF':
                self.expect('END')
            body.append(self.statement())
            self.eol()
        return body

    def statement(self):
        t = self.take()
        if t.kind == 'LET':
            name = self.expect('IDENT').value
            self.expect('=')
            return self.node(t, name=name, expr=self.expression())
        if t.kind in ('TITLE', 'TEXT', 'BUTTON', 'IMAGE', 'PRINT'):
            return self.node(t, expr=self.expression())
        if t.kind == 'LINK':
            label = self.expression()
            url = self.expression()
            return self.node(t, label=label, url=url)
        if t.kind in ('COLOR', 'BACKGROUND'):
            color = self.current
            if color.kind not in ('IDENT', 'STRING'):
                self.expect('IDENT')
            self.take()
            return self.node(t, color=color.value)
        if t.kind == 'IF':
            cond = self.expression()
            self.expect('THEN')
            self.eol()
            yes = self.block({'ELSE', 'END'})
            no = []
            if self.accept('ELSE'):
                self.eol()
                no = self.block({'END'})
            self.expect('END')
            return self.node(t, cond=cond, yes=yes, no=no)
        if t.kind == 'WHILE':
            cond = self.expression()
            self.accept('DO')
            self.eol()
            body = self.block({'END'})
            self.expect('END')
            return self.node(t, cond=cond, body=body)
        raise LanguageError('Syntax', t.line, t.column, f'Unknown statement {t.value!r}')

    def expression(self):
        left = self.additive()
        if self.current.kind in ('==', '!=', '<', '>', '<=', '>='):
            op = self.take()
            return self.node(op, left=left, right=self.additive())
        return left

    def additive(self):
        left = self.term()
        while self.current.kind in ('+', '-'):
            op = self.take()
            left = self.node(op, left=left, right=self.term())
        return left

    def term(self):
        left = self.factor()
        while self.current.kind in ('*', '/'):
            op = self.take()
            left = self.node(op, left=left, right=self.factor())
        return left

    def factor(self):
        t = self.take()
        if t.kind in ('NUMBER', 'STRING', 'IDENT'):
            return self.node(t, value=t.value)
        if t.kind in ('TRUE', 'FALSE'):
            return self.node(t, value=t.kind == 'TRUE')
        if t.kind == '-':
            return dict(kind='NEG', line=t.line, column=t.column, expr=self.factor())
        if t.kind == 'LPAREN':
            value = self.expression()
            self.expect('RPAREN')
            return value
        raise LanguageError('Syntax', t.line, t.column, f'Expected expression, got {t.kind}')
