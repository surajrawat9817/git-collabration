from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output" / "project-report"
ASSET_DIR = ROOT / "tmp" / "pdfs" / "project-report-assets"
DOCX_PATH = OUTPUT_DIR / "Suraj_Rawat_Major_Project_Report.docx"
PDF_TEXT_MAP_PATH = OUTPUT_DIR / "toc_page_map.json"
ARCHITECTURE_IMAGE_PATH = ASSET_DIR / "architecture-overview.png"

BLACK = RGBColor(0, 0, 0)
DARK = RGBColor(31, 41, 55)
SLATE = RGBColor(71, 85, 105)
MUTED = RGBColor(100, 116, 139)
ACCENT = RGBColor(30, 64, 175)
LIGHT_BORDER = "D7DEE8"
HEADER_FILL = "EAF1FF"


TOC_HEADINGS = [
    "1. Introduction",
    "2. Software Requirements Specification",
    "3. SDLC of the Project",
    "4. System Design",
    "5. Coding and Implementation",
    "6. Testing",
    "7. Application and Impact",
    "8. Conclusion and Future Scope",
    "Bibliography",
]


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)


def load_toc_page_map() -> dict[str, int]:
    if not PDF_TEXT_MAP_PATH.exists():
        return {}
    return json.loads(PDF_TEXT_MAP_PATH.read_text(encoding="utf-8"))


def set_run_font(run, *, name: str = "Times New Roman", size: float | None = None, bold: bool | None = None,
                 italic: bool | None = None, color: RGBColor | None = None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margin(cell, **kwargs) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)

    for key, value in kwargs.items():
        node = tc_mar.find(qn(f"w:{key}"))
        if node is None:
            node = OxmlElement(f"w:{key}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"

    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)
    set_run_font(run, size=10, color=MUTED)


def configure_page(section) -> None:
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.header_distance = Inches(0.45)
    section.footer_distance = Inches(0.45)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    heading1 = doc.styles["Heading 1"]
    heading1.font.name = "Times New Roman"
    heading1._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    heading1._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    heading1._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    heading1.font.size = Pt(16)
    heading1.font.bold = True
    heading1.font.color.rgb = ACCENT
    heading1.paragraph_format.space_before = Pt(18)
    heading1.paragraph_format.space_after = Pt(8)
    heading1.paragraph_format.line_spacing = 1.15

    heading2 = doc.styles["Heading 2"]
    heading2.font.name = "Times New Roman"
    heading2._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    heading2._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    heading2._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    heading2.font.size = Pt(14)
    heading2.font.bold = True
    heading2.font.color.rgb = DARK
    heading2.paragraph_format.space_before = Pt(14)
    heading2.paragraph_format.space_after = Pt(6)
    heading2.paragraph_format.line_spacing = 1.15

    heading3 = doc.styles["Heading 3"]
    heading3.font.name = "Times New Roman"
    heading3._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    heading3._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    heading3._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    heading3.font.size = Pt(12)
    heading3.font.bold = True
    heading3.font.color.rgb = SLATE
    heading3.paragraph_format.space_before = Pt(12)
    heading3.paragraph_format.space_after = Pt(4)
    heading3.paragraph_format.line_spacing = 1.15

    for style_name in ("List Bullet", "List Number"):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.3


def add_running_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    left = p.add_run("Git Collaborator Access Manager | Suraj Rawat | Page ")
    set_run_font(left, size=10, color=MUTED)
    add_page_number(p)


def add_centered_line(doc: Document, text: str, *, size: float = 12, bold: bool = False,
                      color: RGBColor = BLACK, after: float = 6, all_caps: bool = False) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    run = p.add_run(text.upper() if all_caps else text)
    set_run_font(run, size=size, bold=bold, color=color)


def add_heading(doc: Document, text: str, level: int) -> None:
    doc.add_heading(text, level=level)


def add_paragraph(doc: Document, text: str, *, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                  italic: bool = False, bold: bool = False, color: RGBColor = BLACK,
                  after: float = 8) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_run_font(run, size=12, italic=italic, bold=bold, color=color)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(item)
        set_run_font(run, size=12)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(item)
        set_run_font(run, size=12)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Table Grid"

    for cell, header, width in zip(table.rows[0].cells, headers, widths):
        cell.width = Inches(width)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margin(cell, top=90, bottom=90, start=120, end=120)
        set_cell_shading(cell, HEADER_FILL)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(header)
        set_run_font(run, size=11, bold=True, color=DARK)

    for row in rows:
        cells = table.add_row().cells
        for idx, (cell, value, width) in enumerate(zip(cells, row, widths)):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margin(cell, top=90, bottom=90, start=120, end=120)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            run = p.add_run(value)
            set_run_font(run, size=10.5, color=BLACK)

    doc.add_paragraph("")


def create_architecture_image(path: Path) -> None:
    img = Image.new("RGB", (1600, 900), "white")
    draw = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 42)
        box_title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 28)
        box_body_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
    except Exception:
        title_font = ImageFont.load_default()
        box_title_font = ImageFont.load_default()
        box_body_font = ImageFont.load_default()

    draw.text((80, 45), "System Architecture Overview", fill=(15, 23, 42), font=title_font)
    draw.text((80, 105), "Git Collaborator Access Manager", fill=(71, 85, 105), font=box_body_font)

    boxes = [
        ((90, 190, 440, 360), "User Interface", "Next.js App Router\nDashboard, repositories,\ncollaborators, employees,\nand access removal screens"),
        ((620, 160, 1010, 390), "Application Services", "Authentication\nSync service\nRepository service\nCollaborator service\nEmployee service\nGovernance and audit"),
        ((1190, 190, 1500, 360), "External GitHub API", "Repository listing\nCollaborator discovery\nPermission checks\nCollaborator removal"),
        ((620, 520, 1010, 760), "PostgreSQL Database", "Employees\nGitHub users\nRepositories\nRepository access\nSync jobs\nRemoval requests\nApproval requests\nAudit logs"),
    ]

    for box in boxes:
        x1, y1, x2, y2 = box[0]
        draw.rounded_rectangle((x1, y1, x2, y2), radius=26, outline=(96, 165, 250), width=4, fill=(243, 248, 255))
        draw.text((x1 + 24, y1 + 20), box[1], fill=(15, 23, 42), font=box_title_font)
        body_y = y1 + 68
        for line in box[2].splitlines():
            draw.text((x1 + 24, body_y), line, fill=(51, 65, 85), font=box_body_font)
            body_y += 34

    arrow_color = (37, 99, 235)
    draw.line((440, 275, 620, 275), fill=arrow_color, width=6)
    draw.polygon([(620, 275), (596, 262), (596, 288)], fill=arrow_color)
    draw.line((1010, 275, 1190, 275), fill=arrow_color, width=6)
    draw.polygon([(1190, 275), (1166, 262), (1166, 288)], fill=arrow_color)
    draw.line((815, 390, 815, 520), fill=arrow_color, width=6)
    draw.polygon([(815, 520), (802, 496), (828, 496)], fill=arrow_color)

    img.save(path)


def add_figure(doc: Document, image_path: Path, caption: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(6.1))
    caption_p = doc.add_paragraph()
    caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_p.paragraph_format.space_after = Pt(8)
    caption_run = caption_p.add_run(caption)
    set_run_font(caption_run, size=11, italic=True, color=SLATE)


def add_cover_page(doc: Document) -> None:
    add_centered_line(doc, "Centre for Distance & Online Education", size=15, bold=True, color=ACCENT, after=8)
    add_centered_line(doc, "Chandigarh University", size=20, bold=True, color=DARK, after=24)
    add_centered_line(doc, "MAJOR PROJECT REPORT", size=24, bold=True, color=BLACK, after=8)
    add_centered_line(doc, "Subject Code: 23ONMCR-753", size=14, bold=True, color=SLATE, after=26)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(22)

    add_centered_line(doc, "Git Collaborator Access Manager", size=22, bold=True, color=ACCENT, after=10)
    add_centered_line(
        doc,
        "A web-based repository visibility, employee mapping, and secure GitHub access removal platform",
        size=13,
        color=DARK,
        after=30,
    )

    details = [
        "Submitted in partial fulfillment of the requirements for the degree of",
        "Master of Computer Applications",
        "",
        "Submitted By",
        "Suraj Rawat",
        "",
        "Session: 2025-2026",
    ]
    for line in details:
        add_centered_line(
            doc,
            line,
            size=15 if line == "Suraj Rawat" else 12,
            bold=line in {"Submitted By", "Suraj Rawat"},
            color=BLACK if line == "Suraj Rawat" else DARK,
            after=8 if line else 10,
        )

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.paragraph_format.space_before = Pt(26)
    info.paragraph_format.space_after = Pt(8)
    run = info.add_run("Project Area: Software Engineering, Database Management Systems, and Access Governance")
    set_run_font(run, size=12, italic=True, color=SLATE)

    doc.add_page_break()


def add_certificate_page(doc: Document) -> None:
    add_heading(doc, "Certificate", 0)
    add_paragraph(
        doc,
        "This is to certify that the major project report entitled \"Git Collaborator Access Manager\" submitted by "
        "Suraj Rawat in partial fulfillment of the requirements for the degree of Master of Computer Applications "
        "is a bona fide record of work carried out during the academic session 2025-2026. The work embodied in this "
        "report is original and has been completed under appropriate academic guidance.",
    )
    add_paragraph(
        doc,
        "To the best of our knowledge, the report has not been submitted earlier, either in part or in full, for the "
        "award of any other degree or diploma. The candidate has satisfactorily completed the work related to analysis, "
        "design, implementation, documentation, and proposed testing of the project.",
    )
    add_paragraph(doc, "", after=20)
    add_paragraph(doc, "Project Guide: ________________________________", align=WD_ALIGN_PARAGRAPH.LEFT, after=18)
    add_paragraph(doc, "Internal Examiner: ____________________________", align=WD_ALIGN_PARAGRAPH.LEFT, after=18)
    add_paragraph(doc, "Date: _____________________", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
    doc.add_page_break()


def add_declaration_page(doc: Document) -> None:
    add_heading(doc, "Declaration", 0)
    add_paragraph(
        doc,
        "I, Suraj Rawat, hereby declare that the project report titled \"Git Collaborator Access Manager\" is my own "
        "work prepared for the course Major Project (23ONMCR-753). The matter presented in this report has been "
        "developed from the project source code and related technical documentation available for this application.",
    )
    add_paragraph(
        doc,
        "I further declare that this report has not been copied from any other student's work and has not been "
        "submitted previously for any academic award. Wherever the ideas, standards, or documentation of other authors "
        "or organizations have been used, proper acknowledgement has been made in the bibliography section.",
    )
    add_paragraph(doc, "", after=20)
    add_paragraph(doc, "Signature of Student: _________________________", align=WD_ALIGN_PARAGRAPH.LEFT, after=18)
    add_paragraph(doc, "Name: Suraj Rawat", align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
    add_paragraph(doc, "Date: _____________________", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
    doc.add_page_break()


def add_acknowledgement_page(doc: Document) -> None:
    add_heading(doc, "Acknowledgement", 0)
    add_paragraph(
        doc,
        "I express my sincere gratitude to the faculty and academic support team of Chandigarh University, Centre for "
        "Distance & Online Education, for providing the opportunity to carry out this major project and document it in "
        "a structured manner. Their academic framework and project guidelines helped shape this report into a practical "
        "industry-oriented case study.",
    )
    add_paragraph(
        doc,
        "I also acknowledge the open-source communities behind Next.js, React, Prisma, PostgreSQL, TypeScript, and "
        "Tailwind CSS, whose tools and documentation make it possible to build reliable full-stack applications quickly. "
        "The GitHub REST API ecosystem further enabled the design of a repository access governance workflow that is "
        "relevant to real organizational needs.",
    )
    add_paragraph(
        doc,
        "Finally, I thank my family, mentors, and well-wishers for their motivation and support throughout the project "
        "development and report preparation process.",
    )
    doc.add_page_break()


def add_abstract_page(doc: Document) -> None:
    add_heading(doc, "Abstract", 0)
    add_paragraph(
        doc,
        "Git Collaborator Access Manager is a web-based administrative platform designed to improve visibility and control "
        "over repository access in organizations that rely on GitHub for software delivery. The project addresses a common "
        "operational problem: repository permissions are frequently managed across multiple projects, but employee identity, "
        "ownership, and offboarding actions are often tracked manually. This creates risk during employee transitions, "
        "especially when teams need a dependable way to identify which GitHub accounts still have access to which repositories.",
    )
    add_paragraph(
        doc,
        "The proposed system centralizes repository and collaborator data by synchronizing it from GitHub, storing a local "
        "snapshot in PostgreSQL, and providing administrative workflows for employee record creation, GitHub-to-employee "
        "mapping, collaborator discovery, governance approval, and access removal. The application is implemented using "
        "Next.js, TypeScript, Prisma ORM, PostgreSQL, and Tailwind CSS. It follows a service-oriented structure in which "
        "dashboard, repository, employee, sync, governance, audit, and offboarding modules each handle a defined set of tasks.",
    )
    add_paragraph(
        doc,
        "This report presents the objectives, requirements, SDLC approach, design decisions, implementation strategy, "
        "testing plan, and application scope of the project. The result is a practical software engineering solution that "
        "can support repository governance, compliance, and secure offboarding in modern development teams.",
    )
    doc.add_page_break()


def add_toc_page(doc: Document, toc_page_map: dict[str, int]) -> None:
    add_heading(doc, "Table of Contents", 0)
    front_matter_entries = [
        ("Certificate", 2),
        ("Declaration", 3),
        ("Acknowledgement", 4),
        ("Abstract", 5),
    ]
    for label, page in front_matter_entries:
        add_paragraph(doc, f"{label}" + "." * max(4, 70 - len(label)) + f"{page}", align=WD_ALIGN_PARAGRAPH.LEFT, after=4)

    main_entries = [
        "1. Introduction",
        "2. Software Requirements Specification",
        "3. SDLC of the Project",
        "4. System Design",
        "5. Coding and Implementation",
        "6. Testing",
        "7. Application and Impact",
        "8. Conclusion and Future Scope",
        "Bibliography",
    ]
    for label in main_entries:
        page = toc_page_map.get(label, "")
        dots = "." * max(4, 78 - len(label))
        add_paragraph(doc, f"{label}{dots}{page}", align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
    doc.add_page_break()


def add_introduction_section(doc: Document) -> None:
    add_heading(doc, "1. Introduction", 1)
    add_paragraph(
        doc,
        "Software teams increasingly manage dozens or even hundreds of repositories across internal products, client work, "
        "automation scripts, and infrastructure code. In such environments, GitHub repository access becomes both a productivity "
        "enabler and a security responsibility. When organizations rely on spreadsheets or ad hoc communication to identify which "
        "employee or contractor has access to which repository, it becomes difficult to monitor exposure, audit historical changes, "
        "and perform secure offboarding.",
    )
    add_heading(doc, "1.1 Background", 2)
    add_paragraph(
        doc,
        "The Git Collaborator Access Manager project is designed to bridge the gap between source-code hosting and internal employee "
        "governance. The core idea is to treat GitHub as the operational source of truth for repository access while maintaining a "
        "local, queryable view of repositories, collaborators, employee mappings, approvals, and audit history. This allows administrators "
        "to answer business-critical questions quickly: Which repositories does a person touch? Which GitHub account belongs to which employee? "
        "Has a bulk access-removal request been approved? What was changed, and when?",
    )
    add_heading(doc, "1.2 Problem Statement", 2)
    add_paragraph(
        doc,
        "The problem addressed by this project is the absence of a simple, organization-friendly tool for repository visibility and "
        "access governance. Existing repository hosting platforms provide API endpoints for access management, but many teams still need "
        "an application-level workflow that connects technical identity, internal employee records, approval controls, and offboarding actions. "
        "Without such a system, stale permissions may remain active, access reviews become time-consuming, and compliance evidence is hard to assemble.",
    )
    add_heading(doc, "1.3 Objectives", 2)
    add_bullets(
        doc,
        [
            "To build a centralized dashboard for viewing repository, collaborator, mapping, and sync status information.",
            "To synchronize repositories and collaborators from GitHub into a local PostgreSQL database.",
            "To provide employee record management and GitHub user mapping capabilities in a single interface.",
            "To enable safe single-user and bulk offboarding workflows with approval support.",
            "To maintain audit-ready records for important administrative events such as sync, approval, and access removal.",
        ],
    )
    add_heading(doc, "1.4 Scope of the Project", 2)
    add_paragraph(
        doc,
        "The current project scope focuses on organizational repository visibility and collaborator governance. It includes authentication, "
        "dashboard reporting, repository search, collaborator search, employee directory management, GitHub user mapping, manual sync, "
        "single offboarding jobs, bulk offboarding with approval, removal request tracking, and audit logging. The project does not attempt "
        "to replace GitHub itself; rather, it operates as an administrative control layer on top of the GitHub REST API.",
    )
    add_heading(doc, "1.5 Broad Area of Application", 2)
    add_bullets(
        doc,
        [
            "Software engineering organizations that manage shared GitHub repositories.",
            "IT governance and compliance teams responsible for access reviews.",
            "DevOps and platform teams handling onboarding and offboarding workflows.",
            "Educational or research labs that maintain multiple collaborative codebases.",
        ],
    )


def add_srs_section(doc: Document) -> None:
    add_heading(doc, "2. Software Requirements Specification", 1)
    add_heading(doc, "2.1 Hardware Requirements", 2)
    add_table(
        doc,
        ["Component", "Requirement"],
        [
            ["Processor", "Intel/AMD multi-core processor; Pentium-IV or above as the academic minimum"],
            ["RAM", "2 GB minimum; 8 GB recommended for smooth local development"],
            ["Storage", "40 GB hard disk/SSD or above"],
            ["Network", "Stable internet connection for GitHub API communication"],
            ["Display", "Standard monitor with browser support for responsive UI testing"],
        ],
        [2.0, 4.2],
    )
    add_heading(doc, "2.2 Software Requirements", 2)
    add_table(
        doc,
        ["Layer", "Tools / Technologies Used"],
        [
            ["Frontend", "Next.js App Router, React 19, Tailwind CSS"],
            ["Backend", "Next.js server routes and service modules written in TypeScript"],
            ["Database", "PostgreSQL with Prisma ORM"],
            ["Version Control / API", "GitHub REST API using a personal access token"],
            ["Development Tools", "Node.js, npm, Prisma CLI, Docker Compose"],
            ["Operating System", "Windows, Linux, or macOS"],
        ],
        [1.8, 4.4],
    )
    add_heading(doc, "2.3 Functional Requirements", 2)
    add_table(
        doc,
        ["ID", "Requirement Description"],
        [
            ["FR1", "The system shall authenticate administrators before permitting access to protected routes."],
            ["FR2", "The system shall fetch repositories from GitHub and store them locally."],
            ["FR3", "The system shall fetch collaborators and their permissions for each repository."],
            ["FR4", "The system shall allow employee records to be created, updated, and searched."],
            ["FR5", "The system shall map synced GitHub users to employee records."],
            ["FR6", "The system shall support single-employee access removal workflows."],
            ["FR7", "The system shall support bulk offboarding through approval-gated execution."],
            ["FR8", "The system shall persist audit events and workflow history for administrative traceability."],
        ],
        [0.8, 5.4],
    )
    add_heading(doc, "2.4 Non-Functional Requirements", 2)
    add_table(
        doc,
        ["Category", "Requirement"],
        [
            ["Security", "Protected routes, signed session cookies, and controlled administrative actions"],
            ["Reliability", "Graceful handling of interrupted sync jobs and unavailable database states"],
            ["Usability", "Clean dashboard-style UI with forms, filters, and descriptive statuses"],
            ["Performance", "Efficient local querying using indexed tables and batched sync processing"],
            ["Maintainability", "Modular services, typed models, and clearly separated route/service concerns"],
            ["Scalability", "Supports growing repository counts through paginated GitHub API collection and normalized storage"],
        ],
        [1.3, 4.9],
    )
    add_heading(doc, "2.5 User Roles", 2)
    add_paragraph(
        doc,
        "The present implementation is centered on an administrative user role. An authenticated administrator can trigger sync, create employee "
        "records, manage mappings, initiate access removal workflows, and review approval or audit information. The architecture also leaves room "
        "for future expansion to viewer or auditor roles if the application needs role-based read-only access in later versions.",
    )


def add_sdlc_section(doc: Document) -> None:
    add_heading(doc, "3. SDLC of the Project", 1)
    add_paragraph(
        doc,
        "The development of this project follows an incremental software development life cycle with practical agile characteristics. The system was "
        "not treated as a one-time static submission; instead, it was approached as a working administrative platform whose modules can be added and "
        "validated in stages. This choice is suitable because repository visibility, mapping, sync, and offboarding are naturally separable workflows.",
    )
    add_heading(doc, "3.1 Phase 1: Identification and Feasibility", 2)
    add_bullets(
        doc,
        [
            "Identified repository access visibility and employee offboarding as the central business problem.",
            "Selected a web application architecture because the workflow is administrative and form-driven.",
            "Confirmed that GitHub REST APIs provide the required data for repositories, collaborators, permissions, and collaborator removal.",
            "Chose PostgreSQL to maintain normalized records of employees, GitHub users, repository access, sync jobs, approvals, and audits.",
        ],
    )
    add_heading(doc, "3.2 Phase 2: Analysis and Planning", 2)
    add_paragraph(
        doc,
        "During analysis, the project was divided into several modules: authentication, dashboard analytics, repository synchronization, collaborator "
        "search, employee management, mapping, governance approvals, offboarding execution, and audit logging. This planning stage established a clear "
        "dependency order in which data synchronization must happen before mapping, and mapping must happen before offboarding workflows provide full value.",
    )
    add_heading(doc, "3.3 Phase 3: Design", 2)
    add_paragraph(
        doc,
        "The design phase produced a service-oriented full-stack structure. The application uses Next.js pages and API routes for the presentation and "
        "controller layers, Prisma models for persistence, and dedicated service modules for business rules. This separation reduces coupling and makes "
        "each workflow easier to reason about and test independently.",
    )
    add_heading(doc, "3.4 Phase 4: Implementation", 2)
    add_numbered(
        doc,
        [
            "Implemented authentication using signed session cookies and middleware-based route protection.",
            "Implemented dashboard metrics and repository/collaborator discovery screens.",
            "Implemented GitHub sync and local snapshot creation using Prisma transactions.",
            "Implemented employee forms, search, and GitHub-to-employee mapping.",
            "Implemented offboarding jobs, approval requests, removal requests, and audit events.",
        ],
    )
    add_heading(doc, "3.5 Phase 5: Testing and Review", 2)
    add_paragraph(
        doc,
        "Testing for this project focuses on workflow correctness, data consistency, and safe administrative behavior. The testing chapter of this report "
        "documents the important scenarios required to verify that sync, mapping, approval, and access-removal logic are operating as designed.",
    )


def add_design_section(doc: Document) -> None:
    add_heading(doc, "4. System Design", 1)
    add_heading(doc, "4.1 Architectural Overview", 2)
    add_paragraph(
        doc,
        "The system follows a three-part architecture: a web presentation layer built with Next.js and React, a business logic layer implemented through "
        "typed TypeScript services, and a persistence layer backed by PostgreSQL through Prisma ORM. GitHub acts as the external system of record for "
        "repository and collaborator access, while the local database acts as the internal operational store for search, mapping, governance, and audit needs.",
    )
    create_architecture_image(ARCHITECTURE_IMAGE_PATH)
    add_figure(doc, ARCHITECTURE_IMAGE_PATH, "Figure 1. High-level system architecture of the Git Collaborator Access Manager")
    add_heading(doc, "4.2 Module Design", 2)
    add_table(
        doc,
        ["Module", "Purpose"],
        [
            ["Authentication", "Signs and verifies session tokens and protects routes with middleware"],
            ["Dashboard", "Shows repository, collaborator, mapped-user, and sync-job metrics"],
            ["Repository Management", "Lists repositories, applies search and visibility filtering, and exposes access details"],
            ["Collaborator Management", "Searches GitHub users and displays their associated repositories"],
            ["Employee Management", "Creates employee records and stores organization-facing metadata"],
            ["Mapping", "Links synced GitHub usernames with employees for governance workflows"],
            ["Sync", "Fetches repositories and collaborators from GitHub and persists them locally"],
            ["Offboarding", "Creates and executes removal jobs and tracks request status"],
            ["Governance and Audit", "Maintains approval requests and event history"],
        ],
        [1.8, 4.4],
    )
    add_heading(doc, "4.3 Database Design", 2)
    add_paragraph(
        doc,
        "The database design is normalized around the idea that one employee may own or be associated with multiple GitHub users, and each GitHub user may "
        "have access to multiple repositories. Additional workflow entities capture sync operations, approval requests, bulk offboarding batches, job items, "
        "and audit events. This structure ensures that operational history is not lost when access changes over time.",
    )
    add_table(
        doc,
        ["Entity", "Role in the System"],
        [
            ["Employee", "Stores employee identity, department, notes, and active status"],
            ["GithubUser", "Represents a synced GitHub identity and optional employee mapping"],
            ["Repository", "Stores GitHub repository metadata and last sync state"],
            ["RepositoryAccess", "Captures the relationship between a GitHub user and repository permission"],
            ["SyncJob / SyncJobDetail", "Tracks manual synchronization progress and per-repository outcomes"],
            ["RemovalRequest", "Stores pending, executing, executed, or failed access-removal items"],
            ["OffboardingJob / Item", "Organizes single-employee offboarding execution and result tracking"],
            ["ApprovalRequest", "Represents governance approval for controlled workflows"],
            ["BulkOffboardingBatch / Item", "Coordinates multi-employee offboarding with approval linkage"],
            ["AuditLog", "Persists important administrative events and actor details"],
        ],
        [2.1, 4.1],
    )
    add_heading(doc, "4.4 Core Workflow Design", 2)
    add_numbered(
        doc,
        [
            "Administrator logs in using configured credentials.",
            "Dashboard loads current local statistics from PostgreSQL.",
            "Manual sync fetches repositories and collaborators from GitHub.",
            "Repository and collaborator data are saved in normalized database tables.",
            "GitHub users are mapped to employees once organizational ownership is known.",
            "Single or bulk offboarding workflows generate removal requests.",
            "Bulk offboarding waits for governance approval before execution.",
            "Successful removal deletes repository access locally and records audit history.",
        ],
    )


def add_implementation_section(doc: Document) -> None:
    add_heading(doc, "5. Coding and Implementation", 1)
    add_heading(doc, "5.1 Technology Stack and Rationale", 2)
    add_paragraph(
        doc,
        "The implementation uses Next.js because it combines server-rendered routes, API endpoints, and modern React UI patterns within a single application. "
        "TypeScript improves reliability through typed service contracts and Prisma-generated database models. Prisma simplifies schema-driven persistence, while "
        "PostgreSQL offers dependable relational storage for access governance data. Tailwind CSS provides a fast way to build a consistent administrative interface.",
    )
    add_heading(doc, "5.2 Authentication and Session Handling", 2)
    add_paragraph(
        doc,
        "Authentication is implemented using environment-configured administrator credentials and signed session cookies. The application uses an HMAC-based session "
        "token format, route middleware to block unauthenticated access, and login/logout API endpoints to control session lifecycle. This is a lightweight design "
        "that matches the current single-admin workflow while remaining easy to upgrade later.",
    )
    add_heading(doc, "5.3 Synchronization Logic", 2)
    add_paragraph(
        doc,
        "The sync service is one of the most important modules in the project. It prevents overlapping sync jobs, records job lifecycle events, fetches repositories "
        "page by page from GitHub, fetches collaborators and collaborator permissions for each repository, then upserts repositories and GitHub users into local storage. "
        "Repository access rows are refreshed on each sync so the local view stays aligned with GitHub. Repositories no longer returned by GitHub are marked inactive rather "
        "than deleted, preserving historical references.",
    )
    add_heading(doc, "5.4 Employee and Mapping Workflows", 2)
    add_paragraph(
        doc,
        "Employee records are maintained locally and searched through the application interface. A mapping workflow then associates a synced GitHub username with an employee "
        "record. This step is operationally important because GitHub usernames alone are often insufficient for internal compliance and offboarding tasks. Mapping creates the "
        "bridge between technical identity and organizational identity.",
    )
    add_heading(doc, "5.5 Offboarding and Governance Workflows", 2)
    add_paragraph(
        doc,
        "Offboarding is implemented through two complementary paths. A single offboarding job can immediately prepare removal requests for one employee by discovering all "
        "repository access associated with that employee's mapped GitHub accounts. Bulk offboarding creates a batch and links it to an approval request. Once approved, the "
        "system executes collaborator removal using the GitHub API and updates request, job, and audit records accordingly. The workflow includes handling for already-removed "
        "GitHub collaborators so that local data can still be cleaned up safely.",
    )
    add_heading(doc, "5.6 Auditability and Operational Safety", 2)
    add_paragraph(
        doc,
        "Audit logging is used throughout major state transitions such as sync start/completion, approval creation, approval decisions, offboarding job creation, and offboarding "
        "execution. The application also contains a recovery routine that marks previously running sync jobs as failed if the application restarts unexpectedly, preventing indefinite "
        'RUNNING states. These design choices improve operational clarity and administrative trust in the system.',
    )


def add_testing_section(doc: Document) -> None:
    add_heading(doc, "6. Testing", 1)
    add_paragraph(
        doc,
        "Testing for the project is centered on workflow correctness, error handling, and data consistency. Because the system performs administrative actions with external effects, "
        "the most important quality criteria are not only visual correctness but also safe execution order, accurate state transitions, and traceable audit behavior.",
    )
    add_heading(doc, "6.1 Testing Strategy", 2)
    add_bullets(
        doc,
        [
            "Validate authentication and route protection behavior.",
            "Validate GitHub sync and local snapshot creation.",
            "Validate employee creation and GitHub-user mapping.",
            "Validate offboarding request creation and approval flow.",
            "Validate data cleanup and audit logging after access removal.",
            "Validate empty-state and failure-state handling when dependencies are unavailable.",
        ],
    )
    add_heading(doc, "6.2 Representative Test Cases", 2)
    add_table(
        doc,
        ["Test ID", "Scenario", "Expected Result", "Status"],
        [
            ["TC-01", "Login with valid admin credentials", "Protected routes become accessible and session cookie is issued", "Covered in current implementation"],
            ["TC-02", "Run repository sync", "Repositories, collaborators, and permissions are stored locally with job tracking", "Covered in current implementation"],
            ["TC-03", "Search repositories by keyword and visibility", "Matching repositories are listed in sorted order", "Covered in current implementation"],
            ["TC-04", "Create employee and map GitHub user", "Employee is saved and GitHub account can be associated", "Covered in current implementation"],
            ["TC-05", "Create single offboarding job", "Removal requests and job items are created for the employee's repositories", "Covered in current implementation"],
            ["TC-06", "Create bulk offboarding batch", "Approval request is generated and batch remains pending approval", "Covered in current implementation"],
            ["TC-07", "Approve bulk offboarding request", "Batch is approved and removal execution begins automatically", "Covered in current implementation"],
            ["TC-08", "Review audit logs after key events", "Administrative actions are recorded with actor and detail metadata", "Covered in current implementation"],
        ],
        [0.9, 2.0, 2.6, 1.0],
    )
    add_heading(doc, "6.3 Testing Limitations and Validation Notes", 2)
    add_paragraph(
        doc,
        "A full end-to-end live validation requires a configured PostgreSQL instance, valid GitHub personal access token, and an environment in which the Next.js build toolchain can "
        "resolve its runtime compiler dependencies. The current codebase and report are therefore best interpreted as a technically grounded implementation and review document, with final "
        "viva or deployment testing to be performed in a fully provisioned environment.",
    )


def add_application_section(doc: Document) -> None:
    add_heading(doc, "7. Application and Impact", 1)
    add_paragraph(
        doc,
        "The practical value of this project lies in its ability to translate low-level repository access information into business-ready administrative workflows. By associating technical "
        "accounts with employees and capturing governance checkpoints, the application supports better operational discipline in software teams.",
    )
    add_heading(doc, "7.1 Real-World Applications", 2)
    add_bullets(
        doc,
        [
            "Internal platform teams can track who has access to which code repositories.",
            "Security and compliance teams can support periodic access review exercises.",
            "HR and IT coordination teams can use it during employee exit or role-change processes.",
            "Organizations with contractor-heavy development models can maintain a cleaner repository access inventory.",
        ],
    )
    add_heading(doc, "7.2 Advantages of the Proposed System", 2)
    add_bullets(
        doc,
        [
            "Reduces manual effort involved in repository access discovery.",
            "Creates a reliable bridge between GitHub identities and employee records.",
            "Improves offboarding safety by organizing access removal into explicit jobs and approvals.",
            "Preserves historical traceability through sync records, removal requests, and audit logs.",
            "Supports future extension into broader governance, analytics, or role-based controls.",
        ],
    )
    add_heading(doc, "7.3 Limitations", 2)
    add_bullets(
        doc,
        [
            "The current system is oriented around administrator-driven workflows rather than self-service access management.",
            "Authentication presently uses configured credentials rather than a full enterprise identity provider.",
            "A live environment is required to fully validate GitHub API interaction and removal execution.",
        ],
    )


def add_conclusion_section(doc: Document) -> None:
    add_heading(doc, "8. Conclusion and Future Scope", 1)
    add_paragraph(
        doc,
        "Git Collaborator Access Manager demonstrates how a focused full-stack application can solve a meaningful real-world governance problem using modern web technologies. The project "
        "successfully combines repository discovery, collaborator visibility, employee mapping, approval handling, offboarding workflows, and audit logging into a coherent administrative system. "
        "Its design aligns well with the objective of a major MCA project because it requires requirement analysis, data modeling, service design, API integration, workflow implementation, and "
        "structured documentation.",
    )
    add_paragraph(
        doc,
        "In its present form, the project is a strong foundation for organizational repository access control. Future scope may include role-based access control, SSO integration, scheduled sync, "
        "notification delivery, richer analytics, downloadable compliance reports, repository grouping by business unit, and support for additional source-code platforms. With these extensions, the "
        "system can evolve from a departmental project into a broader access governance product.",
    )


def add_bibliography(doc: Document) -> None:
    add_heading(doc, "Bibliography", 1)
    references = [
        "GitHub. (n.d.). REST API documentation. GitHub Docs.",
        "Next.js. (n.d.). Next.js documentation. Vercel.",
        "Prisma ORM. (n.d.). Prisma documentation. Prisma.",
        "PostgreSQL Global Development Group. (n.d.). PostgreSQL documentation.",
        "React. (n.d.). React documentation. Meta.",
        "Tailwind Labs. (n.d.). Tailwind CSS documentation.",
        "Microsoft. (n.d.). TypeScript documentation.",
        "Project source files: README.md, Prisma schema, application services, routes, and UI components used in the Git Collaborator Access Manager codebase.",
    ]
    for reference in references:
        add_paragraph(doc, reference, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)


def build_report(toc_page_map: dict[str, int]) -> None:
    ensure_dirs()
    doc = Document()

    for section in doc.sections:
        configure_page(section)
        add_running_footer(section)

    configure_styles(doc)

    add_cover_page(doc)
    add_certificate_page(doc)
    add_declaration_page(doc)
    add_acknowledgement_page(doc)
    add_abstract_page(doc)
    add_toc_page(doc, toc_page_map)
    add_introduction_section(doc)
    add_srs_section(doc)
    add_sdlc_section(doc)
    add_design_section(doc)
    add_implementation_section(doc)
    add_testing_section(doc)
    add_application_section(doc)
    add_conclusion_section(doc)
    add_bibliography(doc)

    doc.save(DOCX_PATH)


if __name__ == "__main__":
    build_report(load_toc_page_map())
