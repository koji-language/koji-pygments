# pygments-koji

A [Pygments](https://pygments.org) lexer for [Koji](https://koji-lang.dev), installed as a plugin.

```sh
pip install .
pygmentize -l koji file.kj
```

Pygments finds the lexer through the `pygments.lexers` entry point, so `koji` and `*.kj` work in every tool that uses Pygments once the package is installed.

The keywords come from `compiler/lexer.kj` of Koji 0.7.0 and the built-in names from its documentation; the source of each list is named in the code. The tests lex an example program and check that unterminated strings, templates and comments take linear time.

It is a plugin because Pygments asks languages without a community yet to start as one. The lexer follows the rules of Pygments, so it can be proposed there later.
