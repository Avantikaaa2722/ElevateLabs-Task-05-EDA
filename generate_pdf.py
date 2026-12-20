
from pathlib import Path
import re
import html

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image,
    PageBreak, KeepTogether
)

# Project folders
BASE_DIR = Path(__file__).resolve().parent
REPORT_DIR = BASE_DIR / "reports"
SCREENSHOT_DIR = BASE_DIR / "screenshots"

markdown_file = REPORT_DIR / "EDA_Report.md"
pdf_file = REPORT_DIR / "EDA_Report.pdf"

# PDF setup
doc = SimpleDocTemplate(
    str(pdf_file),
    pagesize=A4,
    rightMargin=0.65 * inch,
    leftMargin=0.65 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.65 * inch
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "ReportTitle",
    parent=styles["Title"],
    alignment=TA_CENTER,
    textColor=colors.darkblue,
    spaceAfter=18
)

heading_style = ParagraphStyle(
    "ReportHeading",
    parent=styles["Heading2"],
    textColor=colors.darkblue,
    spaceBefore=12,
    spaceAfter=7
)

body_style = ParagraphStyle(
    "ReportBody",
    parent=styles["BodyText"],
    leading=15,
    spaceAfter=8
)

story = []

# Read the Markdown report
content = markdown_file.read_text(encoding="utf-8")
lines = content.splitlines()

def format_text(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.*?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.*?)`", r"<font name='Courier'>\1</font>", text)
    return text

# Add written report content
for line in lines:
    line = line.strip()

    if not line:
        story.append(Spacer(1, 5))

    elif line.startswith("# "):
        story.append(Paragraph(format_text(line[2:]), title_style))

    elif line.startswith("## ") or line.startswith("### "):
        heading = line.lstrip("#").strip()
        story.append(Paragraph(format_text(heading), heading_style))

    elif line.startswith("- ") or line.startswith("* "):
        story.append(
            Paragraph("&#8226; " + format_text(line[2:]), body_style)
        )

    elif re.match(r"^\d+\.\s", line):
        item = re.sub(r"^\d+\.\s", "", line)
        story.append(Paragraph(format_text(line), body_style))

    else:
        story.append(Paragraph(format_text(line), body_style))

# Add chart section
story.append(PageBreak())
story.append(Paragraph("Visual Analysis – Charts", title_style))
story.append(Spacer(1, 10))

charts = [
    ("01_histograms.png", "1. Distribution of Numerical Features"),
    ("02_boxplot.png", "2. Boxplot of Student Performance Features"),
    ("03_scatterplot.png", "3. Weekly Study Time and GPA"),
    ("04_correlation_heatmap.png", "4. Correlation Heatmap"),
    ("05_pairplot.png", "5. Pairplot of Student Performance"),
    ("06_tutoring_gpa.png", "6. Average GPA Based on Tutoring"),
    ("07_absence_gpa.png", "7. Average GPA by Absence Group"),
]

max_width = 6.7 * inch
max_height = 4.0 * inch

for filename, caption in charts:
    image_path = SCREENSHOT_DIR / filename

    if not image_path.exists():
        print(f"Warning: Missing chart: {filename}")
        continue

    chart = Image(str(image_path))
    scale = min(
        max_width / chart.imageWidth,
        max_height / chart.imageHeight
    )
    chart.drawWidth = chart.imageWidth * scale
    chart.drawHeight = chart.imageHeight * scale

    story.append(
        KeepTogether([
            Paragraph(caption, heading_style),
            chart,
            Spacer(1, 15)
        ])
    )

# Generate PDF
doc.build(story)

print("PDF report generated successfully!")
print(f"Saved at: {pdf_file}")
