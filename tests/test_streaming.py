"""流式不变量：单字节慢送与整稿载入逐格一致；残字先攒后补。"""

import random
import unittest

from loom.parser import TapeParser
from tests.helpers import grid_of, parse_chunked, parse_whole
from tests.test_tapes import CASES


def assert_same_cloth(testcase, left, right):
    testcase.assertEqual(grid_of(left), grid_of(right), '纬行网格逐格对不上')
    testcase.assertEqual(list(left.log), list(right.log), '织机日志对不上')
    testcase.assertEqual(left.incomplete_tail, right.incomplete_tail)
    testcase.assertEqual(left.unterminated_quote, right.unterminated_quote)


class ByteWiseEquivalenceTest(unittest.TestCase):
    """40 组样带拆成单字节慢送，花纹必须和整稿逐格对上。"""

    def test_tapes_byte_by_byte(self):
        for no, (tape, _rows, _log) in enumerate(CASES, 1):
            data = tape.encode('utf-8')
            whole = parse_whole(data)
            with self.subTest(样带=no):
                for size in (1, 2, 3, 7):
                    assert_same_cloth(self, parse_chunked(data, size), whole)

    def test_random_tapes_byte_by_byte(self):
        rng = random.Random(20261212)
        alphabet = ["'", '"', ';', '\n', '@', '#', 'R', 'E', 'D', '1', ' ',
                    '诗', '句', '，', '。', 'x']
        for trial in range(300):
            tape = ''.join(rng.choice(alphabet)
                           for _ in range(rng.randrange(0, 60)))
            data = tape.encode('utf-8')
            with self.subTest(试次=trial):
                assert_same_cloth(self, parse_chunked(data, 1),
                                  parse_whole(data))


class IncompleteTailTest(unittest.TestCase):
    """流末尾拖着半个没传完的字：先攒着，别提前生成残缺的纬行。"""

    FULL = "'霜\n的'\n".encode('utf-8')
    CUT = FULL[:7]  # 只送到「的」的前两个字节

    def test_half_character_is_buffered(self):
        parser = parse_whole(self.CUT)
        self.assertEqual(parser.incomplete_tail, '的'.encode('utf-8')[:2])
        self.assertEqual(grid_of(parser), [[('霜', 'WHITE')]])
        self.assertEqual(len(parser.rows), 1, '残缺的纬行被提前生成了')

    def test_completion_after_resume(self):
        parser = TapeParser()
        parser.feed(self.CUT)
        self.assertEqual(len(parser.rows), 1, '补全前就落下了残纬')
        parser.feed(self.FULL[7:])
        parser.finish()
        self.assertEqual(parser.incomplete_tail, b'')
        assert_same_cloth(self, parser, parse_whole(self.FULL))

    def test_incomplete_tail_is_deterministic_across_chunking(self):
        for size in (1, 2, 3, 5):
            assert_same_cloth(self, parse_chunked(self.CUT, size),
                              parse_whole(self.CUT))


class WovenRowsAreImmutableTest(unittest.TestCase):
    """不能借解释命令改已成布的字。"""

    def test_commands_cannot_rewrite_woven_rows(self):
        parser = TapeParser()
        parser.feed("@RED;'ab'\n".encode('utf-8'))
        woven = grid_of(parser)[0]
        parser.feed("@BLUE;#1;'cd'\n".encode('utf-8'))
        parser.finish()
        self.assertEqual(grid_of(parser)[0], woven, '第一纬被后续命令改动了')
        self.assertEqual(grid_of(parser)[1],
                         [('c', 'BLUE'), ('d', 'BLUE')])

    def test_confirmations_leave_grid_untouched(self):
        parser = parse_whole("@RED;'静夜思'\n#1;#1;\n".encode('utf-8'))
        self.assertEqual(grid_of(parser)[0],
                         [('静', 'RED'), ('夜', 'RED'), ('思', 'RED')])
        self.assertEqual(list(parser.log), [
            ('color', 'RED'),
            ('confirm', 1, 'confirmed'),
            ('confirm', 1, 'confirmed'),
        ])


class PendingConfirmTest(unittest.TestCase):
    """边织边校时允许留空等待。"""

    def test_pending_confirmation_waits_for_its_row(self):
        parser = TapeParser()
        parser.feed("#3;'甲'\n".encode('utf-8'))
        self.assertEqual(list(parser.log), [('confirm', 3, 'pending')])
        parser.feed("'乙'\n'丙'\n".encode('utf-8'))
        parser.finish()
        self.assertEqual(list(parser.log), [
            ('confirm', 3, 'pending'),
            ('confirm', 3, 'confirmed'),
        ])
        self.assertFalse(parser.pending_confirms)

    def test_unreached_row_stays_pending(self):
        parser = parse_whole("#9;'甲'\n".encode('utf-8'))
        self.assertEqual(list(parser.log), [('confirm', 9, 'pending')])
        self.assertEqual(parser.pending_confirms, {9})


class StreamLifecycleTest(unittest.TestCase):
    def test_feed_after_finish_rejected(self):
        parser = parse_whole(b"'a'\n")
        with self.assertRaises(RuntimeError):
            parser.feed(b"'b'")

    def test_unterminated_quote_flagged_without_row(self):
        parser = parse_whole("'abc".encode('utf-8'))
        self.assertTrue(parser.unterminated_quote)
        self.assertEqual(parser.rows, [])


if __name__ == '__main__':
    unittest.main()
