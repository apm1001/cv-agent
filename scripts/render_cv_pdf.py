import argparse
import os
import re
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS_DIR = os.path.join(PROJECT_ROOT, "icons")
CONTACT_LINKS_FILE = os.path.join(ICONS_DIR, "links.txt")


def wrap_text(text, font_name, font_size, max_width, c):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if c.stringWidth(candidate, font_name, font_size) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def load_contact_values():
    values = {}
    if not os.path.exists(CONTACT_LINKS_FILE):
        return values

    with open(CONTACT_LINKS_FILE, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or ":" not in line:
                continue
            key, value = line.split(":", 1)
            values[key.strip().lower()] = value.strip()
    return values


def looks_like_contact_line(line):
    normalized = line.lower()
    return (
        normalized.startswith("contact:")
        or "github" in normalized
        or "linkedin" in normalized
        or "@" in normalized
        or bool(re.search(r"https?://", normalized))
    )


def _icon_size_mm(contact, base_size):
    return base_size * contact.get("scale", 1.0)


def contact_row_width(contacts, base_icon_size, item_gap):
    total = 0
    visible = [contact for contact in contacts if os.path.exists(contact["icon"])]
    for i, contact in enumerate(visible):
        total += _icon_size_mm(contact, base_icon_size)
        if i < len(visible) - 1:
            total += item_gap
    return total


def draw_contact_row(c, x, y, max_x, contacts, font_name, font_size):
    cursor_x = x
    icon_size = 4.2 * mm
    item_gap = 3.2 * mm

    for contact in contacts:
        url = contact["url"]
        icon_path = contact["icon"]

        has_icon = os.path.exists(icon_path)
        this_icon_size = _icon_size_mm(contact, icon_size)
        item_w = this_icon_size if has_icon else 0

        if cursor_x + item_w > max_x and cursor_x > x:
            y -= font_size + (2.5 * mm)
            cursor_x = x

        if has_icon:
            icon_y = y - (this_icon_size * 0.30)
            c.drawImage(
                icon_path,
                cursor_x,
                icon_y,
                width=this_icon_size,
                height=this_icon_size,
                preserveAspectRatio=True,
                mask="auto",
            )
            if url:
                c.linkURL(
                    url,
                    (cursor_x, icon_y, cursor_x + this_icon_size, icon_y + this_icon_size),
                    relative=0,
                    thickness=0,
                )

        cursor_x += item_w + item_gap

    return y


HEADINGS = {
    "Core Expertise",
    "Professional Experience",
    "Selected Projects",
    "Reliability and Observability",
    "Publications",
    "Education and Certifications",
    # "Summary",
    "Skills",
    "Experience",
    "Projects",
    "Documentation and Collaboration",
    "Education",
    "Certifications",
    "Languages",
}


def render(input_md, output_pdf, font_size_base=9.4, leading=11.4):
    c = canvas.Canvas(str(output_pdf), pagesize=A4)
    width, height = A4

    margin_x = 16 * mm
    top = height - 16 * mm
    y = top
    max_width = width - (2 * margin_x)

    with open(input_md, "r", encoding="utf-8") as f:
        lines = [line.rstrip("\n") for line in f]

    title_font = "Helvetica-Bold"
    body_font = "Helvetica"
    contact_values = load_contact_values()
    contacts = [
        {
            "icon": os.path.join(ICONS_DIR, "gmail.png"),
            "text": contact_values.get("gmail", ""),
            "url": f"mailto:{contact_values.get('gmail', '')}" if contact_values.get("gmail") else "",
            "scale": 1.18,
        },
        {
            "icon": os.path.join(ICONS_DIR, "github.png"),
            "text": contact_values.get("github", ""),
            "url": contact_values.get("github", ""),
            "scale": 1.0,
        },
        {
            "icon": os.path.join(ICONS_DIR, "linkedin.png"),
            "text": contact_values.get("linkedin", ""),
            "url": contact_values.get("linkedin", ""),
            "scale": 1.0,
        },
    ]
    contacts = [item for item in contacts if item["text"]]

    bottom_margin = 14 * mm
    divider_drawn = False

    for idx, line in enumerate(lines):
        if line.strip() == "[[PAGE_BREAK]]":
            c.showPage()
            y = top
            continue

        if idx == 0:
            c.setFont(title_font, 15)
            c.drawString(margin_x, y, line)
            y -= leading * 1.28
            continue
        if idx == 1:
            c.setFont(title_font, 10.5)
            c.drawString(margin_x, y, line)
            y -= leading * 1.08
            continue
        if idx == 2:
            c.setFont(body_font, font_size_base)
            c.drawString(margin_x, y, line)

            if contacts:
                location_w = c.stringWidth(line, body_font, font_size_base)
                base_icon_size = 4.2 * mm
                item_gap = 3.2 * mm
                row_w = contact_row_width(contacts, base_icon_size, item_gap)
                contacts_x = width - margin_x - row_w
                min_x = margin_x + location_w + (4.5 * mm)
                if contacts_x < min_x:
                    contacts_x = min_x
                c.setFont(body_font, 8.8)
                y = draw_contact_row(c, contacts_x, y, width - margin_x, contacts, body_font, 8.8)

            y -= leading * 0.92
            c.line(margin_x, y + 1, width - margin_x, y + 1)
            divider_drawn = True
            y -= leading * 0.95
            continue

        if idx == 3 and (not line.strip() or looks_like_contact_line(line)):
            continue

        if not line.strip():
            y -= leading * 0.52
            continue

        if idx >= 3 and not divider_drawn:
            c.line(margin_x, y + 2, width - margin_x, y + 2)
            divider_drawn = True
            y -= leading * 0.35

        is_heading = line in HEADINGS
        is_role_line = bool(re.search(r"\(\d{2}/\d{4}\s*-\s*(Present|\d{2}/\d{4})\)$", line))

        if is_heading:
            y -= leading * 0.24
            c.setFont(title_font, 10.4)
            c.drawString(margin_x, y, line)
            y -= leading * 1.02
            continue

        if is_role_line:
            c.setFont(title_font, 9.7)
            c.drawString(margin_x, y, line)
            y -= leading * 1.08
            continue

        indent = 0
        prefix = ""
        if line.startswith("- "):
            indent = 12
            prefix = "- "
            content = line[2:]
        else:
            content = line

        c.setFont(body_font, font_size_base)
        wrapped = wrap_text(content, body_font, font_size_base, max_width - indent, c)
        for i, wline in enumerate(wrapped):
            if y < bottom_margin:
                c.showPage()
                y = top
                c.setFont(body_font, font_size_base)
            draw_prefix = prefix if i == 0 and prefix else ""
            c.drawString(margin_x + indent, y, f"{draw_prefix}{wline}")
            y -= leading * 0.92

    page_count = c.getPageNumber()
    c.save()
    return page_count


def discover_default_input_md():
    output_dir = Path(PROJECT_ROOT) / "output"
    if not output_dir.exists():
        return None
    cv_like_files = sorted(output_dir.glob("*CV*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if cv_like_files:
        return cv_like_files[0]

    md_files = sorted(output_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    return md_files[0] if md_files else None


def resolve_paths(args):
    if args.input:
        input_md = Path(args.input).expanduser().resolve()
    else:
        discovered = discover_default_input_md()
        if discovered is None:
            raise FileNotFoundError(
                "No input markdown provided and no .md files found in ./output. "
                "Use --input <path-to-cv.md>."
            )
        input_md = discovered.resolve()

    if input_md.suffix.lower() != ".md":
        raise ValueError(f"Input must be a .md file: {input_md}")
    if not input_md.exists():
        raise FileNotFoundError(f"Input markdown not found: {input_md}")

    if args.output:
        output_pdf = Path(args.output).expanduser().resolve()
    else:
        output_pdf = input_md.with_suffix(".pdf")

    if output_pdf.suffix.lower() != ".pdf":
        raise ValueError(f"Output must be a .pdf file: {output_pdf}")

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    return input_md, output_pdf


def parse_args():
    parser = argparse.ArgumentParser(
        description="Render CV markdown to PDF with ATS-friendly layout.",
    )
    parser.add_argument(
        "--input",
        "-i",
        help="Path to input markdown CV file (.md). If omitted, newest ./output/*.md is used.",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Path to output PDF file (.pdf). If omitted, uses input path with .pdf extension.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    input_path, output_path = resolve_paths(args)

    for font_size, line_height in [(10.0, 12.0), (9.8, 11.8), (9.6, 11.6), (9.4, 11.4), (9.2, 11.1), (9.0, 10.9), (8.8, 10.6), (8.6, 10.3), (8.4, 10.1)]:
        pages = render(input_path, output_path, font_size_base=font_size, leading=line_height)
        if pages <= 1:
            break

    print(f"Rendered: {output_path}")
