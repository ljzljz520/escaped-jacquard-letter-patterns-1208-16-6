"""流式织样解析器：同一股字节流里分离字花与控制说明。

织带语法
--------
- 引号（' 或 "）之内的一切都是字花，哪怕字符与换色符号长得一样，
  也照样当普通花纹保留；另一种引号在其中只是普通字符（互相嵌套）。
- 引号之外、以 ; 或换行结尾的独立记录才是控制说明：
    @色名   换纱线颜色（如 @RED;）
    #纬号   织机确认该纬位（可先于纬行到达，留空等待）
    其余    说明文字，只进日志，绝不上布
- 引号可以中途出现，越过文字与织样说明的边界：被引号截断的
  控制记录由引号外的片段拼合而成，引号内的部分照常上布。
- 换行（引号内外一样）落下当前纬行；已成布的字与色不再被
  任何后续命令改动。
- 流末尾若拖着半个没传完的字，先攒在 incomplete_tail 里，
  不提前生成残缺的纬行。
"""

import codecs
import re

PALETTE = frozenset({
    'BLACK', 'RED', 'GREEN', 'YELLOW', 'BLUE', 'MAGENTA', 'CYAN', 'WHITE',
})

DEFAULT_COLOR = 'WHITE'

_UNQUOTED_RE = re.compile(r"['\";\n]")
_QUOTE_END_RE = {
    "'": re.compile(r"['\n]"),
    '"': re.compile(r'["\n]'),
}


class TapeParser:
    """把织带字节流解析成纬行网格与织机日志。

    rows: 已成布的纬行，每行是 ((颜色, 文字), ...) 的元组，只增不改。
    log:  织机日志，条目为 ('color', 色名) / ('confirm', 纬号, 状态)
          / ('note', 说明)。
    """

    def __init__(self):
        self._decoder = codecs.getincrementaldecoder('utf-8')()
        self._in_quote = None
        self._record_chunks = []
        self._row_runs = []           # [[颜色, 文字], ...] 当前纬行
        self._color = DEFAULT_COLOR
        self.rows = []
        self.log = []
        self.pending_confirms = set()
        self.incomplete_tail = b''    # 流末尾没传完的半个字
        self.unterminated_quote = False
        self.finished = False

    @property
    def color(self):
        return self._color

    @property
    def row_no(self):
        return len(self.rows)

    def feed(self, data):
        """送入一段字节；末尾不完整的字符由解码器攒着。"""
        if self.finished:
            raise RuntimeError('织带已收尾，不能再送料')
        self._process(self._decoder.decode(bytes(data)))

    def finish(self):
        """收尾：干净的结尾落下最后一纬；半个字或未闭合引号只标记不上布。"""
        if self.finished:
            return
        self.finished = True
        try:
            tail = self._decoder.decode(b'', True)
        except UnicodeDecodeError:
            self.incomplete_tail = bytes(self._decoder.buffer)
            return
        if tail:
            self._process(tail)
        if self._in_quote is not None:
            self.unterminated_quote = True
            return
        self._finalize_record()
        if self._row_runs:
            self._commit_row()

    def _process(self, buf):
        pos, n = 0, len(buf)
        while pos < n:
            if self._in_quote is not None:
                m = _QUOTE_END_RE[self._in_quote].search(buf, pos)
                if m is None:
                    self._append_pattern(buf[pos:])
                    break
                i = m.start()
                if i > pos:
                    self._append_pattern(buf[pos:i])
                if buf[i] == '\n':
                    self._commit_row()
                else:
                    self._in_quote = None
                pos = i + 1
            else:
                m = _UNQUOTED_RE.search(buf, pos)
                if m is None:
                    self._record_chunks.append(buf[pos:])
                    break
                i = m.start()
                if i > pos:
                    self._record_chunks.append(buf[pos:i])
                c = buf[i]
                pos = i + 1
                if c == ';':
                    self._finalize_record()
                elif c == '\n':
                    self._finalize_record()
                    self._commit_row()
                else:
                    self._in_quote = c

    def _append_pattern(self, text):
        if not text:
            return
        if self._row_runs and self._row_runs[-1][0] == self._color:
            self._row_runs[-1][1] += text
        else:
            self._row_runs.append([self._color, text])

    def _commit_row(self):
        self.rows.append(tuple((c, t) for c, t in self._row_runs))
        self._row_runs = []
        no = self.row_no
        if no in self.pending_confirms:
            self.pending_confirms.discard(no)
            self.log.append(('confirm', no, 'confirmed'))

    def _finalize_record(self):
        rec = ''.join(self._record_chunks).strip()
        self._record_chunks = []
        if not rec:
            return
        if rec.startswith('@'):
            name = rec[1:].strip()
            if name in PALETTE:
                self._color = name
                self.log.append(('color', name))
            else:
                self.log.append(('note', rec))
        elif rec.startswith('#'):
            num = rec[1:].strip()
            if num.isdigit() and int(num) >= 1:
                n = int(num)
                if n <= self.row_no:
                    self.log.append(('confirm', n, 'confirmed'))
                else:
                    self.pending_confirms.add(n)
                    self.log.append(('confirm', n, 'pending'))
            else:
                self.log.append(('note', rec))
        else:
            self.log.append(('note', rec))
