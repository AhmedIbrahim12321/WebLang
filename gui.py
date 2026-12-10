"""Tkinter desktop interface. The generated page is previewed in a browser."""
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import webbrowser
from compiler import compile_source

ROOT = Path(__file__).resolve().parent

class WebLangApp:
    def __init__(self, root):
        self.root = root
        root.title('WebLang | HTML Compiler')
        root.geometry('1150x740')
        root.minsize(800, 500)
        self.result = None
        style = ttk.Style(root)
        style.theme_use('clam')
        header = tk.Frame(root, bg='#172536', padx=18, pady=13)
        header.pack(fill='x')
        tk.Label(header, text='WebLang  /  HTML Compiler', fg='white', bg='#172536', font=('Arial', 17, 'bold')).pack(side='left')
        for label, action in [('Open', self.open_file), ('Save source', self.save_source), ('Compile', self.compile), ('Preview', self.preview), ('Save HTML', self.save_html)]:
            ttk.Button(header, text=label, command=action).pack(side='left', padx=(10, 0))
        split = ttk.Panedwindow(root, orient='horizontal')
        split.pack(fill='both', expand=True, padx=12, pady=12)
        left = ttk.Frame(split); right = ttk.Frame(split)
        split.add(left, weight=1); split.add(right, weight=1)
        ttk.Label(left, text='SOURCE CODE (.web)', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(0, 6))
        self.source = self.text_box(left, dark=True)
        self.source.insert('1.0', (ROOT / 'examples' / 'demo.web').read_text(encoding='utf-8'))
        ttk.Label(right, text='COMPILER RESULTS', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(0, 6))
        self.tabs = ttk.Notebook(right); self.tabs.pack(fill='both', expand=True)
        self.outputs = {}
        for name in ('Console', 'Tokens', 'AST', 'Symbols', 'HTML'):
            frame = ttk.Frame(self.tabs); self.tabs.add(frame, text=name)
            self.outputs[name] = self.text_box(frame)
            self.outputs[name].configure(state='disabled')
        self.status = tk.StringVar(value='Ready — press Compile')
        ttk.Label(root, textvariable=self.status, padding=(12, 7)).pack(fill='x')
        root.bind('<Control-Return>', lambda e: self.compile())

    def text_box(self, parent, dark=False):
        frame = ttk.Frame(parent); frame.pack(fill='both', expand=True)
        text = tk.Text(frame, font=('Consolas', 12), wrap='none', undo=dark, padx=10, pady=10,
                       bg='#1c2939' if dark else '#f6f8fb', fg='#edf4ff' if dark else '#172536', insertbackground='white' if dark else 'black')
        y = ttk.Scrollbar(frame, orient='vertical', command=text.yview)
        x = ttk.Scrollbar(frame, orient='horizontal', command=text.xview)
        text.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        text.grid(row=0, column=0, sticky='nsew'); y.grid(row=0, column=1, sticky='ns'); x.grid(row=1, column=0, sticky='ew')
        frame.rowconfigure(0, weight=1); frame.columnconfigure(0, weight=1)
        return text

    def show(self, tab, value):
        text = self.outputs[tab]; text.configure(state='normal'); text.delete('1.0', 'end'); text.insert('1.0', value); text.configure(state='disabled')

    def compile(self):
        r = self.result = compile_source(self.source.get('1.0', 'end-1c'))
        self.show('Tokens', '\n'.join(f'{t.line:3}:{t.column:<3} {t.kind:<12} {t.value!r}' for t in r.tokens))
        self.show('AST', json.dumps(r.ast, indent=2, ensure_ascii=False))
        self.show('Symbols', '\n'.join(f'{name}: {kind} = {r.values.get(name, "<not executed>")!r}' for name, kind in r.types.items()))
        self.show('HTML', r.html)
        self.show('Console', '\n'.join(r.stages + [''] + r.console + ([r.error] if r.error else ['Compilation successful.'])))
        self.status.set(r.error or 'Compilation successful — Preview opens your browser')
        self.tabs.select(0)
        return r

    def open_file(self):
        filename = filedialog.askopenfilename(filetypes=[('WebLang', '*.web'), ('All files', '*.*')])
        if filename:
            try:
                content = Path(filename).read_text(encoding='utf-8-sig')
                self.source.delete('1.0', 'end'); self.source.insert('1.0', content)
            except OSError as e: messagebox.showerror('File error', str(e))

    def save_source(self):
        filename = filedialog.asksaveasfilename(defaultextension='.web', filetypes=[('WebLang', '*.web')])
        if filename:
            try: Path(filename).write_text(self.source.get('1.0','end-1c'), encoding='utf-8')
            except OSError as e: messagebox.showerror('File error', str(e))

    def preview(self):
        r = self.compile()
        if not r.error:
            try:
                path = ROOT / 'output.html'; path.write_text(r.html, encoding='utf-8')
                webbrowser.open(path.as_uri())
            except OSError as e: messagebox.showerror('File error', str(e))

    def save_html(self):
        r = self.compile()
        if not r.error:
            filename = filedialog.asksaveasfilename(defaultextension='.html', filetypes=[('HTML', '*.html')])
            if filename:
                try: Path(filename).write_text(r.html, encoding='utf-8')
                except OSError as e: messagebox.showerror('File error', str(e))


def launch():
    root = tk.Tk()
    WebLangApp(root)
    root.mainloop()
