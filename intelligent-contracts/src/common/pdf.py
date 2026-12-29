# ---------------------------------------------------------------------------
# PDF text, in plain Python: a browser shows a PDF as an empty page, so the web kind
# downloads the file and reads the text out of it. The reader follows the file's own index
# and page tree, and raises on anything it cannot read in full: a missing line could change
# who wins. Text drawn as an image, or hidden by colour or position, is not detected.
# ---------------------------------------------------------------------------

_PDF_MAX_FILE = 10_000_000
_PDF_MAX_DATA = 40_000_000  # unpacked, all streams together
_PDF_MAX_TOKENS = 3_000_000
_PDF_MAX_CODES = 200_000  # character map entries, all fonts together
_PDF_MAX_TEXT = 400_000
_PDF_MAX_PAGES = 1000

_PDF_TOKEN = re.compile(rb"[\0\t\n\f\r ]+|%[^\r\n]*|(<<|>>|[\[\]{}()]|/[^\0\t\n\f\r ()<>\[\]{}/%]*|<[0-9A-Fa-f\0\t\n\f\r ]*>|[^\0\t\n\f\r ()<>\[\]{}/%]+)")
_PDF_NUMBER = re.compile(rb"[+-]?(?:\d{1,12}(?:\.\d{0,12})?|\.\d{1,12})\Z")
_PDF_ESCAPES = {110: 10, 114: 13, 116: 9, 98: 8, 102: 12}
_PDF_OPERATORS = frozenset(
    b"b B b* B* BDC BI BMC BT BX c cm CS cs d d0 d1 Do DP EMC ET EX f F f* G g gs h i j J K k l m M MP n "
    b"q Q re RG rg ri s S SC sc SCN scn sh T* Tc Td TD Tf Tj TJ TL Tm Tr Ts Tw Tz v w W W* y ' \"".split()
)
_PDF_GLYPHS = {
    "space": " ", "period": ".", "comma": ",", "hyphen": "-", "minus": "-", "colon": ":", "semicolon": ";",
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "percent": "%", "dollar": "$", "parenleft": "(", "parenright": ")", "slash": "/",
    "quotesingle": "'", "quoteright": "\u2019", "quoteleft": "\u2018", "quotedblleft": "\u201c",
    "quotedblright": "\u201d", "endash": "\u2013", "emdash": "\u2014", "bullet": "\u2022", "ampersand": "&",
    "question": "?", "exclam": "!", "plus": "+", "equal": "=", "numbersign": "#", "at": "@", "underscore": "_",
    "fi": "fi", "fl": "fl", "ff": "ff", "ffi": "ffi", "ffl": "ffl", "section": "\u00a7", "asterisk": "*",
    "quotedbl": '"', "bracketleft": "[", "bracketright": "]", "less": "<", "greater": ">", "degree": "\u00b0",
}


# Adobe's standard encoding, where it is not ASCII. Its accents (193 to 207) are left out: they read as U+FFFD.
_PDF_STANDARD = {39: "\u2019", 96: "\u2018", 208: "\u2014"}
for _at, _chars in ((161, "\u00a1\u00a2\u00a3\u2044\u00a5\u0192\u00a7\u00a4'\u201c\u00ab\u2039\u203a\ufb01\ufb02"), (177, "\u2013\u2020\u2021\u00b7"),
                    (182, "\u00b6\u2022\u201a\u201e\u201d\u00bb\u2026\u2030"), (191, "\u00bf"), (225, "\u00c6"), (227, "\u00aa"),
                    (232, "\u0141\u00d8\u0152\u00ba"), (241, "\u00e6"), (245, "\u0131"), (248, "\u0142\u00f8\u0153\u00df")):
    _PDF_STANDARD.update({_at + _i: _c for _i, _c in enumerate(_chars)})
_PDF_STANDARD.update({174: "fi", 175: "fl"})


class _PdfOp(bytes):
    """A bare word: an operator, or a keyword such as ``endobj``."""


class _PdfRef(int):
    """A reference to another object."""


class _Pdf:
    def __init__(self, data: bytes):
        if len(data) > _PDF_MAX_FILE:
            raise ValueError("too large")
        self.data = data
        self.left = {"data": _PDF_MAX_DATA, "tokens": _PDF_MAX_TOKENS, "codes": _PDF_MAX_CODES, "text": _PDF_MAX_TEXT}
        self.where = {}
        self.known = {}
        self.packs = {}
        self.fonts = {}
        self.trailer = self._index()

    def spend(self, what: str, n: int = 1) -> None:
        self.left[what] -= n
        if self.left[what] < 0:
            raise ValueError("over the limit: " + what)

    # -- syntax --

    def token(self, data: bytes, at: int):
        """(token, end); the token is None at the end of the data."""
        while at < len(data):
            self.spend("tokens")
            m = _PDF_TOKEN.match(data, at)
            if not m:
                raise ValueError("bad syntax")
            at = m.end()
            if m[1] is not None:
                return m[1], at
        return None, at

    def string(self, data: bytes, at: int):
        out, depth = bytearray(), 1
        while True:
            m = re.compile(rb"[()\\]").search(data, at)
            if not m:
                raise ValueError("open string")
            self.spend("tokens")
            out += data[at:m.start()]
            at, c = m.end(), m[0]
            if c == b"\\":
                octal = re.compile(rb"[0-7]{1,3}").match(data, at)
                if octal:
                    out.append(int(octal[0], 8) & 255)
                    at = octal.end()
                elif data[at:at + 2] == b"\r\n":
                    at += 2
                else:
                    if data[at:at + 1] not in (b"\r", b"\n"):
                        out.append(_PDF_ESCAPES.get(data[at], data[at]))
                    at += 1
                continue
            depth += 1 if c == b"(" else -1
            if not depth:
                return bytes(out), at
            out += c

    def value(self, data: bytes, at: int, depth: int = 0):
        """(value, end). Names are str, strings are bytes."""
        t, at = self.token(data, at)
        if t is None:
            return None, at
        if depth > 40:
            raise ValueError("nested too deep")
        if t == b"(":
            return self.string(data, at)
        if t in (b"[", b"<<"):
            stop, items = (b"]" if t == b"[" else b">>"), []
            while True:
                v, at = self.value(data, at, depth + 1)
                if v is None:
                    raise ValueError("open list")
                if isinstance(v, _PdfOp):
                    if v == stop:
                        break
                    if v == b"R" and len(items) > 1 and type(items[-1]) is int and type(items[-2]) is int:
                        items[-2:] = [_PdfRef(items[-2])]
                        continue
                    v = {b"true": True, b"false": False}.get(v)
                items.append(v)
            if stop == b"]":
                return items, at
            if len(items) % 2 or not all(isinstance(k, str) for k in items[::2]):
                raise ValueError("bad dictionary")
            return dict(zip(items[::2], items[1::2])), at
        if t[:1] == b"/":
            return re.sub(rb"#([0-9A-Fa-f]{2})", lambda m: bytes([int(m[1], 16)]), t[1:]).decode("latin-1"), at
        if t[:1] == b"<" and t != b"<<":
            h = re.sub(rb"[^0-9A-Fa-f]", b"", t).decode()
            return bytes.fromhex(h + "0" * (len(h) % 2)), at
        if _PDF_NUMBER.match(t):
            return (float(t) if b"." in t else int(t)), at
        return _PdfOp(t), at

    # -- file --

    def obj_at(self, at: int, num=None):
        """The object written at a position: (value, stream bytes or None)."""
        n, at = self.value(self.data, at)
        _, at = self.value(self.data, at)
        word, at = self.value(self.data, at)
        if word != b"obj" or type(n) is not int or num not in (None, n):
            raise ValueError("bad index")
        v, at = self.value(self.data, at)
        word, at = self.value(self.data, at)
        if word == b"R" or type(v) is int and type(word) is int:  # an object that is only a reference
            raise ValueError("unsupported object")
        if word != b"stream":
            if word != b"endobj":
                raise ValueError("bad object")
            return v, None
        at += 2 if self.data[at:at + 2] == b"\r\n" else 1
        size = self.get(v.get("Length"))
        if type(size) is not int or size < 0 or not re.compile(rb"\s{0,2}endstream").match(self.data, at + size):
            raise ValueError("bad stream length")
        return v, self.data[at:at + size]

    def unpack(self, head: dict, raw: bytes) -> bytes:
        names, parms = self.get(head.get("Filter")), self.get(head.get("DecodeParms"))
        names = names if isinstance(names, list) else [names] if names else []
        parms = self.get(parms[0]) if isinstance(parms, list) and parms else parms
        if names not in ([], ["FlateDecode"]) or "F" in head:
            raise ValueError("unsupported filter")
        if names:
            z = zlib.decompressobj()
            raw = z.decompress(raw, self.left["data"] + 1)
            if len(raw) <= self.left["data"] and not z.eof:
                raise ValueError("cut stream")
        self.spend("data", len(raw))
        kind = (parms or {}).get("Predictor", 1)
        if kind == 1:
            return raw
        if kind < 10 or parms.get("Colors", 1) != 1 or parms.get("BitsPerComponent", 8) != 8:
            raise ValueError("unsupported predictor")
        width = parms.get("Columns", 1)
        if type(width) is not int or not 0 < width < 100 or len(raw) % (width + 1):
            raise ValueError("bad predictor")
        out, up = bytearray(), bytes(width)
        self.spend("tokens", len(raw) // 8)
        for i in range(0, len(raw), width + 1):
            row = raw[i + 1:i + 1 + width]
            if raw[i] == 2:
                row = bytes((a + b) & 255 for a, b in zip(row, up))
            elif raw[i]:
                raise ValueError("unsupported predictor")
            out += row
            up = row
        return bytes(out)

    def _index(self) -> dict:
        """Where every object is, newest version first, as the file's own index says."""
        tail = self.data.rfind(b"startxref")
        at, _ = self.value(self.data, tail + 9) if tail >= 0 else (None, 0)
        first, seen, todo = None, set(), [at]
        while todo:
            at = todo.pop(0)
            if type(at) is not int or not 0 <= at < len(self.data) or at in seen or len(seen) > 200:
                raise ValueError("bad index")
            seen.add(at)
            word, pos = self.value(self.data, at)
            if word == b"xref":
                while True:
                    start, pos = self.value(self.data, pos)
                    if start == b"trailer":
                        break
                    count, pos = self.value(self.data, pos)
                    if type(start) is not int or type(count) is not int:
                        raise ValueError("bad index")
                    for n in range(start, start + count):
                        offset, pos = self.value(self.data, pos)
                        _, pos = self.value(self.data, pos)
                        used, pos = self.value(self.data, pos)
                        if used not in (b"n", b"f"):
                            raise ValueError("bad index")
                        self.where.setdefault(n, (1, offset) if used == b"n" else (0, 0))
                head, _ = self.value(self.data, pos)
            else:
                head, raw = self.obj_at(at)
                if head.get("Type") != "XRef":
                    raise ValueError("bad index")
                rows, w = self.unpack(head, raw), head["W"]
                size = sum(w)
                spans = head.get("Index") or [0, head["Size"]]
                if len(w) != 3 or not 0 < size < 30 or min(w) < 0:
                    raise ValueError("bad index")
                nums = (n for a, c in zip(spans[::2], spans[1::2]) for n in range(a, a + c))
                self.spend("tokens", len(rows) // size)
                for i in range(0, len(rows) - size + 1, size):
                    a, b = i + w[0], i + w[0] + w[1]
                    kind = int.from_bytes(rows[i:a], "big") if w[0] else 1
                    n = next(nums, None)
                    if n is None:
                        break
                    self.where.setdefault(n, (kind, int.from_bytes(rows[a:b], "big")))
            if "Encrypt" in head:
                raise ValueError("encrypted")
            first = first or head
            todo += [head[k] for k in ("XRefStm", "Prev") if k in head]
        return first

    def obj(self, num: int):
        """(value, stream bytes or None) of an object. One the index does not list is null."""
        if num not in self.known:
            self.known[num] = (None, None)  # also stops an object that needs itself
            kind, at = self.where.get(num, (0, 0))
            if kind == 1:
                self.known[num] = self.obj_at(at, num)
            elif kind == 2:
                if at not in self.packs:
                    self.packs[at] = {}
                    head, raw = self.obj(at)
                    body, pos, nums = self.unpack(head, raw), 0, []
                    for _ in range(2 * head["N"]):
                        n, pos = self.value(body, pos)
                        if type(n) is not int:
                            raise ValueError("bad object stream")
                        nums.append(n)
                    self.packs[at] = {n: (body, head["First"] + o) for n, o in zip(nums[::2], nums[1::2])}
                body, pos = self.packs[at][num]
                self.known[num] = (self.value(body, pos)[0], None)
            elif kind:
                raise ValueError("bad index")
        return self.known[num]

    def get(self, v):
        return self.obj(int(v))[0] if isinstance(v, _PdfRef) else v

    def stream(self, ref) -> bytes:
        head, raw = self.obj(int(ref)) if isinstance(ref, _PdfRef) else (None, None)
        if raw is None:
            raise ValueError("missing stream")
        return self.unpack(head, raw)

    # -- fonts --

    def codes(self, ref) -> dict:
        """A font's own map from character codes to text."""
        src, at, table, items = self.stream(ref), 0, {}, []

        def text(b):
            if len(b) > 64:
                raise ValueError("bad character map")
            self.spend("codes", len(b) // 2)
            return b.decode("utf-16-be", "replace")

        while True:
            v, at = self.value(src, at)
            if v is None:
                return table
            if not isinstance(v, _PdfOp):
                items.append(v)
                continue
            if v == b"endbfchar":
                for a, b in zip(items[::2], items[1::2]):
                    table[int.from_bytes(a, "big")] = text(b)
            elif v == b"endbfrange":
                for a, b, c in zip(items[::3], items[1::3], items[2::3]):
                    lo, hi = int.from_bytes(a, "big"), int.from_bytes(b, "big")
                    if hi - lo > 65535:
                        raise ValueError("bad character map")
                    for k in range(hi - lo + 1):
                        if isinstance(c, list):
                            table[lo + k] = text(c[k]) if k < len(c) else "\ufffd"
                        else:
                            table[lo + k] = text((int.from_bytes(c, "big") + k).to_bytes(len(c) + 1, "big")[1:])
            items = []

    def font(self, ref):
        """(bytes per character, code -> text). An unknown character reads as U+FFFD, never as nothing."""
        key = int(ref) if isinstance(ref, _PdfRef) else id(ref)
        if key not in self.fonts:
            f = self.get(ref)
            table = self.codes(f["ToUnicode"]) if isinstance(f.get("ToUnicode"), _PdfRef) else {}
            if f.get("Subtype") == "Type0":
                if self.get(f.get("Encoding")) not in ("Identity-H", "Identity-V"):
                    raise ValueError("unsupported font")
                self.fonts[key] = (2, table)
            else:
                enc = self.get(f.get("Encoding"))
                base = enc.get("BaseEncoding") if isinstance(enc, dict) else enc
                flags = (self.get(f.get("FontDescriptor")) or {}).get("Flags", 0)
                own = f.get("Subtype") == "Type3" or not base and flags & 4 or f.get("BaseFont") in ("Symbol", "ZapfDingbats")
                codec = {"MacRomanEncoding": "mac_roman", "WinAnsiEncoding": "cp1252"}.get(base)
                if own or codec is None and base not in (None, "StandardEncoding"):
                    full = {}
                elif codec:
                    full = {c: bytes([c]).decode(codec, "replace") for c in range(32, 256)}
                else:
                    full = {**{c: chr(c) for c in range(32, 127)}, **_PDF_STANDARD}
                code = 0
                for x in self.get(enc.get("Differences")) or [] if isinstance(enc, dict) else []:
                    if isinstance(x, str):
                        uni = re.match(r"uni([0-9A-F]{4})\Z", x)
                        full[code] = chr(int(uni[1], 16)) if uni else _PDF_GLYPHS.get(x, x if len(x) == 1 else "\ufffd")
                        code += 1
                    else:
                        code = x
                self.fonts[key] = (1, {**full, **table})
        return self.fonts[key]

    # -- pages --

    def draw(self, src: bytes, res, out: list, depth: int = 0, font=None, mode=0) -> bool:
        """Adds the text that a page or a form draws; True when it also draws an image."""
        if depth > 8:
            raise ValueError("nested too deep")
        res, at, args = self.get(res) or {}, 0, []
        saved, line, y, image = [], 0.0, None, False

        def show(raw):
            if font is None or not isinstance(raw, bytes):
                raise ValueError("text without a font")
            width, table = font
            self.spend("tokens", len(raw) // 4)
            if len(raw) // width > self.left["text"]:
                raise ValueError("over the limit: text")
            s = "".join(table.get(int.from_bytes(raw[i:i + width], "big"), "\ufffd") for i in range(0, len(raw), width))
            if mode in (3, 7) and s.strip():
                raise ValueError("invisible text")
            self.spend("text", len(s))
            out.append(s)

        def move(new):
            nonlocal y
            out.append(" " if new == y else "\n")
            y = new

        while True:
            v, at = self.value(src, at)
            if v is None:
                return image
            if not isinstance(v, _PdfOp) or v in (b"true", b"false", b"null"):
                args.append(v)
                if len(args) > 100:
                    raise ValueError("bad content")
                continue
            if v not in _PDF_OPERATORS:
                raise ValueError("unknown operator")
            if v == b"q":
                saved.append((font, mode))
                if len(saved) > 1000:
                    raise ValueError("bad content")
            elif v == b"Q":
                font, mode = saved.pop() if saved else (font, mode)
            elif v == b"cm":
                y = None
            elif v == b"BT":
                line = 0.0
            elif v == b"Tf":
                font = self.font((self.get(res.get("Font")) or {})[args[-2]])
            elif v == b"gs":
                state = self.get((self.get(res.get("ExtGState")) or {}).get(args[-1])) or {}
                if "Font" in state:
                    font = self.font(self.get(state["Font"])[0])
            elif v == b"Tr":
                mode = args[-1]
            elif v in (b"Td", b"TD"):
                line += args[-1]
                move(line)
            elif v == b"Tm":
                line = args[-1]
                move(line)
            elif v == b"T*":
                line, y = 0.0, None
                out.append("\n")
            elif v == b"Tj":
                show(args[-1])
            elif v in (b"'", b'"'):
                y = None
                out.append("\n")
                show(args[-1])
            elif v == b"TJ":
                for x in args[-1]:
                    if isinstance(x, bytes):
                        show(x)
                    elif x < -200:
                        out.append(" ")
            elif v == b"BI":
                at, image = self.skip_image(src, at), True
            elif v == b"BDC" and args[0] == "OC":
                self.layer((self.get(res.get("Properties")) or {})[args[1]])
            elif v == b"Do":
                ref = (self.get(res.get("XObject")) or {})[args[-1]]
                head = self.get(ref)
                if "OC" in head:
                    self.layer(head["OC"])
                if head.get("Subtype") == "Form":
                    out.append("\n")
                    image = self.draw(self.stream(ref), head.get("Resources", res), out, depth + 1, font, mode) or image
                    out.append("\n")
                    y = None
                else:
                    image = True
            args = []

    def skip_image(self, src: bytes, at: int) -> int:
        """The end of an image written inside a page. Its size must be certain: page text could follow it."""
        items = []
        while True:
            v, at = self.value(src, at)
            if v is None or len(items) > 40:
                raise ValueError("bad image")
            if v == b"ID" and isinstance(v, _PdfOp):
                break
            items.append(v)
        head, at = dict(zip(items[::2], items[1::2])), at + 1
        get = lambda short, name, other=None: head.get(short, head.get(name, other))
        filters = get("F", "Filter")
        filters = filters if isinstance(filters, list) else [filters] if filters else []
        if filters in (["Fl"], ["FlateDecode"]):
            z = zlib.decompressobj()
            self.spend("data", len(z.decompress(src[at:], self.left["data"] + 1)) + (len(src) - at) // 8)
            if not z.eof:
                raise ValueError("bad image")
            at = len(src) - len(z.unused_data)
        elif filters:
            raise ValueError("unsupported image")
        else:
            space = get("CS", "ColorSpace")
            space = space[0] if isinstance(space, list) and space else space
            mask = get("IM", "ImageMask") == b"true"
            parts = 1 if mask else {"G": 1, "DeviceGray": 1, "I": 1, "Indexed": 1, "RGB": 3, "DeviceRGB": 3, "CMYK": 4, "DeviceCMYK": 4}[space]
            wide, high, bits = get("W", "Width"), get("H", "Height"), 1 if mask else get("BPC", "BitsPerComponent")
            if not all(type(x) is int and x > 0 for x in (wide, high, bits)):
                raise ValueError("bad image")
            at += (wide * bits * parts + 7) // 8 * high
        end = re.compile(rb"\s{0,2}EI(?=\s|\Z)").match(src, at)
        if not end:
            raise ValueError("bad image")
        return end.end()

    def layer(self, ref) -> None:
        """Content in a layer is read only when the layer is one the file shows."""
        setup = self.get(self.get(self.trailer["Root"]).get("OCProperties"))
        if not setup:
            return
        setup, layer = self.get(setup["D"]), self.get(ref)
        hidden = [int(x) for x in self.get(setup.get("OFF")) or []]
        if layer.get("Type") == "OCMD" and not {"VE", "P"} & set(layer):
            layers = self.get(layer.get("OCGs")) if isinstance(self.get(layer.get("OCGs")), list) else [layer["OCGs"]]
        else:
            layers = [ref] if layer.get("Type") == "OCG" else [None]
        if setup.get("BaseState", "ON") != "ON" or any(x is None or int(x) in hidden for x in layers):
            raise ValueError("hidden layer")

    def page(self, head: dict, res) -> str:
        for a in self.get(head.get("Annots")) or []:
            note = self.get(a) or {}
            if note.get("Subtype") not in ("Link", "Popup") and note.get("FT") != "Sig" and "AP" in note:
                raise ValueError("text in a form or a note")
        parts = head.get("Contents")
        parts = self.get(parts) if isinstance(self.get(parts), list) else [parts] if parts else []
        out = []
        image = self.draw(b"\n".join(self.stream(p) for p in parts), res, out)
        text = "".join(out)
        if image and not text.strip():
            raise ValueError("a page is only an image")
        return text

    def pages(self) -> list:
        root = self.get(self.trailer["Root"])
        out, seen, todo = [], set(), [(root["Pages"], None)]
        while todo:
            ref, res = todo.pop()
            if int(ref) in seen:
                raise ValueError("bad page tree")
            seen.add(int(ref))
            node = self.get(ref)
            res = node.get("Resources", res)
            if "Kids" in node:
                todo += [(k, res) for k in reversed(self.get(node["Kids"]))]
            elif node.get("Type") == "Page":
                if len(out) == _PDF_MAX_PAGES:
                    raise ValueError("over the limit: pages")
                out.append(self.page(node, res))
            else:
                raise ValueError("bad page tree")
        if len(out) != self.get(self.get(root["Pages"]).get("Count")):
            raise ValueError("bad page tree")
        return out


def _pdf_text(data: bytes) -> str:
    """The text of a PDF, page by page. Raises when any of it cannot be read."""
    text = "\n".join(_Pdf(data).pages())
    text = "\n".join(line for line in (" ".join(x.split()) for x in text.split("\n")) if line)
    if len(text) > _PDF_MAX_TEXT:
        raise ValueError("over the limit: text")
    if text.count("\ufffd") * 50 > len(text):
        raise ValueError("unreadable characters")
    return text
