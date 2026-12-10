"""Phase 4B: Translate evaluated page actions into safe HTML and CSS."""
from html import escape
from urllib.parse import urlsplit
from lexer import LanguageError


def safe_url(value, node):
    value = value.strip()
    try:
        scheme = urlsplit(value).scheme.lower()
    except ValueError:
        scheme = 'invalid'
    if not value or any(ord(c) < 32 for c in value) or scheme not in ('', 'http', 'https') or value.startswith(('//', '\\')) or '\\' in value:
        raise LanguageError('Generation', node['line'], node['column'], 'Use an http(s) URL or relative path')
    return escape(value, quote=True)


def generate_html(title, actions):
    color, background = 'black', 'white'
    elements = []
    for node, value in actions:
        k = node['kind']
        if k == 'COLOR': color = value
        elif k == 'BACKGROUND': background = value
        elif k == 'IMAGE':
            elements.append(f'    <img src="{safe_url(value, node)}" alt="WebLang image">')
        elif k == 'LINK':
            label, url = value
            elements.append(f'    <a href="{safe_url(url, node)}" style="color: {color}">{escape(label)}</a>')
        else:
            tag = {'TITLE': 'h1', 'TEXT': 'p', 'BUTTON': 'button'}[k]
            elements.append(f'    <{tag} style="color: {color}">{escape(str(value))}</{tag}>')
    return '\n'.join(['<!DOCTYPE html>', '<html lang="en">', '<head>',
        '  <meta charset="utf-8">', '  <meta name="viewport" content="width=device-width, initial-scale=1">',
        f'  <title>{escape(title)}</title>',
        '  <style>body{font-family:Arial,sans-serif;max-width:800px;margin:40px auto;padding:20px} button{padding:10px 18px;border:1px solid #aaa;border-radius:6px} img{max-width:100%} a{display:block;margin:12px 0}</style>',
        '</head>', f'<body style="background: {background}">', *elements, '</body>', '</html>', ''])
