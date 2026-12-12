"""渲染语义：诗句与织机确认各走各的通道。"""

import unittest

from loom.render import render_loom_log, render_pattern
from tests.helpers import parse_whole


class RenderChannelsTest(unittest.TestCase):
    def test_pattern_and_loom_use_distinct_channels(self):
        parser = parse_whole(
            "@RED;'床前明月光'\n#1;#5;未知记录;\n".encode('utf-8'))
        self.assertEqual(render_pattern(parser, color=False),
                         ['纬001 │ 床前明月光', '纬002 │ '])
        loom = render_loom_log(parser)
        self.assertIn('[织机] 换色 → RED', loom)
        self.assertIn('[织机] 纬位 1 已确认', loom)
        self.assertIn('[织机] 纬位 5 留空等待', loom)
        self.assertIn('[说明] 未知记录', loom)

    def test_ansi_color_runs(self):
        parser = parse_whole("@RED;'霞'@BLUE;'光'\n".encode('utf-8'))
        line = render_pattern(parser, color=True)[0]
        self.assertIn('\x1b[31m霞', line)
        self.assertIn('\x1b[34m光', line)
        self.assertTrue(line.endswith('\x1b[0m'))

    def test_visible_text_of_command_stays_pattern(self):
        # 一行字花恰好等于操作命令的可见字样：照样当花纹铺
        parser = parse_whole("'@RED;\n'@BLUE;'x'\n".encode('utf-8'))
        self.assertEqual(render_pattern(parser, color=False),
                         ['纬001 │ @RED;', '纬002 │ x'])
        self.assertEqual(render_loom_log(parser), ['[织机] 换色 → BLUE'])


if __name__ == '__main__':
    unittest.main()
