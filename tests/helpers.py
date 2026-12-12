"""测试公用：纸样对读与各种喂料方式。"""

from loom.parser import TapeParser


def grid_of(parser):
    """逐格展开已成布的纬行：每格 (字符, 颜色)。"""
    return [[(ch, color) for color, text in row for ch in text]
            for row in parser.rows]


def cells_of(expected_rows):
    """纸样纬行（(颜色, 文字) 段）展开成逐格。"""
    return [[(ch, color) for color, text in row for ch in text]
            for row in expected_rows]


def parse_whole(data):
    """整稿一次载入。"""
    parser = TapeParser()
    parser.feed(data)
    parser.finish()
    return parser


def parse_chunked(data, size):
    """按 size 字节一段慢慢送料。"""
    parser = TapeParser()
    for i in range(0, len(data), size):
        parser.feed(data[i:i + size])
    parser.finish()
    return parser


def check_against_paper(tape, expected_rows, expected_log):
    """以纸样和整流逐段对读：逐纬、逐格、逐条日志比对。"""
    parser = parse_whole(tape.encode('utf-8'))
    actual = grid_of(parser)
    paper = cells_of(expected_rows)
    assert len(actual) == len(paper), (
        f'纬数对不上：布面 {len(actual)} 纬，纸样 {len(paper)} 纬\n'
        f'布面: {actual}\n纸样: {paper}')
    for i, (got, want) in enumerate(zip(actual, paper), 1):
        assert got == want, f'纬位 {i} 逐格对不上：\n布面: {got}\n纸样: {want}'
    assert list(parser.log) == list(expected_log), (
        f'织机日志对不上：\n布面: {parser.log}\n纸样: {expected_log}')
    return parser
