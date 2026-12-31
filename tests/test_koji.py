import time
from pathlib import Path

import pytest
from pygments.lexers import get_lexer_by_name, get_lexer_for_filename
from pygments.token import Error, Keyword, Name, Number, Punctuation, String

from pygments_koji import KojiLexer

EXAMPLE = Path(__file__).with_name('example.kj')


def tokens(code):
    return [(t, v) for t, v in KojiLexer().get_tokens(code) if v.strip()]


def test_registered():
    assert isinstance(get_lexer_by_name('koji'), KojiLexer)
    assert isinstance(get_lexer_for_filename('main.kj'), KojiLexer)


def test_example_has_no_errors():
    code = EXAMPLE.read_text()
    assert all(t is not Error for t, _ in KojiLexer().get_tokens(code))
    assert ''.join(v for _, v in KojiLexer().get_tokens(code)) == code


def test_declarations():
    assert tokens('immut name = 1')[:2] == [
        (Keyword.Declaration, 'immut'), (Name, 'name')]
    assert tokens('function Person.greet(self)')[:4] == [
        (Keyword.Declaration, 'function'), (Name.Class, 'Person'),
        (Punctuation, '.'),
        (Name.Function, 'greet')]


def test_interpolation_nests():
    toks = tokens('`a ${f({ x: 1 })} b`')
    assert toks[0] == (String.Backtick, '`')
    assert (String.Interpol, '${') in toks
    assert toks[-1] == (String.Backtick, '`')
    assert (Number.Integer, '1') in toks


def test_numbers_and_slices():
    toks = tokens('xs[1..3] 0x1.8p1 2.5e-3 1e308')
    assert (Number.Integer, '1') in toks and (Number.Integer, '3') in toks
    assert (Number.Hex, '0x1.8p1') in toks
    assert (Number.Float, '2.5e-3') in toks and (Number.Float, '1e308') in toks


def test_test_block():
    assert tokens("test 'add' {")[0] == (Keyword, 'test')
    assert tokens('immut test = 3')[1] == (Name, 'test')


@pytest.mark.parametrize('text', [
    "'" + 'a\\' * 20000,
    '"' + '\\"' * 20000,
    '`' + '${' * 20000,
    '`' + '$' * 20000,
    '#' * 20000,
    'function ' * 20000,
    '0x' * 20000,
    '1.' * 20000,
])
def test_linear_on_unterminated_input(text):
    start = time.perf_counter()
    for _ in KojiLexer().get_tokens(text):
        pass
    assert time.perf_counter() - start < 2
