"""Run GUI by default, or compile a source file from the terminal."""
import argparse
from pathlib import Path
from compiler import compile_source


def main():
    p = argparse.ArgumentParser(description='WebLang HTML Compiler')
    p.add_argument('source', nargs='?', help='WebLang file to compile')
    p.add_argument('-o', '--output', default='output.html')
    args = p.parse_args()
    if not args.source:
        from gui import launch
        launch()
        return 0
    try:
        result = compile_source(Path(args.source).read_text(encoding='utf-8-sig'))
        for stage in result.stages: print(stage)
        if result.error:
            print(result.error)
            return 1
        for line in result.console: print(line)
        Path(args.output).write_text(result.html, encoding='utf-8')
        print(f'Generated {args.output}')
        return 0
    except OSError as exc:
        print(f'File Error: {exc}')
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
