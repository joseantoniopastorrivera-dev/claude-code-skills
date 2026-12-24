"""Check that every internal link of a PDF (table of contents, notes, cross references) has a
destination. Standard library only.

    python check_pdf.py file.pdf [--min-internal N] [--json]

Exit 0: all internal links land on a page and there are at least N of them.
Exit 1: a link is broken (missing named destination, target that is not a page, a link that
points at itself, or a link OpenOffice turned into a file link), or there are fewer internal
links than expected.
Exit 2: the file cannot be read as a PDF.
"""

import argparse
import json
import re
import sys
import zlib

OBJ = re.compile(rb"(\d+)\s+(\d+)\s+obj\b(.*?)\bendobj", re.S)
STREAM = re.compile(rb"stream\r?\n(.*?)\r?\n?endstream", re.S)
DELIMS = b"()<>[]{}/%"
WHITESPACE = b" \t\r\n\f\x00"


class Ref:
    def __init__(self, num):
        self.num = num

    def __repr__(self):
        return f"Ref({self.num})"


class Name(str):
    pass


def tokenize(data: bytes):
    i, n = 0, len(data)
    while i < n:
        c = data[i:i + 1]
        if c in (b" ", b"\t", b"\r", b"\n", b"\f", b"\x00"):
            i += 1
        elif c == b"%":
            while i < n and data[i:i + 1] not in (b"\r", b"\n"):
                i += 1
        elif data[i:i + 2] in (b"<<", b">>"):
            yield data[i:i + 2]
            i += 2
        elif c in (b"[", b"]"):
            yield c
            i += 1
        elif c == b"/":
            j = i + 1
            while j < n and data[j:j + 1] not in WHITESPACE and data[j] not in DELIMS:
                j += 1
            yield Name(decode_name(data[i + 1:j]))
            i = j
        elif c == b"(":
            depth, j, out = 1, i + 1, bytearray()
            while j < n and depth:
                ch = data[j:j + 1]
                if ch == b"\\":
                    out += data[j:j + 2]
                    j += 2
                    continue
                if ch == b"(":
                    depth += 1
                elif ch == b")":
                    depth -= 1
                    if depth == 0:
                        break
                out += ch
                j += 1
            yield ("str", decode_string(bytes(out)))
            i = j + 1
        elif c == b"<":
            j = data.index(b">", i)
            raw = re.sub(rb"\s", b"", data[i + 1:j])
            try:
                yield ("str", decode_text(bytes.fromhex(raw.decode("ascii") + ("0" if len(raw) % 2 else ""))))
            except ValueError:
                yield ("str", "")
            i = j + 1
        else:
            j = i
            while j < n and data[j:j + 1] not in WHITESPACE and data[j] not in DELIMS:
                j += 1
            if j == i:
                i += 1
                continue
            yield data[i:j].decode("latin-1")
            i = j


def decode_name(raw: bytes) -> str:
    return re.sub(rb"#([0-9A-Fa-f]{2})", lambda m: bytes([int(m.group(1), 16)]), raw).decode("utf-8", "replace")


def decode_string(raw: bytes) -> str:
    escapes = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}
    out, i = bytearray(), 0
    while i < len(raw):
        if raw[i:i + 1] == b"\\" and i + 1 < len(raw):
            nxt = raw[i + 1:i + 2]
            if nxt in escapes:
                out += escapes[nxt]
                i += 2
                continue
            m = re.match(rb"[0-7]{1,3}", raw[i + 1:i + 4])
            if m:
                out.append(int(m.group(0), 8) & 0xFF)
                i += 1 + len(m.group(0))
                continue
            i += 1
            continue
        out += raw[i:i + 1]
        i += 1
    return decode_text(bytes(out))


def decode_text(raw: bytes) -> str:
    if raw.startswith(b"\xfe\xff"):
        return raw[2:].decode("utf-16-be", "replace")
    return raw.decode("latin-1")


def parse_value(tokens, i):
    """Parse one PDF value starting at tokens[i]; return (value, next index)."""
    tok = tokens[i]
    if tok == b"<<":
        d, i = {}, i + 1
        while i < len(tokens) and tokens[i] != b">>":
            key = tokens[i]
            value, i = parse_value(tokens, i + 1)
            if isinstance(key, Name):
                d[str(key)] = value
        return d, i + 1
    if tok == b"[":
        arr, i = [], i + 1
        while i < len(tokens) and tokens[i] != b"]":
            value, i = parse_value(tokens, i)
            arr.append(value)
        return arr, i + 1
    if isinstance(tok, str) and not isinstance(tok, Name) and tok.isdigit() and i + 2 < len(tokens) \
            and isinstance(tokens[i + 1], str) and tokens[i + 1].isdigit() and tokens[i + 2] == "R":
        return Ref(int(tok)), i + 3
    if isinstance(tok, tuple):
        return tok[1], i + 1
    return tok, i + 1


def parse_object(body: bytes):
    body = STREAM.split(body)[0] if b"stream" in body else body
    tokens = list(tokenize(body))
    if not tokens:
        return None
    try:
        return parse_value(tokens, 0)[0]
    except (IndexError, ValueError):
        return None


def load_objects(data: bytes) -> dict:
    """All 'N G obj' objects, including the ones packed in compressed object streams."""
    objects = {}
    for m in OBJ.finditer(data):
        num, body = int(m.group(1)), m.group(3)
        objects[num] = parse_object(body)
        if b"/ObjStm" in body:
            objects.update(unpack_object_stream(body))
    return objects


def unpack_object_stream(body: bytes) -> dict:
    head = parse_object(body)
    sm = STREAM.search(body)
    if not isinstance(head, dict) or not sm:
        return {}
    try:
        raw = zlib.decompress(sm.group(1))
    except zlib.error:
        return {}
    n, first = int(head.get("N", 0)), int(head.get("First", 0))
    header = raw[:first].split()
    out = {}
    pairs = [(int(header[k]), int(header[k + 1])) for k in range(0, min(len(header), 2 * n), 2)]
    for idx, (num, off) in enumerate(pairs):
        end = first + pairs[idx + 1][1] if idx + 1 < len(pairs) else len(raw)
        out[num] = parse_object(raw[first + off:end])
    return out


def resolve(objects, value):
    seen = 0
    while isinstance(value, Ref) and seen < 20:
        value = objects.get(value.num)
        seen += 1
    return value


def named_destinations(objects) -> dict:
    """Name -> destination, from the catalog's /Dests dictionary and its /Names tree."""
    dests = {}
    catalog = next((o for o in objects.values() if isinstance(o, dict) and o.get("Type") == "Catalog"), {})
    old = resolve(objects, catalog.get("Dests"))
    if isinstance(old, dict):
        for k, v in old.items():
            dests[k] = resolve(objects, v)
    names = resolve(objects, catalog.get("Names"))
    tree = resolve(objects, names.get("Dests")) if isinstance(names, dict) else None
    stack = [tree] if tree else []
    while stack:
        node = resolve(objects, stack.pop())
        if not isinstance(node, dict):
            continue
        flat = node.get("Names") or []
        for k in range(0, len(flat) - 1, 2):
            dests[str(flat[k])] = resolve(objects, flat[k + 1])
        stack += node.get("Kids") or []
    for k, v in list(dests.items()):
        if isinstance(v, dict):
            dests[k] = resolve(objects, v.get("D"))
    return dests


def page_order(objects) -> list:
    """Page object numbers in reading order, walking the /Pages tree."""
    catalog = next((o for o in objects.values() if isinstance(o, dict) and o.get("Type") == "Catalog"), {})
    order, stack = [], [catalog.get("Pages")]
    while stack:
        ref = stack.pop(0)
        node = resolve(objects, ref)
        if not isinstance(node, dict):
            continue
        if node.get("Type") == "Page" and isinstance(ref, Ref):
            order.append(ref.num)
        stack = list(node.get("Kids") or []) + stack
    return order


def points_at_itself(rect, dest) -> bool:
    """OpenOffice sends a link whose bookmark is missing to the link's own top corner.
    Both arguments are on the same page."""
    try:
        x0, _, x1, top = (float(v) for v in rect)
        left, dest_top = float(dest[2]), float(dest[3])
    except (IndexError, TypeError, ValueError):
        return False
    return abs(dest_top - top) < 1 and min(x0, x1) - 1 <= left <= max(x0, x1) + 1


def analyze(data: bytes) -> dict:
    if not data.startswith(b"%PDF"):
        raise ValueError("not a PDF file")
    objects = load_objects(data)
    pages = {num for num, o in objects.items() if isinstance(o, dict) and o.get("Type") == "Page"}
    dests = named_destinations(objects)
    order = page_order(objects)
    number_of = {num: i + 1 for i, num in enumerate(order)}
    source_page = {}
    for num in pages:
        for annot in resolve(objects, objects[num].get("Annots")) or []:
            if isinstance(annot, Ref):
                source_page[annot.num] = number_of.get(num)
    positions = set()
    report = {"pages": len(pages), "internal_ok": 0, "external": 0, "broken": [], "links": []}
    for num, obj in objects.items():
        if not (isinstance(obj, dict) and obj.get("Subtype") == "Link"):
            continue
        dest = obj.get("Dest")
        action = resolve(objects, obj.get("A"))
        kind = "none"
        if dest is None and isinstance(action, dict):
            kind = str(action.get("S"))
            dest = action.get("D")
            if kind == "URI":
                uri = str(action.get("URI", ""))
                if uri.startswith("#") or ".pdf#" in uri.lower() or uri.lower().startswith("file:"):
                    report["broken"].append({"object": num, "reason": f"internal link exported as a URI: {uri}"})
                else:
                    report["external"] += 1
                continue
            if kind in ("GoToR", "Launch"):
                target = action.get("F")
                report["broken"].append({"object": num, "reason": f"link exported as /{kind} to a file ({target})"})
                continue
        if dest is None:
            report["broken"].append({"object": num, "reason": f"link without destination (/{kind})"})
            continue
        dest = resolve(objects, dest)
        if isinstance(dest, str):
            target = dests.get(str(dest))
            if target is None:
                report["broken"].append({"object": num, "reason": f"named destination '{dest}' does not exist"})
                continue
            dest = target
        if isinstance(dest, list) and dest and isinstance(dest[0], Ref) and dest[0].num in pages:
            if source_page.get(num) == number_of.get(dest[0].num) \
                    and points_at_itself(resolve(objects, obj.get("Rect")), dest):
                report["broken"].append({"object": num, "reason": "link points at itself: its bookmark is missing"
                                                                  f" (page {source_page.get(num)})"})
                continue
            report["internal_ok"] += 1
            positions.add((dest[0].num, *map(str, dest[1:])))
            report["links"].append({"from_page": source_page.get(num), "to_page": number_of.get(dest[0].num)})
        else:
            report["broken"].append({"object": num, "reason": f"destination is not a page: {dest!r}"[:120]})
    report["destinations"] = len(positions)      # places reached; two links to one section count once
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the internal links of a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--min-internal", type=int, default=1,
                    help="fewest internal links expected (table of contents entries + note links)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        with open(args.pdf, "rb") as fh:
            report = analyze(fh.read())
    except (OSError, ValueError) as exc:
        print(f"cannot read {args.pdf}: {exc}", file=sys.stderr)
        return 2
    report["expected_internal"] = args.min_internal
    ok = not report["broken"] and report["internal_ok"] >= args.min_internal
    report["ok"] = ok
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"pages: {report['pages']}  internal links ok: {report['internal_ok']} "
              f"(expected >= {args.min_internal})  external: {report['external']}  broken: {len(report['broken'])}")
        for item in report["broken"][:20]:
            print(f"  broken (obj {item['object']}): {item['reason']}")
        print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
