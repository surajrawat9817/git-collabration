from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Image,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageTemplate,
    Frame,
)
from reportlab.platypus.tableofcontents import TableOfContents

from generate_major_project_report import ARCHITECTURE_IMAGE_PATH, OUTPUT_DIR, create_architecture_image


PDF_PATH = OUTPUT_DIR / "Suraj_Rawat_Major_Project_Report.pdf"


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal")
        self.addPageTemplates([PageTemplate(id="report", frames=[frame], onPage=self._draw_footer)])

    def _draw_footer(self, canvas, doc):
        if canvas.getPageNumber() == 1:
            return
        canvas.saveState()
        canvas.setFont("Times-Roman", 10)
        canvas.setFillColor(colors.HexColor("#64748B"))
        footer = f"Git Collaborator Access Manager | Suraj Rawat | Page {canvas.getPageNumber()}"
        canvas.drawCentredString(doc.pagesize[0] / 2, 0.55 * inch, footer)
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = flowable.style.name
            text = flowable.getPlainText()
            if style_name == "CustomHeading1":
                key = f"h1-{text}"
                self.canv.bookmarkPage(key)
                self.notify("TOCEntry", (0, text, self.page, key))
            elif style_name == "CustomHeading2":
                key = f"h2-{text}"
                self.canv.bookmarkPage(key)
                self.notify("TOCEntry", (1, text, self.page, key))


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontName="Times-Roman",
            fontSize=12,
            leading=21,
            alignment=TA_JUSTIFY,
            textColor=colors.black,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverTop",
            parent=styles["Title"],
            fontName="Times-Bold",
            fontSize=15,
            leading=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1E40AF"),
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=styles["Title"],
            fontName="Times-Bold",
            fontSize=24,
            leading=30,
            alignment=TA_CENTER,
            textColor=colors.black,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverProject",
            parent=styles["Title"],
            fontName="Times-Bold",
            fontSize=22,
            leading=28,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1E40AF"),
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CustomHeading1",
            parent=styles["Heading1"],
            fontName="Times-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#1E40AF"),
            spaceBefore=18,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CustomHeading2",
            parent=styles["Heading2"],
            fontName="Times-Bold",
            fontSize=14,
            leading=18,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#1F2937"),
            spaceBefore=14,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionTitle",
            parent=styles["Heading1"],
            fontName="Times-Bold",
            fontSize=18,
            leading=22,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#1E40AF"),
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CenterBody",
            parent=styles["BodyText"],
            fontName="Times-Roman",
            fontSize=12,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TOCHeading",
            parent=styles["Heading1"],
            fontName="Times-Bold",
            fontSize=18,
            leading=22,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#1E40AF"),
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Caption",
            parent=styles["Italic"],
            fontName="Times-Italic",
            fontSize=11,
            leading=14,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#475569"),
            spaceAfter=10,
        )
    )
    return styles


def p(text: str, style):
    return Paragraph(text, style)


def make_table(headers, rows, col_widths):
    header_style = ParagraphStyle(
        name="TableHeader",
        fontName="Times-Bold",
        fontSize=10.5,
        leading=12,
        textColor=colors.HexColor("#1F2937"),
        alignment=TA_LEFT,
    )
    cell_style = ParagraphStyle(
        name="TableCell",
        fontName="Times-Roman",
        fontSize=10,
        leading=12,
        textColor=colors.black,
        alignment=TA_LEFT,
    )

    data = [[Paragraph(str(item), header_style) for item in headers]]
    for row in rows:
        data.append([Paragraph(str(item), cell_style) for item in row])

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF1FF")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#D7DEE8")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def bullet_list(items, style):
    output = []
    for item in items:
        output.append(Paragraph(f"• {item}", style))
    return output


def numbered_list(items, style):
    output = []
    for idx, item in enumerate(items, 1):
        output.append(Paragraph(f"{idx}. {item}", style))
    return output


def build_story():
    styles = build_styles()
    story = []

    story.extend(
        [
            Spacer(1, 0.35 * inch),
            p("Centre for Distance &amp; Online Education", styles["CoverTop"]),
            p("Chandigarh University", styles["CoverTitle"]),
            Spacer(1, 0.1 * inch),
            p("MAJOR PROJECT REPORT", styles["CoverTitle"]),
            p("Subject Code: 23ONMCR-753", styles["CenterBody"]),
            Spacer(1, 0.35 * inch),
            p("Git Collaborator Access Manager", styles["CoverProject"]),
            p(
                "A web-based repository visibility, employee mapping, and secure GitHub access removal platform",
                styles["CenterBody"],
            ),
            Spacer(1, 0.45 * inch),
            p("Submitted in partial fulfillment of the requirements for the degree of", styles["CenterBody"]),
            p("Master of Computer Applications", styles["CenterBody"]),
            Spacer(1, 0.25 * inch),
            p("<b>Submitted By</b>", styles["CenterBody"]),
            p("<b>Suraj Rawat</b>", styles["CenterBody"]),
            Spacer(1, 0.2 * inch),
            p("Session: 2025-2026", styles["CenterBody"]),
            Spacer(1, 0.25 * inch),
            p(
                "<i>Project Area: Software Engineering, Database Management Systems, and Access Governance</i>",
                styles["CenterBody"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Certificate", styles["SectionTitle"]),
            p(
                'This is to certify that the major project report entitled "Git Collaborator Access Manager" submitted by '
                "Suraj Rawat in partial fulfillment of the requirements for the degree of Master of Computer Applications "
                "is a bona fide record of work carried out during the academic session 2025-2026. The work embodied in this "
                "report is original and has been completed under appropriate academic guidance.",
                styles["ReportBody"],
            ),
            p(
                "To the best of our knowledge, the report has not been submitted earlier, either in part or in full, for the "
                "award of any other degree or diploma. The candidate has satisfactorily completed the work related to analysis, "
                "design, implementation, documentation, and proposed testing of the project.",
                styles["ReportBody"],
            ),
            Spacer(1, 0.35 * inch),
            p("Project Guide: ________________________________", styles["ReportBody"]),
            p("Internal Examiner: ____________________________", styles["ReportBody"]),
            p("Date: _____________________", styles["ReportBody"]),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Declaration", styles["SectionTitle"]),
            p(
                "I, Suraj Rawat, hereby declare that the project report titled \"Git Collaborator Access Manager\" is my own work prepared "
                "for the course Major Project (23ONMCR-753). The matter presented in this report has been developed from the project source "
                "code and related technical documentation available for this application.",
                styles["ReportBody"],
            ),
            p(
                "I further declare that this report has not been copied from any other student's work and has not been submitted previously "
                "for any academic award. Wherever the ideas, standards, or documentation of other authors or organizations have been used, "
                "proper acknowledgement has been made in the bibliography section.",
                styles["ReportBody"],
            ),
            Spacer(1, 0.35 * inch),
            p("Signature of Student: _________________________", styles["ReportBody"]),
            p("Name: Suraj Rawat", styles["ReportBody"]),
            p("Date: _____________________", styles["ReportBody"]),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Acknowledgement", styles["SectionTitle"]),
            p(
                "I express my sincere gratitude to the faculty and academic support team of Chandigarh University, Centre for Distance &amp; "
                "Online Education, for providing the opportunity to carry out this major project and document it in a structured manner. "
                "Their academic framework and project guidelines helped shape this report into a practical industry-oriented case study.",
                styles["ReportBody"],
            ),
            p(
                "I also acknowledge the open-source communities behind Next.js, React, Prisma, PostgreSQL, TypeScript, and Tailwind CSS, whose "
                "tools and documentation make it possible to build reliable full-stack applications quickly. The GitHub REST API ecosystem further "
                "enabled the design of a repository access governance workflow that is relevant to real organizational needs.",
                styles["ReportBody"],
            ),
            p(
                "Finally, I thank my family, mentors, and well-wishers for their motivation and support throughout the project development and "
                "report preparation process.",
                styles["ReportBody"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Abstract", styles["SectionTitle"]),
            p(
                "Git Collaborator Access Manager is a web-based administrative platform designed to improve visibility and control over repository "
                "access in organizations that rely on GitHub for software delivery. The project addresses a common operational problem: repository "
                "permissions are frequently managed across multiple projects, but employee identity, ownership, and offboarding actions are often "
                "tracked manually. This creates risk during employee transitions, especially when teams need a dependable way to identify which "
                "GitHub accounts still have access to which repositories.",
                styles["ReportBody"],
            ),
            p(
                "The proposed system centralizes repository and collaborator data by synchronizing it from GitHub, storing a local snapshot in "
                "PostgreSQL, and providing administrative workflows for employee record creation, GitHub-to-employee mapping, collaborator discovery, "
                "governance approval, and access removal. The application is implemented using Next.js, TypeScript, Prisma ORM, PostgreSQL, and "
                "Tailwind CSS.",
                styles["ReportBody"],
            ),
            p(
                "This report presents the objectives, requirements, SDLC approach, design decisions, implementation strategy, testing plan, and "
                "application scope of the project. The result is a practical software engineering solution that can support repository governance, "
                "compliance, and secure offboarding in modern development teams.",
                styles["ReportBody"],
            ),
            PageBreak(),
        ]
    )

    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(
            name="TOCLevel1",
            fontName="Times-Roman",
            fontSize=12,
            leftIndent=20,
            firstLineIndent=-10,
            spaceBefore=4,
            leading=16,
        ),
        ParagraphStyle(
            name="TOCLevel2",
            fontName="Times-Roman",
            fontSize=10.5,
            leftIndent=36,
            firstLineIndent=-10,
            spaceBefore=2,
            leading=14,
        ),
    ]
    story.extend([p("Table of Contents", styles["TOCHeading"]), toc, PageBreak()])

    story.extend(
        [
            p("1. Introduction", styles["CustomHeading1"]),
            p(
                "Software teams increasingly manage dozens or even hundreds of repositories across internal products, client work, automation scripts, "
                "and infrastructure code. In such environments, GitHub repository access becomes both a productivity enabler and a security responsibility. "
                "When organizations rely on spreadsheets or ad hoc communication to identify which employee or contractor has access to which repository, "
                "it becomes difficult to monitor exposure, audit historical changes, and perform secure offboarding.",
                styles["ReportBody"],
            ),
            p("1.1 Background", styles["CustomHeading2"]),
            p(
                "The project is designed to bridge the gap between source-code hosting and internal employee governance. The core idea is to treat GitHub "
                "as the operational source of truth for repository access while maintaining a local, queryable view of repositories, collaborators, employee "
                "mappings, approvals, and audit history.",
                styles["ReportBody"],
            ),
            p("1.2 Problem Statement", styles["CustomHeading2"]),
            p(
                "The problem addressed by this project is the absence of a simple, organization-friendly tool for repository visibility and access governance. "
                "Without such a system, stale permissions may remain active, access reviews become time-consuming, and compliance evidence is hard to assemble.",
                styles["ReportBody"],
            ),
            p("1.3 Objectives", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Build a centralized dashboard for viewing repository, collaborator, mapping, and sync status information.",
                "Synchronize repositories and collaborators from GitHub into a local PostgreSQL database.",
                "Provide employee record management and GitHub user mapping capabilities in a single interface.",
                "Enable safe single-user and bulk offboarding workflows with approval support.",
                "Maintain audit-ready records for sync, approval, and access removal events.",
            ],
            styles["ReportBody"],
        )
    )
    story.extend(
        [
            p("1.4 Scope of the Project", styles["CustomHeading2"]),
            p(
                "The current project scope focuses on organizational repository visibility and collaborator governance. It includes authentication, dashboard "
                "reporting, repository search, collaborator search, employee directory management, GitHub user mapping, manual sync, single offboarding jobs, "
                "bulk offboarding with approval, removal request tracking, and audit logging.",
                styles["ReportBody"],
            ),
            p("1.5 Broad Area of Application", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Software engineering organizations that manage shared GitHub repositories.",
                "IT governance and compliance teams responsible for access reviews.",
                "DevOps and platform teams handling onboarding and offboarding workflows.",
                "Educational or research labs that maintain multiple collaborative codebases.",
            ],
            styles["ReportBody"],
        )
    )

    story.extend(
        [
            p("2. Software Requirements Specification", styles["CustomHeading1"]),
            p("2.1 Hardware Requirements", styles["CustomHeading2"]),
            make_table(
                ["Component", "Requirement"],
                [
                    ["Processor", "Intel/AMD multi-core processor; Pentium-IV or above as the academic minimum"],
                    ["RAM", "2 GB minimum; 8 GB recommended for smooth local development"],
                    ["Storage", "40 GB hard disk/SSD or above"],
                    ["Network", "Stable internet connection for GitHub API communication"],
                    ["Display", "Standard monitor with browser support for responsive UI testing"],
                ],
                [1.55 * inch, 4.0 * inch],
            ),
            Spacer(1, 0.08 * inch),
            p("2.2 Software Requirements", styles["CustomHeading2"]),
            make_table(
                ["Layer", "Tools / Technologies Used"],
                [
                    ["Frontend", "Next.js App Router, React 19, Tailwind CSS"],
                    ["Backend", "Next.js server routes and service modules written in TypeScript"],
                    ["Database", "PostgreSQL with Prisma ORM"],
                    ["Version Control / API", "GitHub REST API using a personal access token"],
                    ["Development Tools", "Node.js, npm, Prisma CLI, Docker Compose"],
                    ["Operating System", "Windows, Linux, or macOS"],
                ],
                [1.35 * inch, 4.2 * inch],
            ),
            Spacer(1, 0.08 * inch),
            p("2.3 Functional Requirements", styles["CustomHeading2"]),
            make_table(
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
                [0.65 * inch, 4.9 * inch],
            ),
            Spacer(1, 0.08 * inch),
            p("2.4 Non-Functional Requirements", styles["CustomHeading2"]),
            make_table(
                ["Category", "Requirement"],
                [
                    ["Security", "Protected routes, signed session cookies, and controlled administrative actions"],
                    ["Reliability", "Graceful handling of interrupted sync jobs and unavailable database states"],
                    ["Usability", "Clean dashboard-style UI with forms, filters, and descriptive statuses"],
                    ["Performance", "Efficient local querying using indexed tables and batched sync processing"],
                    ["Maintainability", "Modular services, typed models, and clearly separated route/service concerns"],
                    ["Scalability", "Supports growing repository counts through paginated GitHub API collection and normalized storage"],
                ],
                [1.15 * inch, 4.4 * inch],
            ),
        ]
    )

    story.extend(
        [
            p("3. SDLC of the Project", styles["CustomHeading1"]),
            p(
                "The development of this project follows an incremental software development life cycle with practical agile characteristics. The system was "
                "approached as a working administrative platform whose modules can be added and validated in stages. This choice is suitable because repository "
                "visibility, mapping, sync, and offboarding are naturally separable workflows.",
                styles["ReportBody"],
            ),
            p("3.1 Phase 1: Identification and Feasibility", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Identified repository access visibility and employee offboarding as the central business problem.",
                "Selected a web application architecture because the workflow is administrative and form-driven.",
                "Confirmed that GitHub REST APIs provide repository, collaborator, permission, and collaborator-removal support.",
                "Chose PostgreSQL to maintain normalized records of employees, GitHub users, access, approvals, and audits.",
            ],
            styles["ReportBody"],
        )
    )
    story.extend(
        [
            p("3.2 Phase 2: Analysis and Planning", styles["CustomHeading2"]),
            p(
                "The project was divided into authentication, dashboard analytics, repository synchronization, collaborator search, employee management, mapping, "
                "governance approvals, offboarding execution, and audit logging. This planning stage established a clear dependency order in which data synchronization "
                "must happen before mapping, and mapping must happen before offboarding workflows provide full value.",
                styles["ReportBody"],
            ),
            p("3.3 Phase 3: Design", styles["CustomHeading2"]),
            p(
                "The design phase produced a service-oriented full-stack structure. The application uses Next.js pages and API routes for the presentation and controller "
                "layers, Prisma models for persistence, and dedicated service modules for business rules.",
                styles["ReportBody"],
            ),
            p("3.4 Phase 4: Implementation", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        numbered_list(
            [
                "Implemented authentication using signed session cookies and middleware-based route protection.",
                "Implemented dashboard metrics and repository/collaborator discovery screens.",
                "Implemented GitHub sync and local snapshot creation using Prisma transactions.",
                "Implemented employee forms, search, and GitHub-to-employee mapping.",
                "Implemented offboarding jobs, approval requests, removal requests, and audit events.",
            ],
            styles["ReportBody"],
        )
    )

    create_architecture_image(ARCHITECTURE_IMAGE_PATH)
    story.extend(
        [
            p("4. System Design", styles["CustomHeading1"]),
            p("4.1 Architectural Overview", styles["CustomHeading2"]),
            p(
                "The system follows a three-part architecture: a web presentation layer built with Next.js and React, a business logic layer implemented through "
                "typed TypeScript services, and a persistence layer backed by PostgreSQL through Prisma ORM. GitHub acts as the external system of record for repository "
                "and collaborator access, while the local database acts as the internal operational store for search, mapping, governance, and audit needs.",
                styles["ReportBody"],
            ),
            Image(str(ARCHITECTURE_IMAGE_PATH), width=5.25 * inch, height=2.95 * inch),
            p("Figure 1. High-level system architecture of the Git Collaborator Access Manager", styles["Caption"]),
            p("4.2 Module Design", styles["CustomHeading2"]),
            make_table(
                ["Module", "Purpose"],
                [
                    ["Authentication", "Signs and verifies session tokens and protects routes with middleware"],
                    ["Dashboard", "Shows repository, collaborator, mapped-user, and sync-job metrics"],
                    ["Repository Management", "Lists repositories, filters by search and visibility, and exposes access details"],
                    ["Collaborator Management", "Searches GitHub users and displays their associated repositories"],
                    ["Employee Management", "Creates employee records and stores organization-facing metadata"],
                    ["Mapping", "Links synced GitHub usernames with employees for governance workflows"],
                    ["Sync", "Fetches repositories and collaborators from GitHub and persists them locally"],
                    ["Offboarding", "Creates and executes removal jobs and tracks request status"],
                    ["Governance and Audit", "Maintains approval requests and event history"],
                ],
                [1.5 * inch, 4.05 * inch],
            ),
            p("4.3 Database Design", styles["CustomHeading2"]),
            p(
                "The database design is normalized around the idea that one employee may own or be associated with multiple GitHub users, and each GitHub user may "
                "have access to multiple repositories. Additional workflow entities capture sync operations, approval requests, bulk offboarding batches, job items, and "
                "audit events.",
                styles["ReportBody"],
            ),
            make_table(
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
                [1.8 * inch, 3.75 * inch],
            ),
            p("4.4 Core Workflow Design", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        numbered_list(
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
            styles["ReportBody"],
        )
    )

    story.extend(
        [
            p("5. Coding and Implementation", styles["CustomHeading1"]),
            p("5.1 Technology Stack and Rationale", styles["CustomHeading2"]),
            p(
                "The implementation uses Next.js because it combines server-rendered routes, API endpoints, and modern React UI patterns within a single application. "
                "TypeScript improves reliability through typed service contracts and Prisma-generated database models. Prisma simplifies schema-driven persistence, while "
                "PostgreSQL offers dependable relational storage for access governance data.",
                styles["ReportBody"],
            ),
            p("5.2 Authentication and Session Handling", styles["CustomHeading2"]),
            p(
                "Authentication is implemented using environment-configured administrator credentials and signed session cookies. The application uses an HMAC-based session "
                "token format, route middleware to block unauthenticated access, and login/logout API endpoints to control session lifecycle.",
                styles["ReportBody"],
            ),
            p("5.3 Synchronization Logic", styles["CustomHeading2"]),
            p(
                "The sync service prevents overlapping sync jobs, records job lifecycle events, fetches repositories page by page from GitHub, fetches collaborators and their "
                "permissions for each repository, then upserts repositories and GitHub users into local storage. Repository access rows are refreshed on each sync so the local "
                "view stays aligned with GitHub.",
                styles["ReportBody"],
            ),
            p("5.4 Employee and Mapping Workflows", styles["CustomHeading2"]),
            p(
                "Employee records are maintained locally and searched through the application interface. A mapping workflow then associates a synced GitHub username with an employee "
                "record. This step is operationally important because GitHub usernames alone are often insufficient for internal compliance and offboarding tasks.",
                styles["ReportBody"],
            ),
            p("5.5 Offboarding and Governance Workflows", styles["CustomHeading2"]),
            p(
                "A single offboarding job prepares removal requests for one employee by discovering all repository access associated with that employee's mapped GitHub accounts. "
                "Bulk offboarding creates a batch and links it to an approval request. Once approved, the system executes collaborator removal using the GitHub API and updates request, "
                "job, and audit records accordingly.",
                styles["ReportBody"],
            ),
            p("5.6 Auditability and Operational Safety", styles["CustomHeading2"]),
            p(
                "Audit logging is used throughout major state transitions such as sync start/completion, approval creation, approval decisions, offboarding job creation, and offboarding "
                "execution. The application also contains a recovery routine that marks previously running sync jobs as failed if the application restarts unexpectedly.",
                styles["ReportBody"],
            ),
        ]
    )

    story.extend(
        [
            p("6. Testing", styles["CustomHeading1"]),
            p(
                "Testing for the project is centered on workflow correctness, error handling, and data consistency. Because the system performs administrative actions with external "
                "effects, the most important quality criteria are safe execution order, accurate state transitions, and traceable audit behavior.",
                styles["ReportBody"],
            ),
            p("6.1 Testing Strategy", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Validate authentication and route protection behavior.",
                "Validate GitHub sync and local snapshot creation.",
                "Validate employee creation and GitHub-user mapping.",
                "Validate offboarding request creation and approval flow.",
                "Validate data cleanup and audit logging after access removal.",
                "Validate empty-state and failure-state handling when dependencies are unavailable.",
            ],
            styles["ReportBody"],
        )
    )
    story.extend(
        [
            p("6.2 Representative Test Cases", styles["CustomHeading2"]),
            make_table(
                ["Test ID", "Validation Objective", "State"],
                [
                    ["TC-01", "Validate that an administrator can sign in and reach protected routes after a session cookie is issued.", "Built"],
                    ["TC-02", "Validate that repository sync stores repositories, collaborators, permissions, and job history locally.", "Built"],
                    ["TC-03", "Validate repository search and visibility filters against the synchronized repository dataset.", "Built"],
                    ["TC-04", "Validate that employee creation and GitHub-user mapping save organizational ownership correctly.", "Built"],
                    ["TC-05", "Validate that a single offboarding job creates removal requests for every mapped repository access.", "Built"],
                    ["TC-06", "Validate that a bulk offboarding batch waits for approval before execution begins.", "Built"],
                    ["TC-07", "Validate that approval completion triggers batch execution and repository access cleanup.", "Built"],
                    ["TC-08", "Validate that major sync, approval, and offboarding actions are written to audit history.", "Built"],
                ],
                [0.7 * inch, 4.2 * inch, 0.6 * inch],
            ),
            p("6.3 Testing Limitations and Validation Notes", styles["CustomHeading2"]),
            p(
                "A full end-to-end live validation requires a configured PostgreSQL instance, valid GitHub personal access token, and an environment in which the Next.js build toolchain "
                "can resolve its runtime compiler dependencies. The current codebase and report are therefore best interpreted as a technically grounded implementation and review document, "
                "with final viva or deployment testing to be performed in a fully provisioned environment.",
                styles["ReportBody"],
            ),
        ]
    )

    story.extend(
        [
            p("7. Application and Impact", styles["CustomHeading1"]),
            p(
                "The practical value of this project lies in its ability to translate low-level repository access information into business-ready administrative workflows. By associating "
                "technical accounts with employees and capturing governance checkpoints, the application supports better operational discipline in software teams.",
                styles["ReportBody"],
            ),
            p("7.1 Real-World Applications", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Internal platform teams can track who has access to which code repositories.",
                "Security and compliance teams can support periodic access review exercises.",
                "HR and IT coordination teams can use it during employee exit or role-change processes.",
                "Organizations with contractor-heavy development models can maintain a cleaner repository access inventory.",
            ],
            styles["ReportBody"],
        )
    )
    story.extend(
        [
            p("7.2 Advantages of the Proposed System", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "Reduces manual effort involved in repository access discovery.",
                "Creates a reliable bridge between GitHub identities and employee records.",
                "Improves offboarding safety by organizing access removal into explicit jobs and approvals.",
                "Preserves historical traceability through sync records, removal requests, and audit logs.",
                "Supports future extension into broader governance, analytics, or role-based controls.",
            ],
            styles["ReportBody"],
        )
    )
    story.extend(
        [
            p("7.3 Limitations", styles["CustomHeading2"]),
        ]
    )
    story.extend(
        bullet_list(
            [
                "The current system is oriented around administrator-driven workflows rather than self-service access management.",
                "Authentication presently uses configured credentials rather than a full enterprise identity provider.",
                "A live environment is required to fully validate GitHub API interaction and removal execution.",
            ],
            styles["ReportBody"],
        )
    )

    story.extend(
        [
            p("8. Conclusion and Future Scope", styles["CustomHeading1"]),
            p(
                "Git Collaborator Access Manager demonstrates how a focused full-stack application can solve a meaningful real-world governance problem using modern web technologies. "
                "The project successfully combines repository discovery, collaborator visibility, employee mapping, approval handling, offboarding workflows, and audit logging into a "
                "coherent administrative system.",
                styles["ReportBody"],
            ),
            p(
                "Future scope may include role-based access control, SSO integration, scheduled sync, notification delivery, richer analytics, downloadable compliance reports, repository "
                "grouping by business unit, and support for additional source-code platforms. With these extensions, the system can evolve from a departmental project into a broader access "
                "governance product.",
                styles["ReportBody"],
            ),
            p("Bibliography", styles["CustomHeading1"]),
        ]
    )
    story.extend(
        [
            p("GitHub. (n.d.). REST API documentation. GitHub Docs.", styles["ReportBody"]),
            p("Next.js. (n.d.). Next.js documentation. Vercel.", styles["ReportBody"]),
            p("Prisma ORM. (n.d.). Prisma documentation. Prisma.", styles["ReportBody"]),
            p("PostgreSQL Global Development Group. (n.d.). PostgreSQL documentation.", styles["ReportBody"]),
            p("React. (n.d.). React documentation. Meta.", styles["ReportBody"]),
            p("Tailwind Labs. (n.d.). Tailwind CSS documentation.", styles["ReportBody"]),
            p("Microsoft. (n.d.). TypeScript documentation.", styles["ReportBody"]),
            p(
                "Project source files: README.md, Prisma schema, application services, routes, and UI components used in the Git Collaborator Access Manager codebase.",
                styles["ReportBody"],
            ),
        ]
    )

    return story


def build_pdf():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = ReportDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=1.25 * inch,
        rightMargin=1.25 * inch,
        topMargin=1.0 * inch,
        bottomMargin=1.0 * inch,
        title="Suraj Rawat Major Project Report",
        author="Suraj Rawat",
    )
    story = build_story()
    doc.multiBuild(story)


if __name__ == "__main__":
    build_pdf()
