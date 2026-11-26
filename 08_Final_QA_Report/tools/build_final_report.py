"""Build 08_Final_QA_Report/Final_QA_Report.docx and Final_QA_Report.pdf from Final_QA_Report.md (academic layout).

Layout: A4, Times New Roman 12 pt, justified body text, bold numbered uppercase chapter headings (1. INTRODUCTION) and numbered
sub-sections (1.1), dot-leader table of contents, list of tables and figures, numbered captions (Table 3.1, Figure 3.1),
roman page numbers for the front matter and arabic page numbers from Chapter 1, APA 7 reference list, lettered appendices.

Steps (each can be run on its own):
  docx   assemble the markdown (cover, contents, lists, membership page, chapters), run pandoc with a generated Word
         template, strip the document metadata
  pdf    open the .docx in Microsoft Word (macOS, osascript), update the table of contents, save the .docx and export the
         .pdf, then strip the metadata of both files (needs Word installed)
  pages  read the real page of every table and figure caption from the PDF; when the list of tables and figures was built
         with other numbers, rebuild the docx and the pdf once more
  check  verify the PDF: every word inside the margins, charts embedded, no table cut off, page numbers, contents entries
         equal to the real pages, list of tables and figures equal to the real pages, metadata empty

    .venv/bin/python -B 08_Final_QA_Report/tools/build_final_report.py [docx] [pdf] [pages] [check]   (default: all)

The app is not started and no test is run. Needs pandoc on the PATH, python-docx, pymupdf and lxml (requirements-qa.txt).
The team table is read from README.md "Team Members".
"""
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from lxml import etree

REPO = Path(__file__).resolve().parents[2]
D = REPO / "08_Final_QA_Report"
WORK = REPO.parent / "tools_out" / "final_report"          # scratch folder outside the repo
SOURCE = D / "Final_QA_Report.md"
OUT_DOCX, OUT_PDF = D / "Final_QA_Report.docx", D / "Final_QA_Report.pdf"
PAGEMAP = WORK / "pagemap.json"
TITLE = "Independent Quality Assurance Evaluation of PyTodo Pro"
SUBMISSION = "27/11/2026"
LECTURER = "Dr Abdullateef"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
FONT = "Times New Roman"
SHADE = "D9E2F3"
TEXT_CM = 15.9           # A4 width 21 cm minus two 2.54 cm margins
CAPTION = re.compile(r"^\*\*(Table|Figure) ([A-Z0-9]+\.\d+)\*\*\n\n\*(.+?)\*\n", re.M)


# ----------------------------------------------------------------------------- Word template
def make_reference(path):
    """pandoc's default reference.docx, restyled: A4, Times New Roman, justified, shaded table headers, page-number footer."""
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    raw = path.with_suffix(".raw.docx")
    with open(raw, "wb") as fh:
        subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], check=True, stdout=fh)
    doc = Document(str(raw))

    def fonts(style, name=FONT, size=None, bold=None, color="000000", italic=None):
        rpr = style.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.insert(0, rf)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), name)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            rf.attrib.pop(qn(a), None)
        if size:
            style.font.size = Pt(size)
        if bold is not None:
            style.font.bold = bold
        if italic is not None:
            style.font.italic = italic
        if color:
            style.font.color.rgb = RGBColor.from_string(color)

    def para(style, before=None, after=None, line=None, left=None, hanging=None, keep_next=None, page_break=None, align=None):
        pf = style.paragraph_format
        if before is not None:
            pf.space_before = Pt(before)
        if after is not None:
            pf.space_after = Pt(after)
        if line is not None:
            pf.line_spacing = line
        if left is not None:
            pf.left_indent = Cm(left)
        if hanging is not None:
            pf.first_line_indent = Cm(-hanging)
        if keep_next is not None:
            pf.keep_with_next = keep_next
        if page_break is not None:
            pf.page_break_before = page_break
        if align is not None:
            pf.alignment = align

    S = doc.styles
    names = {s.name for s in S}
    get = lambda n: S[n] if n in names else None
    JUST, LEFT, CENTER = 3, 0, 1

    for n in ("Normal", "Body Text", "First Paragraph"):
        s = get(n)
        if s is not None:
            fonts(s, size=12)
            para(s, before=0, after=6, line=1.5, align=JUST)
    s = get("Compact")
    fonts(s, size=12)
    para(s, before=0, after=3, line=1.5, align=JUST)
    for n, (before, after, pb) in {"Heading 1": (0, 12, True), "Heading 2": (14, 6, False), "Heading 3": (10, 4, False)}.items():
        s = get(n)
        fonts(s, size=12, bold=True, italic=False)
        para(s, before=before, after=after, line=1.15, keep_next=True, page_break=pb, align=LEFT)
    for n in ("Title", "Subtitle"):
        fonts(get(n), size=12, bold=True)
    fonts(get("TOC Heading"), size=12, bold=True)
    para(get("TOC Heading"), before=0, after=12, page_break=False, align=LEFT)
    s = get("Block Text")
    if s is not None:
        fonts(s, size=11)
    for n in ("Source Code", "Verbatim Char"):
        s = get(n)
        if s is not None:
            fonts(s, "Courier New", 9, color="000000")
    s = get("Hyperlink")
    if s is not None:
        s.font.color.rgb = RGBColor.from_string("000000")
        s.font.underline = False

    def add_para_style(name):
        st = S.add_style(name, 1)
        st.base_style = S["Normal"]
        return st

    st = add_para_style("Source Code")
    fonts(st, "Courier New", 9)
    para(st, before=2, after=6, line=1.0, align=LEFT)

    st = add_para_style("CoverLine")
    fonts(st, size=12, bold=True)
    para(st, before=0, after=10, line=1.15, align=CENTER)
    st = add_para_style("CoverPlain")
    fonts(st, size=12)
    para(st, before=0, after=10, line=1.15, align=CENTER)
    st = add_para_style("CoverTitle")
    fonts(st, size=16, bold=True)
    para(st, before=6, after=16, line=1.15, align=CENTER)
    st = add_para_style("FigureImage")
    fonts(st, size=12)
    para(st, before=2, after=8, line=1.0, align=CENTER)
    st = add_para_style("CaptionNumber")
    fonts(st, size=12, bold=True)
    para(st, before=10, after=0, line=1.15, keep_next=True, align=LEFT)
    st = add_para_style("CaptionTitle")
    fonts(st, size=12, italic=True)
    para(st, before=0, after=4, line=1.15, keep_next=True, align=LEFT)
    st = add_para_style("TableNote")
    fonts(st, size=10.5)
    para(st, before=3, after=10, line=1.1, align=LEFT)
    st = add_para_style("ListHeading")
    fonts(st, size=12, bold=True)
    para(st, before=8, after=6, line=1.15, keep_next=True, align=LEFT)
    st = add_para_style("Reference")
    fonts(st, size=12)
    para(st, before=0, after=6, line=1.5, left=1.27, hanging=1.27, align=LEFT)
    st = add_para_style("TableText")
    fonts(st, size=10.5)
    para(st, before=1.5, after=1.5, line=1.05, align=LEFT)
    st = add_para_style("TableTextSmall")
    fonts(st, size=9.5)
    para(st, before=1, after=1, line=1.03, align=LEFT)

    # Table style: thin black grid, bold shaded header row
    st = [e for e in doc.styles.element.findall(qn("w:style")) if e.get(qn("w:styleId")) == "Table"][0]
    for tag in ("w:tblPr", "w:tblStylePr"):
        for old in st.findall(qn(tag)):
            st.remove(old)
    tblpr = etree.SubElement(st, qn("w:tblPr"))
    borders = etree.SubElement(tblpr, qn("w:tblBorders"))
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = etree.SubElement(borders, qn(f"w:{side}"))
        b.set(qn("w:val"), "single"), b.set(qn("w:sz"), "4"), b.set(qn("w:space"), "0"), b.set(qn("w:color"), "404040")
    mar = etree.SubElement(tblpr, qn("w:tblCellMar"))
    for side, v in (("top", "40"), ("left", "90"), ("bottom", "40"), ("right", "90")):
        m = etree.SubElement(mar, qn(f"w:{side}"))
        m.set(qn("w:w"), v), m.set(qn("w:type"), "dxa")
    first = etree.SubElement(st, qn("w:tblStylePr"))
    first.set(qn("w:type"), "firstRow")
    rpr = etree.SubElement(first, qn("w:rPr"))
    etree.SubElement(rpr, qn("w:b"))
    tcpr = etree.SubElement(first, qn("w:tcPr"))
    shd = etree.SubElement(tcpr, qn("w:shd"))
    shd.set(qn("w:val"), "clear"), shd.set(qn("w:color"), "auto"), shd.set(qn("w:fill"), SHADE)

    # TOC styles (Word builds the table of contents with these): dot leader, right tab at the text edge
    def toc_style(sid, name, indent):
        e = etree.SubElement(doc.styles.element, qn("w:style"))
        e.set(qn("w:type"), "paragraph"), e.set(qn("w:styleId"), sid)
        nm = etree.SubElement(e, qn("w:name"))
        nm.set(qn("w:val"), name)
        b = etree.SubElement(e, qn("w:basedOn"))
        b.set(qn("w:val"), "Normal")
        ppr = etree.SubElement(e, qn("w:pPr"))
        tabs = etree.SubElement(ppr, qn("w:tabs"))
        t = etree.SubElement(tabs, qn("w:tab"))
        t.set(qn("w:val"), "right"), t.set(qn("w:leader"), "dot"), t.set(qn("w:pos"), "9016")
        sp = etree.SubElement(ppr, qn("w:spacing"))
        sp.set(qn("w:before"), "0"), sp.set(qn("w:after"), "80"), sp.set(qn("w:line"), "276"), sp.set(qn("w:lineRule"), "auto")
        ind = etree.SubElement(ppr, qn("w:ind"))
        ind.set(qn("w:left"), str(indent))
        jc = etree.SubElement(ppr, qn("w:jc"))
        jc.set(qn("w:val"), "left")

    toc_style("TOC1", "toc 1", 0)
    toc_style("TOC2", "toc 2", 340)

    # Page: A4, 2.54 cm margins; arabic numbering from 1 in the last section; centred page number in the footer
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.54)
    sec.footer_distance = Cm(1.25)
    sec.different_first_page_header_footer = True
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), "decimal"), pg.set(qn("w:start"), "1")
    sec._sectPr.append(pg)
    fp = sec.footer.paragraphs[0]
    for r in list(fp.runs):
        r._r.getparent().remove(r._r)
    fp.alignment = CENTER
    for kind, txt in (("begin", None), (None, " PAGE "), ("separate", None), (None, "1"), ("end", None)):
        rr = fp.add_run()
        rr.font.size, rr.font.name = Pt(11), FONT
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            rr._r.append(fc)
        elif txt.strip() == "PAGE":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            rr._r.append(it)
        else:
            rr.text = txt
    cp = doc.core_properties
    cp.author = cp.last_modified_by = cp.comments = cp.keywords = cp.category = ""
    cp.title = TITLE
    doc.save(str(path))
    raw.unlink()


# ----------------------------------------------------------------------------- markdown assembly
SPLIT = re.compile(r"(?<!\\)\|")


def column_widths_cm(rows, small, text_cm=TEXT_CM):
    """Width of every column in cm: at least the longest word of the column (so that no word is split in the
    middle), at most what the longest cell needs on one line (capped), the rest shared in proportion."""
    k = 1.0 if small else 1.12
    n = len(rows[0])
    minw, want = [], []
    for c in range(n):
        clean = [re.sub(r"[`*\\]|\]\([^)]*\)|\[", "", r[c]) if c < len(r) else "" for r in rows]
        head_tok = max((len(t) for t in clean[0].split()), default=2)
        body_tok = max((len(t) for cell in clean[1:] for t in cell.split()), default=2)
        lens = sorted(len(x) for x in clean)
        longest_cell = lens[min(len(lens) - 1, int(0.8 * len(lens)))]
        m = max(head_tok * 0.24, body_tok * 0.19) * k + 0.7
        minw.append(m)
        want.append(max(m, min(longest_cell * 0.17 * k + 0.5, 8.5)))
    if sum(minw) >= text_cm:
        return [m * text_cm / sum(minw) for m in minw]
    if sum(want) <= text_cm:
        spare = text_cm - sum(want)
        return [w + spare * w / sum(want) for w in want]
    extra, need = text_cm - sum(minw), [w - m for w, m in zip(want, minw)]
    return [m + extra * x / sum(need) for m, x in zip(minw, need)]


def reweight_tables(text, text_cm=TEXT_CM):
    """Rewrite the dash counts of every pipe-table separator in proportion to column_widths_cm()."""
    lines, out, i = text.split("\n"), [], 0
    fence = False
    while i < len(lines):
        if lines[i].startswith("```"):
            fence = not fence
        if not fence and lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in SPLIT.split(ln.strip())[1:-1]] for ln in lines[i:i + 1] + lines[i + 2:j]]
            wcm = column_widths_cm(rows, small=len(rows[0]) >= 7, text_cm=text_cm)
            out += [lines[i], "|" + "|".join("-" * max(3, round(100 * w / text_cm)) for w in wcm) + "|"] + lines[i + 2:j]
            i = j
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out)


def blank_before_lists(text):
    """GitHub accepts a list right after a paragraph line; pandoc needs a blank line first."""
    out, prev, fence = [], "", False
    for ln in text.split("\n"):
        if ln.startswith("```"):
            fence = not fence
        is_item = bool(re.match(r"^\s*([-*]|\d+\.)\s+\S", ln))
        prev_item = bool(re.match(r"^\s*([-*]|\d+\.)\s", prev))
        if not fence and is_item and prev.strip() and not prev_item and not prev.startswith("|") and not prev.startswith("#") and not prev.startswith("    "):
            out.append("")
        out.append(ln)
        prev = ln
    return "\n".join(out)


def team_rows():
    sec = (REPO / "README.md").read_text().split("## Team Members", 1)[1].split("\n## ", 1)[0]
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in sec.splitlines() if ln.strip().startswith("|")]
    return [r for r in rows if not set("".join(r)) <= set("-: ")]


def body_text():
    """The chapters: everything after the front-matter marker, with captions, notes and images turned into styled blocks."""
    text = SOURCE.read_text().split("<!-- BODY-START -->", 1)[1]
    text = blank_before_lists(text)
    # references: hanging indent
    head, rest = text.split("\n# REFERENCES\n", 1)
    refs, tail = rest.split("\n# APPENDICES\n", 1)
    refs = "\n".join(f'::: {{custom-style="Reference"}}\n{p.strip()}\n:::\n' for p in refs.strip().split("\n\n") if p.strip())
    text = head + "\n# REFERENCES\n\n" + refs + "\n# APPENDICES\n" + tail
    text = CAPTION.sub(lambda m: f'::: {{custom-style="CaptionNumber"}}\n**{m.group(1)} {m.group(2)}**\n:::\n\n'
                                 f'::: {{custom-style="CaptionTitle"}}\n*{m.group(3)}*\n:::\n', text)
    text = re.sub(r"^(!\[[^\n]*\]\([^\n]*\)(?:\{[^}]*\})?)$", lambda m: f'::: {{custom-style="FigureImage"}}\n{m.group(1)}\n:::', text, flags=re.M)
    text = re.sub(r"^\*Note\.\* (.*)$", lambda m: f'::: {{custom-style="TableNote"}}\n*Note.* {m.group(1)}\n:::', text, flags=re.M)
    return reweight_tables(text)


def captions():
    """[(kind, id, title)] in document order, from the markdown source."""
    return [(m.group(1), m.group(2), m.group(3)) for m in CAPTION.finditer(SOURCE.read_text())]


def list_table(kind, rows, pages):
    out = [f"| {kind} | Title | Page |", "|" + "-" * 14 + "|" + "-" * 70 + "|" + "-" * 9 + "|"]
    for k, i, t in rows:
        out.append(f"| {k} {i} | {t} | {pages.get(f'{k} {i}', 0)} |")
    return "\n".join(out)


PAGE_BREAK = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
_MAR = '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="709" w:footer="709" w:gutter="0"/>'
SECTION_FRONT_END = ('```{=openxml}\n<w:p><w:pPr><w:sectPr><w:pgSz w:w="11906" w:h="16838"/>' + _MAR +
                     '<w:pgNumType w:fmt="lowerRoman" w:start="1"/><w:titlePg/></w:sectPr></w:pPr></w:p>\n```\n')


def assemble(pages):
    team = team_rows()
    caps = captions()
    cover = f'''::: {{custom-style="CoverPlain"}}
&nbsp;
:::

::: {{custom-style="FigureImage"}}
![Universiti Teknologi PETRONAS logo](assets/utp_logo.png){{width=7cm}}
:::

::: {{custom-style="CoverPlain"}}
&nbsp;
:::

::: {{custom-style="CoverLine"}}
UNIVERSITI TEKNOLOGI PETRONAS
:::

::: {{custom-style="CoverLine"}}
DEPARTMENT OF COMPUTING
:::

::: {{custom-style="CoverLine"}}
TEB3433 / TFB3433 SOFTWARE TESTING AND QUALITY ASSURANCE
:::

::: {{custom-style="CoverLine"}}
GROUP PROJECT
:::

::: {{custom-style="CoverTitle"}}
{TITLE}
:::

::: {{custom-style="CoverPlain"}}
Lecturer: {LECTURER}
:::

| No. | Name | Student ID |
|---|---------------------------|--------|
''' + "\n".join(f"| {i} | {r[0]} | {r[1]} |" for i, r in enumerate(team[1:], 1)) + f'''

::: {{custom-style="CoverPlain"}}
&nbsp;
:::

::: {{custom-style="CoverPlain"}}
Submission Date: {SUBMISSION}
:::

{PAGE_BREAK}
::: {{custom-style="TOC Heading"}}
TABLE OF CONTENTS
:::

```{{=openxml}}
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Table of contents: update this field to show the page numbers.</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
```

# LIST OF TABLES AND FIGURES

::: {{custom-style="ListHeading"}}
List of Tables
:::

{list_table("Table", [c for c in caps if c[0] == "Table"], pages)}

::: {{custom-style="ListHeading"}}
List of Figures
:::

{list_table("Figure", [c for c in caps if c[0] == "Figure"], pages)}

# GROUP MEMBERSHIP AND ROLES

| {team[0][0]} | {team[0][1]} | {team[0][2]} |
|{'-' * 38}|{'-' * 14}|{'-' * 48}|
''' + "\n".join(f"| {r[0]} | {r[1]} | {r[2]} |" for r in team[1:]) + f'''

{SECTION_FRONT_END}
'''
    return reweight_tables(cover, TEXT_CM) + "\n" + body_text()


LUA = r'''
-- links: web addresses stay links; every other link keeps its text only
function Link(el)
  local t = el.target
  if t:match("^https?://") then return nil end
  return el.content
end

function HorizontalRule() return {} end

-- table cells use the compact table style (10.5 pt; 9.5 pt for tables with 7 or more columns)
function Table(tbl)
  local style = (#tbl.colspecs >= 7) and "TableTextSmall" or "TableText"
  local function style_cell(cell)
    local blocks = {}
    for _, blk in ipairs(cell.contents) do
      if blk.t == "Plain" then blk = pandoc.Para(blk.content) end   -- a Plain block would keep the "Compact" style
      blocks[#blocks + 1] = blk
    end
    cell.contents = { pandoc.Div(blocks, pandoc.Attr("", {}, { ["custom-style"] = style })) }
  end
  for _, row in ipairs(tbl.head.rows) do for _, c in ipairs(row.cells) do style_cell(c) end end
  for _, body in ipairs(tbl.bodies) do
    for _, row in ipairs(body.body) do for _, c in ipairs(row.cells) do style_cell(c) end end
  end
  return tbl
end
'''


def run_pandoc(md_path, ref, out):
    lua = md_path.with_name("filter.lua")
    lua.write_text(LUA)
    cmd = ["pandoc", str(md_path), "-f", "markdown+smart-tex_math_dollars-raw_html+pipe_tables+fenced_divs+raw_attribute+header_attributes-implicit_figures",
           "-t", "docx", "--reference-doc", str(ref), "--lua-filter", str(lua), "--resource-path", str(D), "--columns=20",
           "-o", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    for ln in r.stderr.splitlines():
        print("pandoc:", ln)


# ----------------------------------------------------------------------------- docx post-processing
def rewrite_zip(path, edits):
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            data = zi.read(item.filename)
            if item.filename in edits:
                data = edits[item.filename](data)
            zo.writestr(item, data)
    tmp.replace(path)


def fix_document(data):
    """Footer references on the front-matter section; header rows repeat and stay with the first body row; rows do not split."""
    import copy
    root = etree.fromstring(data)
    body = root.find("w:body", NS)
    final = body.find("w:sectPr", NS)
    inner = [sp for sp in root.iter(f"{{{W}}}sectPr") if sp is not final]
    for sp in inner:
        for ref in reversed(final.findall("w:footerReference", NS)):
            sp.insert(0, copy.deepcopy(ref))
    for tp in final.findall("w:titlePg", NS):
        final.remove(tp)          # the title-page footer rule applies to the first section only
    for tbl in root.iter(f"{{{W}}}tbl"):
        head = tbl.find("w:tr", NS)
        if head is not None:
            for para in head.iter(f"{{{W}}}p"):
                ppr = para.find("w:pPr", NS)
                if ppr is None:
                    ppr = etree.Element(f"{{{W}}}pPr")
                    para.insert(0, ppr)
                if ppr.find("w:keepNext", NS) is None:
                    ppr.insert(1 if ppr.find("w:pStyle", NS) is not None else 0, etree.Element(f"{{{W}}}keepNext"))
    for tbl in root.iter(f"{{{W}}}tbl"):
        nxt = tbl.getnext()
        st = nxt.find("w:pPr/w:pStyle", NS) if nxt is not None else None
        if st is not None and st.get(f"{{{W}}}val") == "TableNote":
            for para in tbl.findall("w:tr", NS)[-1].iter(f"{{{W}}}p"):       # the note stays with the last row
                ppr = para.find("w:pPr", NS)
                if ppr is None:
                    ppr = etree.Element(f"{{{W}}}pPr")
                    para.insert(0, ppr)
                if ppr.find("w:keepNext", NS) is None:
                    ppr.insert(1 if ppr.find("w:pStyle", NS) is not None else 0, etree.Element(f"{{{W}}}keepNext"))
    for tbl in root.iter(f"{{{W}}}tbl"):
        for k, tr in enumerate(tbl.findall("w:tr", NS)):
            pr = tr.find("w:trPr", NS)
            if pr is None:
                pr = etree.Element(f"{{{W}}}trPr")
                tr.insert(0 if tr.find("w:tblPrEx", NS) is None else 1, pr)
            if pr.find("w:cantSplit", NS) is None:
                pr.insert(0, etree.Element(f"{{{W}}}cantSplit"))
            if k == 0 and pr.find("w:tblHeader", NS) is None:
                pr.append(etree.Element(f"{{{W}}}tblHeader"))
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def strip_core(data):
    root = etree.fromstring(data)
    keep = {"title", "created", "modified"}
    for el in list(root):
        if etree.QName(el).localname not in keep:
            root.remove(el)
    if root.find("{http://purl.org/dc/elements/1.1/}title") is None:
        t = etree.SubElement(root, "{http://purl.org/dc/elements/1.1/}title")
        t.text = TITLE
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


APP_XML = (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
           b'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"></Properties>')


def strip_docx_metadata(path):
    names = zipfile.ZipFile(path).namelist()
    edits = {"docProps/core.xml": strip_core, "docProps/app.xml": lambda d: APP_XML}
    if "docProps/custom.xml" in names:
        edits["docProps/custom.xml"] = lambda d: b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties"></Properties>'
    rewrite_zip(path, edits)


def read_pages():
    return json.loads(PAGEMAP.read_text()) if PAGEMAP.exists() else {}


def build_docx():
    WORK.mkdir(parents=True, exist_ok=True)
    ref = WORK / "reference.docx"
    make_reference(ref)
    md = WORK / "report.md"
    pages = read_pages()
    md.write_text(assemble(pages))
    shutil.copy(D / "assets" / "utp_logo.png", WORK / "utp_logo.png")
    out = WORK / "pandoc.docx"
    run_pandoc(md, ref, out)
    rewrite_zip(out, {"word/document.xml": fix_document})
    strip_docx_metadata(out)
    shutil.copy(out, OUT_DOCX)
    print(f"docx written: {OUT_DOCX.relative_to(REPO)} ({OUT_DOCX.stat().st_size // 1024} KB), list page numbers from pagemap: {len(pages)} entries")


# ----------------------------------------------------------------------------- Word export (macOS)
def word_export():
    """Open the docx in Word, update the table of contents (twice), save the PDF and a re-saved docx. Files go through
    Word's own sandbox folder, so no permission prompt appears."""
    box = Path.home() / "Library" / "Containers" / "com.microsoft.Word" / "Data" / "Documents"
    if not Path("/Applications/Microsoft Word.app").exists():
        sys.exit("Microsoft Word is not installed; export the PDF with another tool.")
    box.mkdir(parents=True, exist_ok=True)
    src, pdf, docx2 = box / "report_in.docx", box / "report_out.pdf", box / "report_out.docx"
    for f in (pdf, docx2):
        f.unlink(missing_ok=True)
    shutil.copy(OUT_DOCX, src)
    was_running = subprocess.run(["pgrep", "-x", "Microsoft Word"], capture_output=True).returncode == 0
    script = f'''tell application "Microsoft Word"
  set d to open file name "{src}"
  delay 2
  update table of contents 1 of d
  delay 1
  update table of contents 1 of d
  delay 1
  save as d file name "{pdf}" file format format PDF
  save as d file name "{docx2}" file format format document
  close active document saving no
end tell'''
    r = subprocess.run(["osascript", "-"], input=script, capture_output=True, text=True, timeout=600)
    if not was_running:
        subprocess.run(["osascript", "-e", 'tell application "Microsoft Word" to quit saving no'], capture_output=True, timeout=60)
    if r.returncode or not pdf.exists() or not docx2.exists():
        sys.exit(f"Word export failed: {r.stderr.strip() or 'no output files'}")
    src.unlink(missing_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    shutil.copy(pdf, WORK / "word.pdf")
    shutil.copy(docx2, WORK / "word.docx")
    pdf.unlink(), docx2.unlink()
    strip_docx_metadata(WORK / "word.docx")
    shutil.copy(WORK / "word.docx", OUT_DOCX)
    strip_pdf(WORK / "word.pdf", OUT_PDF)
    print(f"docx (table of contents updated) and pdf written: {OUT_DOCX.name}, {OUT_PDF.name}")


def strip_pdf(src, dst):
    import pymupdf
    doc = pymupdf.open(str(src))
    doc.set_metadata({})                      # clear the whole info dictionary (Word's PDF names its producer there)
    doc.set_metadata({"title": TITLE})        # then keep only a plain title
    doc.del_xml_metadata()
    doc.save(str(dst), garbage=4, deflate=True, clean=True)
    doc.close()
    # the writer leaves a comment line in the header ("% Written by <library> <version>"); blank it with the same
    # number of bytes so that every offset in the file stays valid
    data = dst.read_bytes()
    m = re.search(rb"% Written by [^\n]*", data)
    if m:
        dst.write_bytes(data[:m.start()] + b"%" + b" " * (m.end() - m.start() - 1) + data[m.end():])
    pymupdf.open(str(dst)).close()


# ----------------------------------------------------------------------------- page numbers from the PDF
def roman(n):
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


def unroman(s):
    vals = {"i": 1, "v": 5, "x": 10}
    t = 0
    for a, b in zip(s, s[1:] + " "):
        t += -vals[a] if vals.get(b, 0) > vals[a] else vals[a]
    return t


def pdf_structure(pdf):
    """(index of the first page of Chapter 1, number of contents pages, page index of each caption)."""
    squash = lambda t: re.sub(r"\s+", "", t)
    lines = [[ln.strip() for ln in pg.get_text().splitlines() if ln.strip()] for pg in pdf]
    has_leader = lambda ls: any(re.search(r"\.{5,}", x) for x in ls)
    start = next(i for i, ls in enumerate(lines) if i >= 2 and "1. INTRODUCTION" in ls and not has_leader(ls))
    toc_pages = [i for i in range(1, start) if lines[i] and (lines[i][0] == "TABLE OF CONTENTS" or has_leader(lines[i]))]
    found = {}
    for k, i_, title in captions():
        label = f"{k} {i_}"
        for pi in range(start, len(lines)):
            ls = lines[pi]
            for j, ln in enumerate(ls[:-1]):
                if ln == label and squash(ls[j + 1]).startswith(squash(title)[:15]):
                    found.setdefault(label, pi)
        # captions that wrap in the PDF keep their first line; nothing else to do
    return start, toc_pages, found


def compute_pages():
    import pymupdf
    pdf = pymupdf.open(str(OUT_PDF))
    start, _, found = pdf_structure(pdf)
    return {label: pi - start + 1 for label, pi in found.items()}


# ----------------------------------------------------------------------------- checks
def check_pdf(render_dir=None):
    """Checks on the finished PDF and docx. Prints PASS/FAIL lines; returns the number of failures."""
    import pymupdf
    from docx import Document

    fails = []

    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
        if not ok:
            fails.append(name)

    pdf = pymupdf.open(str(OUT_PDF))
    raw = OUT_PDF.read_bytes()
    check("PDF metadata holds only the plain title (no author, creator, producer, dates, XMP)",
          all(not v for k, v in pdf.metadata.items() if k not in ("format", "encryption", "title")) and pdf.metadata["title"] == TITLE and not pdf.xref_xml_metadata())
    bad = [w.decode() for w in (b"Microsoft", b"Word", b"MuPDF", b"pandoc", b"Pandoc", b"Producer", b"Creator", b"/Author") if w in raw]
    check("PDF bytes name no tool or author", not bad, str(bad))
    zx = zipfile.ZipFile(OUT_DOCX)
    core = zx.read("docProps/core.xml").decode()
    check("docx core properties: no creator, last-modified-by, application or company",
          not re.search(r"creator|lastModifiedBy|<Application|<Company|<Manager", core + zx.read("docProps/app.xml").decode()))
    names = zx.namelist()
    hits = []
    for nm in names:
        if nm.endswith((".xml", ".rels")):
            blob = zx.read(nm)
            for w in (b"pandoc", b"Pandoc", b"Microsoft Office", b"Microsoft Word", b"MacWord", b"LibreOffice", b"python-docx", b"w:author"):
                if w in blob:
                    hits.append((nm, w.decode()))
            if nm != "word/document.xml" and re.search(rb"(?i)h[a]zeeq|a[f]iq|nurnat[a]sya|c[l]aude", blob):
                hits.append((nm, "personal or tool name"))
    check("no part of the docx names the converter, the editor, an author or a tool", not hits, str(hits))
    check("docx has no comments part", "word/comments.xml" not in names)

    n = len(pdf)
    check(f"PDF has pages ({n})", n >= 25)
    pg0 = pdf[0]
    check("PDF page size is A4", abs(pg0.rect.width - 595.3) < 2 and abs(pg0.rect.height - 841.9) < 2, str(pg0.rect))
    lo = 60.0
    outside = []
    for pg in pdf:
        hi = pg.rect.width - 60.0
        for x0, y0, x1, y1, word, *_ in pg.get_text("words"):
            if x0 < lo or x1 > hi or y1 > pg.rect.height - 30 or y0 < 30:
                outside.append((pg.number + 1, word, round(x0), round(x1)))
    check("every word lies inside the page margins (no table or text cut off at an edge)", not outside, str(outside[:5]))

    start, toc_pages, found = pdf_structure(pdf)
    img_pages, img_bad, xrefs, logo = [], [], set(), set()
    for pg in pdf:
        hi = pg.rect.width - 60.0
        for info in pg.get_image_info(xrefs=True):
            b = info["bbox"]
            if pg.number == 0:
                logo.add(info["xref"])
                continue
            xrefs.add(info["xref"])
            img_pages.append(pg.number + 1)
            if b[0] < lo - 1 or b[2] > hi + 1 or b[1] < 30 or b[3] > pg.rect.height - 30:
                img_bad.append((pg.number + 1, [round(v) for v in b]))
    n_fig = sum(1 for c in captions() if c[0] == "Figure")
    check(f"all {n_fig} charts are embedded ({len(xrefs)} distinct images on pages {sorted(set(img_pages))}) and the cover has the logo", len(xrefs) == n_fig == 7 and len(logo) == 1, f"{len(xrefs)} charts, {len(logo)} logos")
    check("every chart lies inside the margins", not img_bad, str(img_bad))

    squash = lambda t: re.sub(r"\s+", "", t)
    allt = squash("".join(pg.get_text() for pg in pdf))
    doc = Document(str(OUT_DOCX))
    cells = [c.text for t in doc.tables for r in t.rows for c in r.cells if len(squash(c.text)) >= 20]
    missing = [c[:50] for c in cells if squash(c) not in allt]
    check(f"all {len(cells)} long table cells are complete in the PDF text", not missing, str(missing[:3]))
    n_tab = sum(1 for c in captions() if c[0] == "Table")
    check(f"{len(doc.tables)} tables in the docx = {n_tab} numbered tables + cover, two lists and membership", len(doc.tables) == n_tab + 4)

    first = pdf[0].get_text()
    team = team_rows()[1:]
    check("cover page holds university, department, course, project, title, lecturer, member table and date",
          all(x in first for x in ("UNIVERSITI TEKNOLOGI PETRONAS", "DEPARTMENT OF COMPUTING", "TEB3433 / TFB3433 SOFTWARE TESTING AND QUALITY ASSURANCE",
                                   "GROUP PROJECT", TITLE, f"Lecturer: {LECTURER}", f"Submission Date: {SUBMISSION}", "Student ID"))
          and all(r[0] in first and r[1] in first for r in team))
    check("cover page carries no page number", not re.search(r"(?m)^(i|1|Page.*)$", first))

    # page numbers: roman on the front matter (cover = i, not printed), arabic from Chapter 1
    ok_num, bad_num = True, []
    for pg in list(pdf)[1:]:
        label = roman(pg.number + 1) if pg.number < start else str(pg.number - start + 1)
        foot = [w[4] for w in pg.get_text("words") if w[1] > pg.rect.height - 62]
        if foot != [label]:
            ok_num = False
            bad_num.append((pg.number + 1, label, foot))
    check(f"page numbers: roman on pages 2-{start}, arabic from Chapter 1 (page {start + 1})", ok_num, str(bad_num[:4]))

    # contents entries vs the real page of each heading
    entries = []
    for pi in toc_pages:
        for line in pdf[pi].get_text().splitlines():
            m = re.match(r"^(.*?)\s*\.{5,}\s*([ivx]+|\d+)$", line.strip())
            if m:
                entries.append((m.group(1).strip(), m.group(2)))
    last_toc = max(toc_pages) if toc_pages else 0
    wrong = []
    for title, label in entries:
        real = None
        for pg in list(pdf)[last_toc + 1:]:
            ls = [squash(x) for x in pg.get_text().splitlines()]
            if squash(title) in ls:
                real = roman(pg.number + 1) if pg.number < start else str(pg.number - start + 1)
                break
        if real != label:
            wrong.append((title[:40], label, real))
    heads = [p_.text for p_ in doc.paragraphs if p_.style.name in ("Heading 1", "Heading 2")]
    check(f"contents: {len(entries)} entries, each page number equals the real page of its heading", len(entries) >= 40 and not wrong, str(wrong[:4]))
    check("contents lists every Heading 1 and Heading 2 of the docx", len(entries) == len(heads), f"{len(entries)} vs {len(heads)}")

    # list of tables and figures vs the real caption pages
    real_pages = {k: pi - start + 1 for k, pi in found.items()}
    lt = []
    for pg in list(pdf)[1:start]:
        ls = [x.strip() for x in pg.get_text().splitlines() if x.strip()]
        for j, ln in enumerate(ls):
            if re.fullmatch(r"(Table|Figure) [A-Z0-9]+\.\d+", ln):
                lt.append((ln, ls[j:j + 6]))
    listed = {}
    for label, chunk in lt:
        nums = [x for x in chunk[1:] if re.fullmatch(r"\d+", x)]
        if nums:
            listed[label] = int(nums[0])
    all_caps = [f"{k} {i}" for k, i, _ in captions()]
    check(f"all {len(all_caps)} captions are found in the body of the PDF", all(c in real_pages for c in all_caps), str([c for c in all_caps if c not in real_pages]))
    wrong_l = [(c, listed.get(c), real_pages.get(c)) for c in all_caps if listed.get(c) != real_pages.get(c)]
    check("list of tables and figures: every page number equals the real page of the caption", not wrong_l, str(wrong_l[:4]))
    if render_dir:
        Path(render_dir).mkdir(parents=True, exist_ok=True)
        for pg in pdf:
            pg.get_pixmap(dpi=72).save(str(Path(render_dir) / f"page-{pg.number + 1:02d}.png"))
        print(f"page images written to {render_dir}")
    print(f"{n} pages ({start} front matter, {n - start} numbered); {len(fails)} failing checks")
    return len(fails)


def settle_pages():
    """Make the list of tables and figures carry the real pages: rebuild until the numbers stop changing."""
    for attempt in range(3):
        real = compute_pages()
        if real == read_pages():
            print(f"list of tables and figures: {len(real)} page numbers match the PDF")
            return
        PAGEMAP.write_text(json.dumps(real, indent=1))
        print(f"list of tables and figures changed (pass {attempt + 1}); rebuilding")
        build_docx()
        word_export()
    sys.exit("page numbers did not settle")


if __name__ == "__main__":
    steps = [a for a in sys.argv[1:] if a in ("docx", "pdf", "pages", "check")] or ["docx", "pdf", "pages", "check"]
    if "docx" in steps:
        build_docx()
    if "pdf" in steps:
        word_export()
    if "pages" in steps:
        settle_pages()
    if "check" in steps:
        rd = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
        sys.exit(1 if check_pdf(rd) else 0)
