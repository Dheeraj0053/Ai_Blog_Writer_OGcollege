from __future__ import annotations

from typing import Any, Dict

from docx import Document
from docx.shared import Inches


def _add_kv(document: Document, key: str, value: str) -> None:
    p = document.add_paragraph()
    run1 = p.add_run(f"{key}: ")
    run1.bold = True
    p.add_run(value)


def _add_table(document: Document, table_obj: Dict[str, Any]) -> None:
    title = (table_obj.get("title") or "").strip()
    headers = table_obj.get("headers") or []
    rows = table_obj.get("rows") or []

    if title:
        document.add_paragraph(title).runs[0].bold = True

    if not headers or not rows:
        return

    t = document.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    hdr_cells = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)

    for r in rows:
        row_cells = t.add_row().cells
        for i in range(min(len(headers), len(r))):
            row_cells[i].text = str(r[i])


def build_docx(*, blog: Dict[str, Any], image_path: str, output_path: str) -> None:
    document = Document()

    # Title
    document.add_heading(str(blog.get("title", "")).strip(), level=0)

    # Description
    document.add_paragraph(str(blog.get("description", "")).strip())

    # Meta
    _add_kv(document, "Slug", str(blog.get("slug", "")).strip())
    _add_kv(document, "Category", str(blog.get("category", "")).strip())
    _add_kv(document, "Keywords", ", ".join(blog.get("keywords") or []))
    _add_kv(document, "Tags", ", ".join(blog.get("tags") or []))

    # Image + alt text
    document.add_paragraph()
    try:
        document.add_picture(image_path, width=Inches(6.8))
    except Exception:
        # If picture insertion fails, still keep the doc usable.
        document.add_paragraph(f"[Image file could not be inserted: {image_path}]")
    _add_kv(document, "Image Alt Text", str(blog.get("image_alt_text", "")).strip())

    # Key takeaway
    document.add_heading("Key Takeaway", level=1)
    document.add_paragraph(str(blog.get("key_takeaway", "")).strip())

    # Main sections
    for sec in blog.get("sections") or []:
        document.add_heading(str(sec.get("h2", "")).strip(), level=1)
        intro = str(sec.get("intro", "")).strip()
        if intro:
            document.add_paragraph(intro)

        for sub in sec.get("subsections") or []:
            document.add_heading(str(sub.get("h3", "")).strip(), level=2)
            document.add_paragraph(str(sub.get("content", "")).strip())

        for t in sec.get("tables") or []:
            _add_table(document, t)
            document.add_paragraph()

    # Conclusion
    document.add_heading("Conclusion", level=1)
    document.add_paragraph(str(blog.get("conclusion", "")).strip())

    # Verified Sources
    document.add_heading("Verified Sources", level=1)
    for s in blog.get("verified_sources") or []:
        document.add_paragraph(str(s).strip(), style="List Bullet")

    # FAQs
    document.add_heading("FAQs", level=1)
    for faq in blog.get("faqs") or []:
        q = str(faq.get("q", "")).strip()
        a = str(faq.get("a", "")).strip()
        if q:
            document.add_paragraph(q).runs[0].bold = True
        if a:
            document.add_paragraph(a)

    # Image prompt (useful for auditing)
    document.add_heading("Gemini Image Prompt", level=1)
    document.add_paragraph(str(blog.get("gemini_image_prompt", "")).strip())

    document.save(output_path)

