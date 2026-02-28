from poker.parser import parse_page_title


def test_parse_title_from_html():
    html = '<html><head><title>Test Title</title></head><body></body></html>'
    assert parse_page_title(html) == 'Test Title'


def test_parse_title_from_h1():
    html = '<html><head></head><body><h1>Heading</h1></body></html>'
    assert parse_page_title(html) == 'Heading'
