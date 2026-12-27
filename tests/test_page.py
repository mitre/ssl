import re
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
PAGES = sorted(PLUGIN.glob('gui/**/*.vue'))


def split_page(page):
    """-> The script and the lines of the template"""
    script, template = re.fullmatch(r'(.*)<template lang="pug">\n(.*)</template>\s*', page.read_text(encoding='utf-8'), re.DOTALL).groups()
    return script, template.splitlines()


@pytest.mark.parametrize('page', PAGES, ids=lambda page: page.name)
def test_no_word_of_a_text_is_taken_for_an_element(page):
    """The first word of a line is the name of an element. One with a capital letter is a component, which the script brings in: any other is a text without its element."""
    script, lines = split_page(page)
    names = [name[1] for name in (re.match(r'\s*([A-Za-z][\w-]*)', line) for line in lines) if name]
    assert names
    assert [name for name in names if name[0].isupper() and not re.search(r'\bimport\b[^;]*\b%s\b' % name, script)] == []


def test_pages_are_found():
    assert len(PAGES) >= 1
