# -*- coding: utf-8 -*-
# Run with OpenOffice's own Python 2.7, not the system Python:
#   "C:\Program Files (x86)\OpenOffice 4\program\python.exe" aoo_convert.py in.docx out.odt out.pdf
# Apache OpenOffice 4 has no --convert-to (that is LibreOffice); this starts it headless and
# converts over UNO. Adapted from finalize-skill/scripts/aoo_convert.py, plus:
#   - a private user profile and a free port, so it never attaches to an OpenOffice the user
#     has open and two conversions can run side by side;
#   - fields (page numbers of the table of contents) are refreshed after the bookmarks get
#     their real names back, before exporting.
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

def find_program():
    """OpenOffice's program/ folder: AOO_PROGRAM if set, else the first folder above this Python
    that holds soffice (Windows: program\\python-core-2.7.18\\bin\\python.exe; Linux: program/python)."""
    if os.environ.get("AOO_PROGRAM"):
        return os.environ["AOO_PROGRAM"]
    folder = os.path.dirname(os.path.abspath(sys.executable))
    for _ in range(4):
        if os.path.exists(os.path.join(folder, "soffice.exe")) or os.path.exists(os.path.join(folder, "soffice")):
            return folder
        folder = os.path.dirname(folder)
    return r"C:\Program Files (x86)\OpenOffice 4\program"


PROGRAM = find_program()
sys.path.insert(0, PROGRAM)
os.environ["PATH"] = PROGRAM + os.pathsep + os.environ.get("PATH", "")
os.environ.setdefault("URE_BOOTSTRAP", "vnd.sun.star.pathname:" + os.path.join(PROGRAM, "fundamental.ini"))

import uno
from com.sun.star.beans import PropertyValue

SOFFICE = os.path.join(PROGRAM, "soffice.exe" if os.name == "nt" else "soffice")


def prop(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def url(path):
    return uno.systemPathToFileUrl(os.path.abspath(path))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def restore_bookmark_names(src, doc):
    """AOO imports DOCX bookmarks as Bookmark, Bookmark1... in document order; give back the real
    names so the internal links (table of contents, notes) keep pointing somewhere."""
    import re
    import zipfile
    xml = zipfile.ZipFile(src).read("word/document.xml").decode("utf-8")
    names = re.findall(r'<w:bookmarkStart [^>]*w:name="([^"]+)"', xml)
    marks = doc.getBookmarks()
    restored = 0
    for i, real in enumerate(names):
        generic = "Bookmark" if i == 0 else "Bookmark%d" % i
        if marks.hasByName(generic) and not marks.hasByName(real):
            marks.getByName(generic).setName(real)
            restored += 1
    missing = [n for n in names if not marks.hasByName(n)]
    print("bookmarks: %d in docx, %d renamed, %d missing" % (len(names), restored, len(missing)))
    if missing:
        print("missing bookmarks: " + ", ".join(missing[:10]))


def page_reference_fields(doc):
    """OpenOffice imports a DOCX PAGEREF field as its plain result. styled-docs writes the token
    [[pg:<bookmark>]] as that result; swap each token for a live page-number reference to the
    bookmark and report the page it shows (build.py writes it back into the .docx)."""
    import json
    search = doc.createSearchDescriptor()
    search.SearchString = r"\[\[pg:[A-Za-z0-9_]+\]\]"
    search.SearchRegularExpression = True
    found = doc.findAll(search)
    fields = []
    for i in range(found.getCount()):
        rng = found.getByIndex(i)
        name = rng.getString()[5:-2]
        field = doc.createInstance("com.sun.star.text.TextField.GetReference")
        field.ReferenceFieldSource = 2      # com.sun.star.text.ReferenceFieldSource.BOOKMARK
        field.SourceName = name
        field.ReferenceFieldPart = 0        # com.sun.star.text.ReferenceFieldPart.PAGE
        rng.getText().insertTextContent(rng, field, True)
        fields.append((name, field))
    doc.getTextFields().refresh()
    pages = dict((name, field.getPresentation(False)) for name, field in fields)
    if pages:
        print("pages: " + json.dumps(pages))


def center_inline_images(doc):
    """Small inline pictures (the emoji PNGs) come in from the DOCX hanging above the line, and
    OpenOffice also adds a stray page-anchored copy of every picture, large ones included. Centre
    the inline ones on the text and drop the copies. Access by index: several pictures share a name (same emoji)."""
    from com.sun.star.text.TextContentAnchorType import AS_CHARACTER, AT_PAGE
    # The stray copies live on the draw page, anchored to the page at (0, 0).
    page = doc.getDrawPage()
    stray = []
    for i in range(page.getCount()):
        shape = page.getByIndex(i)
        try:
            if shape.AnchorType == AT_PAGE and shape.getPosition().X == 0 and shape.getPosition().Y == 0:
                stray.append(shape)
        except Exception:
            continue
    for shape in stray:
        page.remove(shape)
    if stray:
        print("removed %d stray picture copies" % len(stray))
    # The inline pictures are text graphic objects, not draw-page shapes.
    graphics = doc.getGraphicObjects()
    centred = 0
    for i in range(graphics.getCount()):
        g = graphics.getByIndex(i)
        try:
            if g.AnchorType == AS_CHARACTER and g.Height < 1000:
                g.TopMargin = g.BottomMargin = 0
                g.VertOrient = 0                                   # NONE: an offset from the baseline
                g.VertOrientPosition = -int(g.Height * 0.85)        # sink 15 %, level with the capitals
                centred += 1
        except Exception:
            continue
    if centred:
        print("centred %d inline pictures" % centred)


def main():
    src, outs = sys.argv[1], sys.argv[2:]
    if not os.path.isfile(src):
        print("no such file: " + src)
        return 1
    port = free_port()
    profile = tempfile.mkdtemp(prefix="aoo-profile-")
    proc = subprocess.Popen([SOFFICE, "-headless", "-invisible", "-norestore", "-nofirststartwizard",
                             "-env:UserInstallation=" + uno.systemPathToFileUrl(profile),
                             "-accept=socket,host=127.0.0.1,port=%d;urp;" % port])
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    ctx = None
    for _ in range(90):
        try:
            ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % port)
            break
        except Exception:
            time.sleep(1)
    if ctx is None:
        print("could not connect to OpenOffice")
        proc.kill()
        return 1
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    status = 1
    try:
        doc = desktop.loadComponentFromURL(url(src), "_blank", 0, (prop("Hidden", True),))
        if doc is None:
            print("OpenOffice could not open " + src)
        else:
            restore_bookmark_names(src, doc)
            center_inline_images(doc)          # before the page numbers: it moves lines
            page_reference_fields(doc)
            doc.getTextFields().refresh()
            doc.refresh()
            filters = {".odt": "writer8", ".pdf": "writer_pdf_Export"}
            for out in outs:
                doc.storeToURL(url(out), (prop("FilterName", filters[os.path.splitext(out)[1].lower()]),))
                print("written " + out)
            doc.close(True)
            status = 0
    finally:
        try:
            desktop.terminate()
        except Exception:
            pass
        for _ in range(30):
            if proc.poll() is not None:
                break
            time.sleep(1)
        if proc.poll() is None:
            proc.kill()
        shutil.rmtree(profile, ignore_errors=True)
    return status

if __name__ == "__main__":
    sys.exit(main())
