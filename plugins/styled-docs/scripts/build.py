"""Build a styled document from Markdown: DOCX (python-docx) -> ODT and PDF (OpenOffice 4) -> link check.

    python build.py --list-types
    python build.py --show-config --type study-guide [--set toc.depth=2]
    python build.py notes.md --type study-guide --out-dir out [--set meta.author="Ana"] [--formats pdf]

Run it with plain `python` (python-docx and Pillow live in the user site-packages).
The config used is saved next to the Markdown as <name>.styled-docs.json, so the next
build of the same file applies the same rules without asking again.
"""

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_pdf  # noqa: E402
from config import list_types, load_config, parse_formats  # noqa: E402
from md_parse import parse  # noqa: E402

AOO_PYTHON = {
    "Windows": r"C:\Program Files (x86)\OpenOffice 4\program\python.exe",
    "Linux": "/opt/openoffice4/program/python",
    "Darwin": "/Applications/OpenOffice.app/Contents/MacOS/python",
}


def saved_config_path(md_path: Path) -> Path:
    return md_path.with_name(md_path.stem + ".styled-docs.json")


def find_aoo_python():
    env = os.environ.get("AOO_PYTHON")
    if env and Path(env).exists():
        return env
    path = AOO_PYTHON.get(platform.system())
    return path if path and Path(path).exists() else None


def convert(docx: Path, outs: list) -> str:
    aoo = find_aoo_python()
    if not aoo:
        raise RuntimeError("OpenOffice 4 not found (set AOO_PYTHON to its program/python)")
    script = Path(__file__).resolve().parent / "aoo_convert.py"
    env = dict(os.environ)
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    try:
        proc = subprocess.run([aoo, str(script), str(docx)] + [str(o) for o in outs],
                              capture_output=True, text=True, errors="replace", env=env, timeout=300)
    except OSError as exc:
        raise RuntimeError(f"OpenOffice did not start: {exc}") from exc
    if proc.returncode != 0 or not all(Path(o).exists() for o in outs):
        raise RuntimeError("OpenOffice conversion failed:\n" + proc.stdout + proc.stderr)
    return proc.stdout


def page_map(convert_output: str) -> dict:
    """The {bookmark: page} line printed by aoo_convert.py."""
    for line in convert_output.splitlines():
        if line.startswith("pages: "):
            return json.loads(line[len("pages: "):])
    return {}


def patch_docx_pages(docx: Path, pages: dict) -> None:
    """Write the table of contents page numbers into the delivered .docx. Without them (no
    OpenOffice run), blank the tokens and ask Word to update the fields when it opens the file."""
    with zipfile.ZipFile(docx) as zin:
        items = {name: zin.read(name) for name in zin.namelist()}
    xml = items["word/document.xml"].decode("utf-8")
    xml = re.sub(r"\[\[pg:([A-Za-z0-9_]+)\]\]", lambda m: str(pages.get(m.group(1), "")), xml)
    items["word/document.xml"] = xml.encode("utf-8")
    if not pages and "word/settings.xml" in items:
        settings = items["word/settings.xml"].decode("utf-8")
        if "updateFields" not in settings:
            settings = re.sub(r"(<w:settings[^>]*>)", r'\1<w:updateFields w:val="true"/>', settings, count=1)
            items["word/settings.xml"] = settings.encode("utf-8")
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in items.items():
            zout.writestr(name, data)


def main(argv=None):
    """Exit code of the build. A file that cannot be read or written is 2: 1 means broken links."""
    try:
        return run(argv)
    except OSError as exc:
        hint = " (is it open in another program?)" if isinstance(exc, PermissionError) else ""
        print(f"error: {exc}{hint}", file=sys.stderr)
        return 2


def run(argv=None):
    ap = argparse.ArgumentParser(description="Markdown -> PDF/DOCX/ODT with per-type rules.")
    ap.add_argument("markdown", nargs="?")
    ap.add_argument("--type", help="document type: " + ", ".join(list_types()))
    ap.add_argument("--config", help="saved config file (default: <name>.styled-docs.json next to the .md)")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="override one rule")
    ap.add_argument("--out-dir", help="where the files go (default: next to the .md)")
    ap.add_argument("--formats", help="pdf, docx, odt or a comma list (default: the saved choice, else pdf)")
    ap.add_argument("--list-types", action="store_true")
    ap.add_argument("--show-config", action="store_true")
    ap.add_argument("--no-save", action="store_true", help="do not write the .styled-docs.json")
    args = ap.parse_args(argv)

    if args.list_types:
        for name, label in list_types().items():
            print(f"{name}: {label.get('es', '')} / {label.get('en', '')}")
        return 0

    md_path = Path(args.markdown).resolve() if args.markdown else None
    config_file = args.config or (saved_config_path(md_path) if md_path else None)
    parsed = None
    front = {}
    try:
        if md_path:
            parsed = parse(md_path.read_text(encoding="utf-8-sig"))      # Windows editors may add a BOM
            front = parsed.front_matter
        config = load_config(args.type, config_file, args.set, front)
        config["formats"] = parse_formats(args.formats or config["formats"])
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.show_config or not md_path:
        print(json.dumps(config, ensure_ascii=False, indent=2))
        return 0

    if not args.no_save:
        saved = {k: v for k, v in config.items()}
        saved_config_path(md_path).write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    from docx_writer import write_docx  # imported late: --list-types works without python-docx
    out_dir = Path(args.out_dir).resolve() if args.out_dir else md_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    formats = config["formats"]
    pages = {}
    # Every build makes a PDF, even an unwanted one: it gives the index its page numbers and
    # is the only format whose links can be checked. Everything is made aside, so a build that
    # fails, or a format nobody asked for, leaves the files of the folder as they were.
    with tempfile.TemporaryDirectory() as tmp:
        docx, odt, pdf = (Path(tmp) / f"{md_path.stem}.{ext}" for ext in ("docx", "odt", "pdf"))
        manifest = write_docx(parsed, config, md_path.parent, docx)
        for w in manifest["warnings"]:
            print(f"warning: {w}")
        try:
            output = convert(docx, [odt, pdf] if "odt" in formats else [pdf])
            print("\n".join(line for line in output.splitlines()
                            if not line.startswith("pages: ") and tmp not in line))
            pages = page_map(output)
        except (RuntimeError, subprocess.TimeoutExpired) as exc:
            if formats != ["docx"]:
                print(f"error: {exc}", file=sys.stderr)
                return 3
            print(f"warning: {str(exc).splitlines()[0]}; the DOCX is written, but its links are not checked "
                  "and Word fills in the page numbers of the index when it opens the file")
            pdf.unlink(missing_ok=True)          # it may be half written
        patch_docx_pages(docx, pages)
        made = {f.suffix[1:]: f.read_bytes() for f in (docx, odt, pdf) if f.exists()}

    result = 0
    if "pdf" in made:
        expected = manifest["internal_links"]
        report = check_pdf.analyze(made["pdf"])
        reached, wanted = report["destinations"], manifest["destinations"]
        # OpenOffice writes some links twice, so the count alone can hide a lost one.
        ok = not report["broken"] and report["internal_ok"] >= expected and reached >= wanted
        print(f"link check: {report['internal_ok']} internal links land on a page "
              f"(expected {expected}), {len(report['broken'])} broken, {report['pages']} pages")
        for item in report["broken"][:10]:
            print(f"  broken: {item['reason']}")
        if reached < wanted:
            print(f"  only {reached} of the {wanted} sections and notes linked can be reached")
        if not ok:
            print("FAIL: the table of contents or the notes have links without destination")
            result = 1
    for ext in made:
        if ext in formats:
            out = out_dir / f"{md_path.stem}.{ext}"
            out.write_bytes(made[ext])
            print(f"written {out}")
    return result


if __name__ == "__main__":
    # Windows gives a piped output the ANSI code page, which has no emojis: a warning would crash.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
