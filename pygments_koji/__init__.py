"""
    pygments_koji
    ~~~~~~~~~~~~~

    Lexer for the Koji programming language.

    :copyright: Copyright 2026 Felipe Coletti.
    :license: BSD, see LICENSE for details.
"""

import re

from pygments.lexer import RegexLexer, bygroups, include, words
from pygments.token import Comment, Keyword, Name, Number, Operator, \
    Punctuation, String, Text, Whitespace

__all__ = ['KojiLexer']


class KojiLexer(RegexLexer):
    """
    For Koji source code.
    """

    name = 'Koji'
    url = 'https://koji-lang.dev'
    aliases = ['koji']
    filenames = ['*.kj']
    mimetypes = ['text/x-koji']
    version_added = ''

    flags = re.MULTILINE

    # Keywords: the set `keywords` of compiler/lexer.kj in
    # https://github.com/koji-language/koji. tests/test_sync.py checks that
    # they stay the same.
    # 'var', 'const' and 'let' are reserved there to point to 'mut' and 'immut'.
    keywords = (
        'var', 'const', 'let', 'immut', 'mut', 'take', 'type', 'interface',
        'import', 'export', 'from', 'if', 'else', 'for', 'in', 'is', 'while',
        'function', 'return', 'async', 'await', 'match', 'default', 'break',
        'continue', 'fallthrough', 'and', 'or', 'not',
    )

    # Built-in types and variants: doc/primitive-types.md,
    # doc/composite-types.md and doc/sum-types.md.
    builtin_types = (
        'int', 'decimal', 'float', 'string', 'char', 'byte', 'boolean', 'void',
        'Option', 'Result', 'Map', 'Set',
    )

    # Built-in functions: doc/builtin-functions.md.
    builtins = (
        'print', 'input', 'range', 'panic', 'assert', 'int', 'float',
        'decimal', 'string', 'char', 'byte',
    )

    tokens = {
        'root': [
            (r'[^\S\n]+', Whitespace),
            (r'\n', Whitespace),
            (r'#[^\n]*', Comment.Single),
            # `test 'name'`: a test block, at the top level of a file.
            (r'^(test)([^\S\n]+)(?=[\'"])', bygroups(Keyword, Whitespace)),
            (r'(function)([^\S\n]+)', bygroups(Keyword.Declaration, Whitespace),
             'funcname'),
            (r'(type)([^\S\n]+)', bygroups(Keyword.Declaration, Whitespace),
             'typename'),
            (words(('immut', 'mut', 'take'), suffix=r'\b'), Keyword.Declaration),
            (words(('import', 'export', 'from'), suffix=r'\b'),
             Keyword.Namespace),
            (words(('true', 'false'), suffix=r'\b'), Keyword.Constant),
            (words(keywords, suffix=r'\b'), Keyword),
            (words(('Some', 'None', 'Ok', 'Err'), suffix=r'\b'), Name.Builtin),
            (words(builtin_types, suffix=r'\b'), Keyword.Type),
            (r'self\b', Name.Builtin.Pseudo),
            (words(builtins, suffix=r'(?=\()'), Name.Builtin),
            # Numbers, as compiler/lexer.kj reads them.
            (r'0[xX][0-9a-fA-F]*\.?[0-9a-fA-F]*([pP][+-]?[0-9]+)?', Number.Hex),
            (r'[0-9]+(\.[0-9]+)?[eE][+-]?[0-9]+', Number.Float),
            (r'[0-9]+\.[0-9]+', Number.Float),
            (r'[0-9]+', Number.Integer),
            (r"'", String.Single, 'single'),
            (r'"', String.Double, 'double'),
            (r'`', String.Backtick, 'template'),
            (r'=>|->|\.\.|(\*\*|//|<<|>>|[-+*/%&|^=!<>])=?|[~?]', Operator),
            (r'[A-Z][A-Za-z0-9_]*', Name.Class),
            (r'[^\W\d]\w*', Name),
            (r'[(){}\[\],.;:]', Punctuation),
        ],
        'funcname': [
            # `function name` or `function Type.name`.
            (r'([A-Za-z_]\w*)(\.)([A-Za-z_]\w*)',
             bygroups(Name.Class, Punctuation, Name.Function), '#pop'),
            (r'[^\W\d]\w*', Name.Function, '#pop'),
            (r'', Text, '#pop'),
        ],
        'typename': [
            (r'[^\W\d]\w*', Name.Class, '#pop'),
            (r'', Text, '#pop'),
        ],
        'escape': [
            (r'\\[\s\S]', String.Escape),
        ],
        'single': [
            include('escape'),
            (r"'", String.Single, '#pop'),
            (r"[^\\']+", String.Single),
        ],
        'double': [
            include('escape'),
            (r'"', String.Double, '#pop'),
            (r'[^\\"]+', String.Double),
        ],
        'template': [
            include('escape'),
            (r'\$\{', String.Interpol, 'interpolation'),
            (r'`', String.Backtick, '#pop'),
            (r'[^\\`$]+', String.Backtick),
            (r'\$', String.Backtick),
        ],
        'interpolation': [
            (r'\}', String.Interpol, '#pop'),
            (r'\{', Punctuation, 'braces'),
            include('root'),
        ],
        'braces': [
            (r'\}', Punctuation, '#pop'),
            (r'\{', Punctuation, '#push'),
            include('root'),
        ],
    }
