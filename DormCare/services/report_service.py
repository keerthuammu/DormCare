from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# DormCare brand colors
PRIMARY_GREEN = colors.HexColor('#536600')
LIGHT_GREEN = colors.HexColor('#D8F27C')
ACCENT_GREEN = colors.HexColor('#b8d15f')
SURFACE = colors.HexColor('#F8F8F4')
CARD_BG = colors.HexColor('#ffffff')
TEXT_DARK = colors.HexColor('#1b1c14')
TEXT_MID = colors.HexColor('#454838')
TEXT_LIGHT = colors.HexColor('#767967')
ERROR_RED = colors.HexColor('#ba1a1a')
BORDER = colors.HexColor('#c6c8b3')


def build_styles():
    styles = getSampleStyleSheet()
    custom = {}

    custom['Cover_Title'] = ParagraphStyle(
        'Cover_Title',
        fontName='Helvetica-Bold',
        fontSize=36,
        textColor=PRIMARY_GREEN,
        spaceAfter=6,
        leading=42,
    )
    custom['Cover_Sub'] = ParagraphStyle(
        'Cover_Sub',
        fontName='Helvetica',
        fontSize=13,
        textColor=TEXT_MID,
        spaceAfter=4,
    )
    custom['Cover_Date'] = ParagraphStyle(
        'Cover_Date',
        fontName='Helvetica',
        fontSize=10,
        textColor=TEXT_LIGHT,
    )
    custom['Section_Header'] = ParagraphStyle(
        'Section_Header',
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=PRIMARY_GREEN,
        spaceBefore=20,
        spaceAfter=10,
    )
    custom['Sub_Header'] = ParagraphStyle(
        'Sub_Header',
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=TEXT_DARK,
        spaceBefore=12,
        spaceAfter=6,
    )
    custom['Body'] = ParagraphStyle(
        'Body',
        fontName='Helvetica',
        fontSize=10,
        textColor=TEXT_MID,
        spaceAfter=4,
        leading=15,
    )
    custom['Label'] = ParagraphStyle(
        'Label',
        fontName='Helvetica-Bold',
        fontSize=8,
        textColor=TEXT_LIGHT,
        spaceAfter=2,
    )
    custom['Table_Header'] = ParagraphStyle(
        'Table_Header',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.white,
        alignment=TA_LEFT,
    )
    custom['Table_Cell'] = ParagraphStyle(
        'Table_Cell',
        fontName='Helvetica',
        fontSize=9,
        textColor=TEXT_DARK,
        alignment=TA_LEFT,
    )
    custom['Footer'] = ParagraphStyle(
        'Footer',
        fontName='Helvetica',
        fontSize=8,
        textColor=TEXT_LIGHT,
        alignment=TA_CENTER,
    )
    return custom


def make_stat_table(stats):
    """Creates a 4-column KPI summary row."""
    headers = [Paragraph(s['label'], ParagraphStyle('lbl', fontName='Helvetica', fontSize=8, textColor=TEXT_LIGHT)) for s in stats]
    values = [Paragraph(str(s['value']), ParagraphStyle('val', fontName='Helvetica-Bold', fontSize=22, textColor=PRIMARY_GREEN)) for s in stats]
    sub = [Paragraph(s.get('sub', ''), ParagraphStyle('sub', fontName='Helvetica', fontSize=8, textColor=TEXT_MID)) for s in stats]

    data = [headers, values, sub]
    col_count = len(stats)
    col_width = (A4[0] - 4 * cm) / col_count

    table = Table(data, colWidths=[col_width] * col_count, rowHeights=[14, 30, 14])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
        ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.3, BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROUNDEDCORNERS', [6, 6, 6, 6]),
    ]))
    return table


def make_data_table(title, headers, rows, styles):
    """Creates a styled data table."""
    elements = []
    elements.append(Paragraph(title, styles['Sub_Header']))

    header_row = [Paragraph(h, styles['Table_Header']) for h in headers]
    data = [header_row]
    for row in rows:
        data.append([Paragraph(str(c), styles['Table_Cell']) for c in row])

    col_width = (A4[0] - 4 * cm) / len(headers)
    t = Table(data, colWidths=[col_width] * len(headers), repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_GREEN),
        ('BACKGROUND', (0, 1), (-1, -1), CARD_BG),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [CARD_BG, colors.HexColor('#f5f4e7')]),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.3, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(t)
    return elements


def generate_analytics_pdf(context):
    """
    Generates a full DormCare analytics PDF report.
    Returns a BytesIO buffer with the PDF content.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="DormCare Analytics Report",
        author="DormCare System",
    )

    styles = build_styles()
    story = []
    now = datetime.now()

    # ── Cover ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.5 * cm))
    story.append(Paragraph("DormCare", styles['Cover_Title']))
    story.append(Paragraph("System Analytics & Operations Report", styles['Cover_Sub']))
    story.append(Paragraph(f"Generated on {now.strftime('%B %d, %Y at %I:%M %p')}", styles['Cover_Date']))
    story.append(Spacer(1, 0.4 * cm))
    story.append(HRFlowable(width="100%", thickness=2, color=LIGHT_GREEN, spaceAfter=20))

    # ── KPI Summary ────────────────────────────────────────────────────────
    story.append(Paragraph("Executive Summary", styles['Section_Header']))

    kpi_stats = [
        {'label': 'TOTAL STUDENTS', 'value': context['student_count'], 'sub': 'Registered'},
        {'label': 'OCCUPANCY RATE', 'value': f"{context['occupancy_rate']}%", 'sub': f"{context['occupied_rooms']}/{context['total_rooms']} rooms"},
        {'label': 'COMPLAINT RESOLUTION', 'value': f"{context['resolution_rate']}%", 'sub': f"{context['resolved_count']} resolved"},
        {'label': 'ACTIVE WARDENS', 'value': context['warden_count'], 'sub': f"{context['hostel_count']} hostels"},
    ]
    story.append(make_stat_table(kpi_stats))
    story.append(Spacer(1, 0.8 * cm))

    # ── Hostel Occupancy ────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph("Hostel Occupancy Breakdown", styles['Section_Header']))

    hostel_rows = []
    for h in context['hostel_stats']:
        pct = h['occupancy_pct']
        status = 'Critical' if pct >= 100 else ('Near Full' if pct >= 85 else ('Healthy' if pct >= 50 else 'Low'))
        hostel_rows.append([
            h['name'],
            h['warden'],
            str(h['occupied']),
            str(h['capacity']),
            f"{pct}%",
            status,
        ])

    story.extend(make_data_table(
        "Hostels",
        ['Hostel Name', 'Warden', 'Occupied', 'Capacity', 'Occupancy %', 'Status'],
        hostel_rows,
        styles
    ))
    story.append(Spacer(1, 0.8 * cm))

    # ── Complaint Analysis ────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph("Complaint Analysis", styles['Section_Header']))

    # By status
    status_rows = [[s['status'], str(s['count'])] for s in context['complaints_by_status']]
    story.extend(make_data_table("By Status", ['Status', 'Count'], status_rows, styles))
    story.append(Spacer(1, 0.5 * cm))

    # By category
    cat_rows = [[c['category'], str(c['count'])] for c in context['complaints_by_category']]
    story.extend(make_data_table("By Category", ['Category', 'Count'], cat_rows, styles))
    story.append(Spacer(1, 0.5 * cm))

    # Recent complaints
    recent_rows = []
    for c in context['recent_complaints']:
        recent_rows.append([
            c.title[:40],
            c.student.user.get_full_name() or c.student.user.username,
            c.hostel.name if c.hostel else '—',
            c.category,
            c.priority,
            c.status,
            c.created_at.strftime('%d %b %Y'),
        ])
    if recent_rows:
        story.extend(make_data_table(
            "Recent Complaints (Last 20)",
            ['Title', 'Student', 'Hostel', 'Category', 'Priority', 'Status', 'Date'],
            recent_rows,
            styles
        ))

    story.append(Spacer(1, 0.8 * cm))

    # ── Room Summary ────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph("Room Summary", styles['Section_Header']))

    room_rows = [[
        r['hostel__name'],
        str(r['total']),
        str(r['capacity']),
        str(r['occupied']),
        str(r['vacant']),
    ] for r in context['room_stats']]

    if room_rows:
        story.extend(make_data_table(
            "Per Hostel",
            ['Hostel', 'Rooms', 'Total Capacity', 'Occupied Beds', 'Vacant Beds'],
            room_rows,
            styles
        ))

    # ── Footer ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        f"This report was automatically generated by DormCare Management System · {now.strftime('%Y')} · Confidential",
        styles['Footer']
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer
