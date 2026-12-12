"""单核读带限时：8 MiB 样带须在 3 秒内织完。"""

import time
import unittest

from loom.parser import TapeParser

BLOCK = ("@RED;'床前明月光，疑是地上霜。'\n"
         "@BLUE;'举头望明月，低头思故乡。'\n"
         "#1;#2;\n")

LIMIT_BYTES = 8 * 1024 * 1024
TIME_LIMIT_S = 3.0


class EightMiBTapeTest(unittest.TestCase):
    def test_read_8mib_within_3_seconds(self):
        block = BLOCK.encode('utf-8')
        tape = block * (LIMIT_BYTES // len(block) + 1)
        self.assertGreaterEqual(len(tape), LIMIT_BYTES)

        parser = TapeParser()
        start = time.perf_counter()
        parser.feed(tape)
        parser.finish()
        elapsed = time.perf_counter() - start

        self.assertFalse(parser.incomplete_tail)
        self.assertFalse(parser.unterminated_quote)
        self.assertGreater(len(parser.rows), 100000)
        self.assertLess(elapsed, TIME_LIMIT_S,
                        f'单核读 {len(tape)} 字节用了 {elapsed:.2f}s，超过 3s 红线')
        print(f'\n[织速] {len(tape)} 字节 / {elapsed:.3f}s '
              f'({len(tape) / elapsed / 1024 / 1024:.1f} MiB/s)')


if __name__ == '__main__':
    unittest.main()
