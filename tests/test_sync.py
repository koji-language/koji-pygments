import os
import re
from pathlib import Path

import pytest

from pygments_koji import KojiLexer

# The path of a checkout of https://github.com/koji-language/koji.
KOJI = os.environ.get('KOJI_SOURCE')


@pytest.mark.skipif(not KOJI, reason='KOJI_SOURCE names no checkout of Koji')
def test_keywords_match_koji():
    lexer = (Path(KOJI) / 'compiler' / 'lexer.kj').read_text()
    found = re.search(r'immut keywords = Set\.from\(\[(.*?)\]\)', lexer, re.S)
    assert found, 'compiler/lexer.kj no longer has the set `keywords`'
    koji = set(re.findall(r"'([^']*)'", found.group(1)))
    assert set(KojiLexer.keywords) == koji
