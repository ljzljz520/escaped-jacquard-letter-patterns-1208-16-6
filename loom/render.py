"""渲染：诗句（字花）与织机确认各走各的语义通道，互不串味。"""

from .parser import TapeParser

ANSI_COLOR = {
    'BLACK': 30, 'RED': 31, 'GREEN': 32, 'YELLOW': 33,
    'BLUE': 34, 'MAGENTA': 35, 'CYAN': 36, 'WHITE': 37,
}


def render_pattern(parser, color=True):
    """织样通道：逐纬铺出字花，纬号与布面分列。"""
    lines = []
    for i, row in enumerate(parser.rows, 1):
        if color:
            text = ''.join(f'\x1b[{ANSI_COLOR[c]}m{t}' for c, t in row)
            if text:
                text += '\x1b[0m'
        else:
            text = ''.join(t for _, t in row)
        lines.append(f'纬{i:03d} │ {text}')
    return lines


def render_loom_log(parser):
    """织机通道：换色与纬位确认，留空等待的单独标出。"""
    lines = []
    for entry in parser.log:
        kind = entry[0]
        if kind == 'color':
            lines.append(f'[织机] 换色 → {entry[1]}')
        elif kind == 'confirm':
            status = '已确认' if entry[2] == 'confirmed' else '留空等待'
            lines.append(f'[织机] 纬位 {entry[1]} {status}')
        else:
            lines.append(f'[说明] {entry[1]}')
    return lines
