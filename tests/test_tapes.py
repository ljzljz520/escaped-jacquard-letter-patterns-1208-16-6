"""40 组引号与分隔符互相嵌套的边界样带：逐格比对纸样与整流。"""

import unittest

from tests.helpers import check_against_paper

W = 'WHITE'

# (样带, 纸样纬行, 纸样日志)
CASES = [
    # 1-5：分隔符与引号互相嵌套
    ("'a;b'", [[(W, 'a;b')]], []),
    ('"a;b"', [[(W, 'a;b')]], []),
    ('\'a"b\'', [[(W, 'a"b')]], []),
    ('"a\'b"', [[(W, "a'b")]], []),
    ('\'a\'b"c"d', [[(W, 'ac')]], [('note', 'bd')]),
    # 6-10：空引号、相邻引号，以及引号越过记录边界后碎块仍拼成命令
    ("''", [], []),
    ('""\'\'', [], []),
    ("@R'x'ED;", [[(W, 'x')]], [('color', 'RED')]),
    ("'a''b'", [[(W, 'ab')]], []),
    ('"a"\'b\'"c"', [[(W, 'abc')]], []),
    # 11-16：换色符号印在字样里，只当花纹
    ("';'", [[(W, ';')]], []),
    ("'@RED;'", [[(W, '@RED;')]], []),
    ("@RED;'ab'", [[('RED', 'ab')]], [('color', 'RED')]),
    ("'a'@BLUE;'b'", [[(W, 'a'), ('BLUE', 'b')]], [('color', 'BLUE')]),
    ('@RED', [], [('color', 'RED')]),
    ("@RED\n'a'", [[], [('RED', 'a')]], [('color', 'RED')]),
    # 17-20：独立记录才准换色，长得像的一律记下不动纱
    ("@REDX;'a'", [[(W, 'a')]], [('note', '@REDX')]),
    ("@ RED ;'a'", [[('RED', 'a')]], [('color', 'RED')]),
    ("@@;'a'", [[(W, 'a')]], [('note', '@@')]),
    ("'@'RED;", [[(W, '@')]], [('note', 'RED')]),
    # 21-24：中途补来的引号越过文字与织样说明的边界
    ("@'RE'D;", [[(W, 'RE')]], [('note', '@D')]),
    ("@R'ED';'x'", [[(W, 'EDx')]], [('note', '@R')]),
    ("@';'RE'D'x';'", [[(W, ';D;')]], [('note', '@REx')]),
    ("'a'@BLUE'b';", [[(W, 'ab')]], [('color', 'BLUE')]),
    # 25-26：换色只管后来的字，已成布的不回头
    ("@RED;'a'@BLUE;'b'@GREEN;'c'",
     [[('RED', 'a'), ('BLUE', 'b'), ('GREEN', 'c')]],
     [('color', 'RED'), ('color', 'BLUE'), ('color', 'GREEN')]),
    ("@RED;'a'@BLUE;'a'",
     [[('RED', 'a'), ('BLUE', 'a')]],
     [('color', 'RED'), ('color', 'BLUE')]),
    # 27-31：织机确认纬位
    ("'a'\n#1;", [[(W, 'a')]], [('confirm', 1, 'confirmed')]),
    ("#2;'a'\n'b'\n",
     [[(W, 'a')], [(W, 'b')]],
     [('confirm', 2, 'pending'), ('confirm', 2, 'confirmed')]),
    ('#0;', [], [('note', '#0')]),
    ('#x;', [], [('note', '#x')]),
    ("'a'\n#1;#1;",
     [[(W, 'a')]],
     [('confirm', 1, 'confirmed'), ('confirm', 1, 'confirmed')]),
    # 32-35：换行落纬，引号内外一样
    ("'a\nb'", [[(W, 'a')], [(W, 'b')]], []),
    ("'ab'\n'cd'\n", [[(W, 'ab')], [(W, 'cd')]], []),
    ('\n\n\n', [[], [], []], []),
    ("'a';\n;'b'", [[(W, 'a')], [(W, 'b')]], []),
    # 36-39：诗句上布，多字节字符与引号花样
    ("'床前明月光，\n疑是地上霜。'\n",
     [[(W, '床前明月光，')], [(W, '疑是地上霜。')]], []),
    ("@RED;'春眠'@WHITE;'不觉晓'\n",
     [[('RED', '春眠'), (W, '不觉晓')]],
     [('color', 'RED'), ('color', 'WHITE')]),
    ('"他说：\'织！\'"\n', [[(W, "他说：'织！'")]], []),
    ("'“引号”'", [[(W, '“引号”')]], []),
    # 40：一行字花恰好等于操作命令的可见字样
    ("'@RED;\n'@BLUE;'x'\n",
     [[(W, '@RED;')], [('BLUE', 'x')]],
     [('color', 'BLUE')]),
]


class BoundaryTapeTest(unittest.TestCase):
    pass


def _make_tape_test(tape, rows, log):
    def test(self):
        check_against_paper(tape, rows, log)
    return test


for _no, (_tape, _rows, _log) in enumerate(CASES, 1):
    _test = _make_tape_test(_tape, _rows, _log)
    _test.__doc__ = f'样带 {_no}: {_tape!r}'
    setattr(BoundaryTapeTest, f'test_tape_{_no:02d}', _test)


if __name__ == '__main__':
    unittest.main()
