"""Connect all compiler phases and preserve intermediate results."""
from dataclasses import dataclass, field
from lexer import tokenize, LanguageError
from parser import Parser
from semantic import SemanticAnalyzer
from interpreter import Interpreter
from code_generator import generate_html

@dataclass
class Result:
    tokens: list = field(default_factory=list)
    ast: dict = field(default_factory=dict)
    types: dict = field(default_factory=dict)
    values: dict = field(default_factory=dict)
    console: list = field(default_factory=list)
    html: str = ''
    stages: list = field(default_factory=list)
    error: str = ''


def compile_source(source):
    r = Result()
    try:
        r.tokens = tokenize(source)
        r.stages.append('Lexical analysis: OK')
        r.ast = Parser(r.tokens).parse()
        r.stages.append('Syntax analysis: OK')
        r.types = SemanticAnalyzer().analyze(r.ast)
        r.stages.append('Semantic analysis: OK')
        actions, r.console, r.values = Interpreter().run(r.ast)
        r.stages.append('AST interpretation: OK')
        r.html = generate_html(r.ast['title'], actions)
        r.stages.append('HTML generation: OK')
    except (LanguageError, RecursionError, OverflowError, ValueError) as exc:
        r.error = str(exc)
    return r
