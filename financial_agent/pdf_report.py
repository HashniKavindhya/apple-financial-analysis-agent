
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader

from financial_agent.config import (
    CATEGORIES,
    REPORT_PATH
)


styles = getSampleStyleSheet()


# =====================================
# 1. SAFE PARAGRAPH
# =====================================

def text_para(text, style="BodyText"):

    return Paragraph(
        escape(str(text)),
        styles[style]
    )


# =====================================
# 2. FINANCIAL TABLE STYLING
# =====================================

def styled_table(rows, widths):

    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(TableStyle([

        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            colors.HexColor("#17365d")
        ),

        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            colors.white
        ),

        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [
                colors.white,
                colors.HexColor("#eef4fb")
            ]
        ),

        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            colors.lightgrey
        ),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("TOPPADDING", (0, 0), (-1, -1), 8),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)

    ]))

    return table


# =====================================
# 3. RESIZE CHART
# =====================================

def pdf_image(buffer, width=480, height=240):

    buffer.seek(0)

    reader = ImageReader(buffer)

    original_w, original_h = reader.getSize()

    scale = min(
        width / original_w,
        height / original_h
    )

    buffer.seek(0)

    return Image(
        buffer,
        width=original_w * scale,
        height=original_h * scale
    )


# =====================================
# 4. PAGE NUMBERS
# =====================================

def page_number(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(colors.grey)

    canvas.drawRightString(
        doc.pagesize[0] - 40,
        25,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# =====================================
# 5. MAIN PDF GENERATOR
# =====================================

def build_combined_report(
    agent_results,
    financial_tables,
    charts,
    output_path=REPORT_PATH
):

    successful_results = [
        r for r in agent_results
        if r.get("report")
        and "calculation" in r
        and "error" not in r["calculation"]
        and r.get("steps_done") == [
            "RETRIEVE",
            "CALCULATE",
            "REPORT"
        ]
    ]

    if not successful_results:

        raise ValueError(
            "No successful financial analysis "
            "results available for export"
        )

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=45
    )

    story = []

    years = sorted(financial_tables)

    # TITLE

    story.append(
        text_para(
            "Apple Financial Analysis Report",
            "Title"
        )
    )

    story.append(
        text_para(
            f"Fiscal years {years[0]} - {years[-1]}"
        )
    )

    story.append(Spacer(1, 15))

    # SUMMARY

    story.append(
        text_para("1. Executive Summary", "Heading2")
    )

    story.append(
        text_para(
            f"This report contains "
            f"{len(successful_results)} successful "
            f"financial analyses based on Apple "
            f"annual financial documents."
        )
    )

    # FINANCIAL TABLE

    story.append(
        text_para("2. Financial Data", "Heading2")
    )

    story.append(
        text_para("All values are in USD millions.")
    )

    rows = [
        ["Category"] + [
            str(y) for y in years
        ]
    ]

    for category in CATEGORIES:

        row = [
            text_para(category)
        ]

        for year in years:

            value = financial_tables[year][
                "values"
            ][category]

            row.append(f"{value:,}")

        rows.append(row)

    widths = [
        200
    ] + [
        300 / len(years)
    ] * len(years)

    story.append(
        styled_table(rows, widths)
    )

    story.append(Spacer(1, 12))

    # QUESTION ANALYSIS

    story.append(
        text_para("3. Financial Analysis", "Heading2")
    )

    for i, result in enumerate(
        successful_results, 1
    ):

        story.append(
            text_para(
                f"Question {i}: {result['question']}",
                "Heading3"
            )
        )

        for line in result["report"].splitlines():

            if line.strip() and not line.startswith(
                "Question:"
            ):

                story.append(text_para(line))

        story.append(Spacer(1, 10))

    # CHARTS

    story.append(
        text_para("4. Financial Charts", "Heading2")
    )

    for chart in charts.values():

        story.append(pdf_image(chart))

        story.append(Spacer(1, 10))

    # SEMANTIC EVIDENCE

    story.append(
        text_para(
            "5. Retrieved Context",
            "Heading2"
        )
    )

    for i, result in enumerate(
        successful_results, 1
    ):

        story.append(
            text_para(
                f"Question {i} - Related Passages",
                "Heading3"
            )
        )

        for hit in result.get("evidence", [])[:2]:

            story.append(
                text_para(
                    f"{hit['source']} | "
                    f"PDF page {hit['page']} | "
                    f"Similarity: {hit['score']:.4f}"
                )
            )

            story.append(
                text_para(hit["text"][:500])
            )

            story.append(Spacer(1, 7))

    # SOURCE DOCUMENTS

    story.append(
        text_para("6. Source Documents", "Heading2")
    )

    for year, table in sorted(
        financial_tables.items()
    ):

        story.append(
            text_para(
                f"{year}: {table['source']} - "
                f"PDF page {table['pdf_page']}; "
                f"{table['section']}"
            )
        )

    # METHODOLOGY

    story.append(
        text_para("7. Methodology", "Heading2")
    )

    story.append(
        text_para(
            "PDF text extraction using PyMuPDF, "
            "semantic retrieval using Sentence "
            "Transformers and FAISS, validated "
            "financial table extraction, deterministic "
            "Python calculations, and LangGraph "
            "workflow orchestration. Retrieved passages "
            "provide related context; calculations "
            "use validated financial tables."
        )
    )

    doc.build(
        story,
        onFirstPage=page_number,
        onLaterPages=page_number
    )

    return output_path
