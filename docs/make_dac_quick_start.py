#!/usr/bin/env python3
"""Build the one-page Tilt Pico DAC quick start guide (docs/Tilt-Pico-DAC-Quick-Start.pdf).

Edit the text below and run:  python docs/make_dac_quick_start.py   (needs: pip install reportlab)
The table values are calculated from the firmware's scales (micropython/tilt_pico_app/dac.py).
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Tilt-Pico-DAC-Quick-Start.pdf')

INK = colors.HexColor('#1f2328')
MUTED = colors.HexColor('#59636e')
ACCENT = colors.HexColor('#0b5cad')
RULE = colors.HexColor('#d0d7de')
TINT = colors.HexColor('#eef4fb')

base = ParagraphStyle('base', fontName='Helvetica', fontSize=10, leading=13.5, textColor=INK)
title = ParagraphStyle('title', parent=base, fontName='Helvetica-Bold', fontSize=22, leading=26)
subtitle = ParagraphStyle('subtitle', parent=base, fontSize=11, textColor=MUTED, leading=14)
h2 = ParagraphStyle('h2', parent=base, fontName='Helvetica-Bold', fontSize=13, leading=16,
                    textColor=ACCENT, spaceBefore=10, spaceAfter=5)
step_num = ParagraphStyle('num', parent=base, fontName='Helvetica-Bold', fontSize=14, leading=16,
                          textColor=colors.white, alignment=TA_CENTER)
small = ParagraphStyle('small', parent=base, fontSize=8.5, leading=11, textColor=MUTED)
formula = ParagraphStyle('formula', parent=base, fontName='Helvetica-Bold', fontSize=11, leading=15)
cell = ParagraphStyle('cell', parent=base, fontSize=9.5, leading=12, alignment=TA_CENTER)
head = ParagraphStyle('head', parent=cell, fontName='Helvetica-Bold', textColor=colors.white)
footer = ParagraphStyle('footer', parent=base, fontSize=10.5, leading=14, alignment=TA_CENTER)

STEPS = [
    ('Power up',
     'Plug the Tilt Pico into any USB Type-A power adapter. Wait until the light blinks slowly, '
     'about once a second.'),
    ('Pair your Tilt',
     'Right away (within 2 minutes of powering up), hold the Tilt you want to pair <b>right next '
     'to the Tilt Pico: touching, or within an inch</b>. Each short flash means the Pico hears it. '
     'Keep other Tilts away while pairing.'),
    ('Wait for 3 fast flashes',
     'Three quick flashes mean pairing is finished. The Tilt Pico remembers this Tilt, even after '
     'it is unplugged. To pair a different Tilt later, unplug the Tilt Pico, plug it back in and '
     'repeat step 2.'),
    ('Connect your 0-10 V input',
     'Connect the leads of your 0-10 V sensor reading module to the DAC: <b>V0 for temperature</b>, '
     '<b>V1 for specific gravity (SG)</b>, and the module\'s ground to <b>GND</b>.'),
]


def step_table():
    rows = []
    for i, (name, text) in enumerate(STEPS, 1):
        badge = Table([[Paragraph(str(i), step_num)]], colWidths=[0.34 * inch], rowHeights=[0.34 * inch])
        badge.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), ACCENT),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROUNDEDCORNERS', [8, 8, 8, 8]),
            ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        rows.append([badge, Paragraph('<b>' + name + '.</b> ' + text, base)])
    t = Table(rows, colWidths=[0.5 * inch, 6.7 * inch])
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    return t


def value_table(headers, rows, widths):
    data = [[Paragraph(h, head) for h in headers]]
    data += [[Paragraph(c, cell) for c in r] for r in rows]
    t = Table(data, colWidths=widths)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('LINEBELOW', (0, 1), (-1, -1), 0.5, RULE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]
    for r in range(2, len(data), 2):
        style.append(('BACKGROUND', (0, r), (-1, r), TINT))
    t.setStyle(TableStyle(style))
    return t


def temp_rows():
    rows = []
    for f in (32, 50, 68, 86, 104, 150, 212, 220):
        rows.append([str(f), '%.1f' % ((f - 32) / 1.8), '%.3f' % (f / 22)])
    return rows


def sg_rows():
    rows = []
    for sg in (0.990, 1.000, 1.010, 1.020, 1.040, 1.060, 1.080, 1.100):
        rows.append(['%.3f' % sg, '%.3f' % ((sg - 0.789) * 30)])
    return rows


def build():
    doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch,
                            topMargin=0.55 * inch, bottomMargin=0.5 * inch,
                            title='Tilt Pico DAC Quick Start')
    story = [
        Paragraph('Tilt Pico DAC - Quick Start', title),
        Spacer(1, 3),
        Paragraph('Turn your Tilt Hydrometer readings into 0-10 V signals for a controller, PLC or data logger.',
                  subtitle),
        Spacer(1, 6),
        Table([['']], colWidths=[7.2 * inch], rowHeights=[2],
              style=[('BACKGROUND', (0, 0), (-1, -1), ACCENT)]),
        Paragraph('Setup', h2),
        step_table(),
    ]

    formulas = Table([
        [Paragraph('Temperature (°F) = V0 × 22', formula),
         Paragraph('Specific gravity = 0.789 + V1 ÷ 30', formula)],
        [Paragraph('0 V = 0 °F, 10 V = 220 °F (15 mV per 0.33 °F)<br/>'
                   'Temperature (°C) = (V0 × 22 − 32) ÷ 1.8', small),
         Paragraph('0 V = 0.789, 9.99 V = 1.122 (15 mV per 0.0005 SG)', small)],
    ], colWidths=[3.6 * inch, 3.6 * inch])
    formulas.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), TINT),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 8), ('BOTTOMPADDING', (0, -1), (-1, -1), 8),
        ('LINEAFTER', (0, 0), (0, -1), 0.5, RULE),
    ]))

    tables = Table([[
        value_table(['Temperature (°F)', '(°C)', 'V0 (volts)'], temp_rows(),
                    [1.25 * inch, 0.75 * inch, 1.05 * inch]),
        value_table(['Specific gravity', 'V1 (volts)'], sg_rows(), [1.5 * inch, 1.2 * inch]),
    ]], colWidths=[3.6 * inch, 3.6 * inch])
    tables.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))

    story += [KeepTogether([
        Paragraph('Reading the outputs', h2),
        formulas,
        Spacer(1, 8),
        tables,
    ])]

    note = Table([[Paragraph(
        '<b>Ready to use.</b> The DAC and your Tilt Hydrometer both come pre-calibrated, so no '
        'adjustment is needed. The outputs update with each new reading from the paired Tilt and '
        'hold the last values if the Tilt goes out of range.', base)]], colWidths=[7.2 * inch])
    note.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, ACCENT),
        ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story += [Spacer(1, 12), note, Spacer(1, 14),
              Paragraph('For further help and questions, contact '
                        '<a href="mailto:info@baronbrew.com" color="#0b5cad"><b>info@baronbrew.com</b></a>',
                        footer)]
    doc.build(story)
    print('Wrote ' + OUT)


if __name__ == '__main__':
    build()
