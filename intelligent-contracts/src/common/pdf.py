# ---------------------------------------------------------------------------
# PDF text, in plain Python: a browser shows a PDF as an empty page, so the web kind
# downloads the file and reads the text out of it. Text only: a scanned PDF gives "".
# ---------------------------------------------------------------------------


def _pdf_text(data: bytes) -> str:
    """The text of a PDF, page by page. Text only: a scanned PDF gives an empty string."""
    objs = {}
    for m in re.finditer(rb"(?<!\d)(\d+)\s+\d+\s+obj\b(.*?)(?:\bstream\r?\n|\bendobj\b)", data, re.S):
        head, body = m[2], b""
        if m[0].rstrip().endswith(b"stream"):
            size = re.search(rb"/Length\s+(\d+)(?!\s+\d+\s+R)", head)
            end = m.end() + int(size[1]) if size else data.find(b"endstream", m.end())
            body = data[m.end():end]
            if b"/FlateDecode" in head:
                try:
                    body = zlib.decompressobj().decompress(body, 20_000_000)
                except zlib.error:
                    body = b""
        objs[int(m[1])] = (head, body)
    for head, body in list(objs.values()):
        if b"/ObjStm" in head:
            first = int(re.search(rb"/First\s+(\d+)", head)[1])
            nums = [int(x) for x in body[:first].split()]
            for i in range(0, len(nums), 2):
                stop = first + nums[i + 3] if i + 3 < len(nums) else len(body)
                objs.setdefault(nums[i], (body[first + nums[i + 1]:stop], b""))

    def value(head, key):
        """The raw value of a key; one reference is followed."""
        m = re.search(rb"/" + key + rb"(?![A-Za-z])\s*", head)
        if not m:
            return b""
        rest = head[m.end():]
        ref = re.match(rb"(\d+)\s+\d+\s+R", rest)
        return objs.get(int(ref[1]), (b"", b""))[0] if ref else rest

    def refs(raw):
        return [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", raw)]

    def cmap(num):
        table, src = {}, objs.get(num, (b"", b""))[1]
        uni = lambda h: bytes.fromhex(h.decode()).decode("utf-16-be", "ignore")
        for block in re.findall(rb"beginbfchar(.*?)endbfchar", src, re.S):
            for a, b in re.findall(rb"<(\w+)>\s*<(\w+)>", block):
                table[int(a, 16)] = uni(b)
        for block in re.findall(rb"beginbfrange(.*?)endbfrange", src, re.S):
            for a, b, c, many in re.findall(rb"<(\w+)>\s*<(\w+)>\s*(?:<(\w+)>|\[(.*?)\])", block, re.S):
                lo, hi = int(a, 16), min(int(b, 16), int(a, 16) + 65535)
                if c:
                    for k in range(lo, hi + 1):
                        table[k] = uni(b"%0*x" % (len(c), int(c, 16) + k - lo))
                else:
                    for k, h in enumerate(re.findall(rb"<(\w+)>", many)):
                        table[lo + k] = uni(h)
        return table

    fonts = {}

    def font(num):
        if num not in fonts:
            head = objs.get(num, (b"", b""))[0]
            m = re.search(rb"/ToUnicode\s+(\d+)", head)
            fonts[num] = (2 if b"/Type0" in head else 1, cmap(int(m[1])) if m else {})
        return fonts[num]

    def decode(raw, f):
        width, table = f
        if width == 1 and not table:
            return raw.decode("cp1252", "replace")
        codes = [int.from_bytes(raw[i:i + width], "big") for i in range(0, len(raw), width)]
        return "".join(table.get(c, chr(c) if width == 1 else "") for c in codes)

    esc = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"", b"f": b"", b"\n": b"", b"\r": b""}

    def literal(raw):
        return re.sub(rb"\\([0-7]{1,3}|.)", lambda m: bytes([int(m[1], 8) & 255]) if m[1].isdigit() else esc.get(m[1], m[1]), raw, flags=re.S)

    token = re.compile(rb"/([^\s/<>\[\]()]+)\s+[-\d.]+\s+Tf|\(((?:\\.|[^\\()]|\((?:\\.|[^\\()])*\))*)\)|<([0-9A-Fa-f\s]*)>|(-?\d+(?:\.\d+)?)(?=\s*[\[(<\]])|(?:(-?[\d.]+)\s+)?(-?[\d.]+)\s+T[dD]\b|(T\*|\bTm\b|\bET\b)", re.S)

    def page(head):
        res = value(head, rb"Resources")
        names = {n: int(r) for n, r in re.findall(rb"/([^\s/<>\[\]()]+)\s+(\d+)\s+\d+\s+R", value(res, rb"Font").split(b">>")[0])}
        m = re.search(rb"/Contents\s*(\[.*?\]|\d+\s+\d+\s+R)", head, re.S)
        parts = refs(m[1]) if m else []
        if len(parts) == 1 and not objs.get(parts[0], (b"", b""))[1]:
            parts = refs(objs.get(parts[0], (b"", b""))[0])
        out, f = [], (1, {})
        for t in token.finditer(b"\n".join(objs.get(p, (b"", b""))[1] for p in parts)):
            if t[1]:
                f = font(names.get(t[1], -1))
            elif t[2] is not None:
                out.append(decode(literal(t[2]), f))
            elif t[3] is not None:
                h = re.sub(rb"\s", b"", t[3]).decode()
                out.append(decode(bytes.fromhex(h + "0" * (len(h) % 2)), f))
            elif t[4]:
                out.append(" " if float(t[4]) < -200 else "")
            elif t[6]:
                out.append(" " if float(t[6]) == 0 else "\n")
            else:
                out.append("\n")
        return "".join(out)

    pages = [page(h) for _, (h, _) in sorted(objs.items()) if re.search(rb"/Type\s*/Page(?![A-Za-z])", h)]
    return re.sub(r"[ \t]*\n\s*", "\n", re.sub(r"[ \t]+", " ", "\n".join(pages))).strip()
