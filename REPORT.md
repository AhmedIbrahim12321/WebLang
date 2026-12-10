# WebLang: Design Report

**Course:** Compiler Construction  
**Goal:** Build an educational custom language in Python that evaluates programs and generates static web pages.

## Language and grammar
WebLang uses line-oriented statements and explicit END delimiters, avoiding indentation-dependent parsing. PAGE encloses a program. LET, PRINT, IF/ELSE and WHILE implement general programming features; TITLE, TEXT, BUTTON, IMAGE, LINK, COLOR and BACKGROUND describe a website. Expressions support numbers, strings, booleans, arithmetic, comparisons and parentheses. The complete EBNF is in grammar.txt.

## Implementation
1. **Lexical analysis:** A regular-expression scanner produces typed tokens with source positions, skipping spaces and comments. Unrecognized characters produce lexical errors.
2. **Syntax analysis:** A handwritten recursive-descent parser constructs a dictionary-based AST. Separate expression, additive, term and factor methods implement precedence; nested blocks are terminated with END.
3. **Semantic analysis:** A symbol table tracks statically known types. The checker rejects undefined variables, conflicting assignments, invalid operand types and non-boolean conditions. New variables inside conditional and loop blocks are local; existing bindings can be updated.
4. **Interpretation and generation:** An AST interpreter evaluates expressions, executes conditions and loops, prints values and collects evaluated page actions. A second pass generates HTML/CSS from those actions. This meets the interpreter option of the provided project description while adding a domain-specific HTML generator (not Python bytecode or C-like code).

## User interface and testing
The Tkinter interface presents the source, tokens, AST, symbols, output HTML and compiler messages. A preview button opens the generated page in the browser. The CLI also supports input files. Tests cover successful compilation, precedence, lexical/syntax/semantic/runtime errors, loop protection, variable scope and HTML escaping.

## Sample output
The demo program computes `10 + 5 * 2`, prints `20`, renders a success message, and renders 1, 2 and 3 using a loop. The example outputs are included. The deliberately invalid example references an undefined variable and yields a semantic error at line 2, column 6.

## Scope
The project uses the Python standard library. Bonus features implemented: precedence and meaningful error messages. User-defined functions are not implemented. HTML output is static; buttons are visual elements rather than interactive event handlers. The GUI uses an external browser for rendering.
