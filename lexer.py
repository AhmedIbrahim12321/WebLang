"""Phase 1: Convert characters into tokens with source positions."""
import re
import json
from dataclasses import dataclass

KEYWORDS = set('PAGE END LET PRINT TITLE TEXT BUTTON IMAGE LINK COLOR BACKGROUND IF THEN ELSE WHILE DO TRUE FALSE'.split())

@dataclass(frozen=True)
class Token:
    kind: str
    value: object
    line: int
    column: int

class LanguageError(Exception):
    def __init__(self, phase, line, column, message):
        super().__init__(f'{phase} Error (line {line}, column {column}): {message}')

PATTERN = re.compile(r'(?P<STRING>"(?:\\.|[^"\\\n])*")|(?P<NUMBER>\d+(?:\.\d+)?)|(?P<IDENT>[A-Za-z_][A-Za-z_0-9]*)|(?P<OP>==|!=|<=|>=|[+*/<>=-])|(?P<LPAREN>\()|(?P<RPAREN>\))|(?P<COMMENT>\#[^\n]*)|(?P<SPACE>[ \t\r]+)|(?P<NEWLINE>\n)|(?P<BAD>.)')

def tokenize(source):
    tokens = []
    line, col = 1, 1
    for match in PATTERN.finditer(source):
        kind, value = match.lastgroup, match.group()
        if kind == 'BAD':
            raise LanguageError('Lexical', line, col, f'Unexpected character {value!r}')
        if kind == 'STRING':
            try:
                value = json.loads(value)
            except ValueError:
                raise LanguageError('Lexical', line, col, 'Invalid string escape') from None
        elif kind == 'NUMBER':
            value = float(value) if '.' in value else int(value)
        elif kind == 'IDENT' and value.upper() in KEYWORDS:
            kind, value = value.upper(), value.upper()
        elif kind == 'OP':
            kind = value
        if kind not in ('SPACE', 'COMMENT'):
            tokens.append(Token(kind, value, line, col))
        if kind == 'NEWLINE':
            line, col = line + 1, 1
        else:
            col += len(match.group())
    tokens.append(Token('EOF', '', line, col))
    return tokens
