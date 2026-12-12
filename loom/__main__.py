"""织样窗口演示：流式读入织带，边织边渲染两个通道。"""

import sys

from .parser import TapeParser
from .render import render_loom_log, render_pattern


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    parser = TapeParser()
    source = open(argv[0], 'rb') if argv else sys.stdin.buffer
    with source:
        while True:
            chunk = source.read(4096)
            if not chunk:
                break
            parser.feed(chunk)
    parser.finish()
    for line in render_pattern(parser):
        print(line)
    for line in render_loom_log(parser):
        print(line)
    if parser.incomplete_tail:
        print(f'[警告] 流末尾 {len(parser.incomplete_tail)} 字节未传完，已攒存待补',
              file=sys.stderr)
    if parser.unterminated_quote:
        print('[警告] 引号未闭合，末尾纬行未落下', file=sys.stderr)


if __name__ == '__main__':
    main()
