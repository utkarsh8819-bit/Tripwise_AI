import re

from fpdf import FPDF


def _clean(line: str) -> str:
    """Make text safe for the built-in PDF font."""
    line = line.replace("₹", "Rs. ")
    for old, new in {"–": "-", "—": "-", "’": "'", "‘": "'",
                     "“": '"', "”": '"', "•": "-", "→": "->", "…": "..."}.items():
        line = line.replace(old, new)
    # remove single *italic* markers and heading #, keep **bold**
    line = re.sub(r"(?<!\*)\*(?!\*)", "", line)
    line = re.sub(r"^\s*#+\s*", "", line)
    line = line.replace("__", "").replace("--", "-")
    # anything the font cannot show becomes "?"
    return line.encode("latin-1", "replace").decode("latin-1")


def itinerary_to_pdf(itinerary: str, destination: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 10, _clean(f"TripWise AI: {destination}"),
                   new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    for raw in itinerary.splitlines():
        line = _clean(raw.rstrip())

        if not line.strip():
            pdf.ln(3)
            continue

        plain = line.replace("*", "").strip()
        is_heading = (
            plain.startswith(("DAY ", "TRIP OVERVIEW", "BUDGET GUIDE", "TRAVEL TIPS"))
        )

        if is_heading:
            # don't leave a heading alone at the bottom of a page
            if pdf.will_page_break(30):
                pdf.add_page()
            pdf.set_font("Helvetica", "B", 13)
            line = plain
        else:
            pdf.set_font("Helvetica", "", 11)

        pdf.multi_cell(0, 6, line, markdown=True,
                       new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())