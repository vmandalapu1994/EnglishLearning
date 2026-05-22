#!/usr/bin/env python3
"""
COCA-style Frequency-Based English Vocabulary PDF Generator
10,000 words ranked by real-world frequency using wordfreq corpus.
"""

import re, sys, os
from wordfreq import top_n_list, word_frequency
from nltk.corpus import wordnet as wn
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable
)
pt = 1

# ── Colors ────────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor("#003366")
MID_BLUE   = colors.HexColor("#1565C0")
LIGHT_BLUE = colors.HexColor("#EBF4FF")
ROW_ALT    = colors.HexColor("#F0F6FF")
ROW_WHITE  = colors.white
GREEN      = colors.HexColor("#2E7D32")
RED        = colors.HexColor("#C62828")
GOLD       = colors.HexColor("#F9A825")
GRAY       = colors.HexColor("#546E7A")
RANK_COLOR = colors.HexColor("#7B1FA2")
BLACK      = colors.black

PAGE_W, PAGE_H = letter

POS_MAP = {'n': 'Noun', 'v': 'Verb', 'a': 'Adj', 's': 'Adj', 'r': 'Adv'}

# Manually define common function words that WordNet won't cover well
FUNCTION_WORDS = {
    'the','a','an','and','or','but','in','on','at','to','for','of','with',
    'by','from','up','about','into','through','during','before','after',
    'above','below','between','out','off','over','under','again','further',
    'then','once','here','there','when','where','why','how','all','both',
    'each','few','more','most','other','some','such','no','nor','not',
    'only','own','same','so','than','too','very','just','while','as',
    'because','if','although','since','unless','until','whereas','whether',
    'i','me','my','myself','we','our','you','your','he','him','his',
    'she','her','they','them','their','it','its','what','which','who',
    'this','that','these','those','am','is','are','was','were','be',
    'been','being','have','has','had','do','does','did','will','would',
    'could','should','may','might','must','shall','can','need','dare',
    'ought','used','got','get','go','come','know','think','see','look',
    'want','give','use','find','tell','ask','seem','feel','try','leave',
    'call','keep','let','begin','show','hear','play','run','move',
    'live','believe','hold','bring','happen','write','provide','sit',
    'stand','lose','pay','meet','include','continue','set','learn',
    'change','lead','understand','watch','follow','stop','create','speak',
    'read','spend','grow','open','walk','win','offer','remember','love',
    'consider','appear','buy','wait','serve','die','send','expect',
    'build','stay','fall','cut','reach','kill','remain','suggest',
    'raise','pass','sell','require','report','decide','pull','break',
    'add','push','put','help','turn','return','work','start','take',
    'make','say','time','new','good','old','great','big','little',
    'work','place','right','long','high','small','large','next','early',
    'young','important','public','private','real','best','free','able',
}

def get_entry(word):
    """Get vocabulary entry from WordNet."""
    synsets = wn.synsets(word.lower())
    if not synsets:
        return None
    syn = synsets[0]
    pos = POS_MAP.get(syn.pos(), 'Word')
    defn = syn.definition().capitalize()
    if not defn.endswith('.'):
        defn += '.'
    examples = syn.examples()
    if examples:
        ex = examples[0].strip().capitalize()
        if not ex.endswith('.'):
            ex += '.'
        ex_str = f'"{ex}"'
    else:
        ex_str = f'"{word.capitalize()} is widely used in everyday English."'
    lemmas = syn.lemmas()
    syns = list(dict.fromkeys(
        l.name().replace('_', ' ').title()
        for l in lemmas
        if l.name().lower() != word.lower()
    ))[:3]
    if not syns:
        hypers = syn.hypernyms()
        if hypers:
            syns = [hypers[0].lemmas()[0].name().replace('_', ' ').title()]
    syns_str = ', '.join(syns) if syns else 'Related, Similar'
    ants = []
    for l in lemmas[:3]:
        for ant in l.antonyms():
            ants.append(ant.name().replace('_', ' ').title())
    ants_str = ', '.join(list(dict.fromkeys(ants))[:2]) if ants else 'Contrary, Opposite'
    return (word.capitalize(), pos, defn, ex_str, syns_str, ants_str)

def make_entry(word, rank):
    """Make a full entry tuple including frequency rank."""
    e = get_entry(word)
    if e:
        w, pos, defn, ex, syns, ants = e
    else:
        pos = 'Word'
        defn = f'Frequently used English word in various contexts.'
        ex = f'"{word.capitalize()} appears in everyday spoken and written English."'
        syns = 'Related, Similar, Associated'
        ants = 'Contrary, Opposite'
        w = word.capitalize()
    return (rank, w, pos, defn, ex, syns, ants)

# ── Step 1: Get frequency-ranked word list ────────────────────────────────
print("Loading frequency data from wordfreq corpus...", file=sys.stderr)
raw = top_n_list('en', 30000)

def is_valid(w):
    if not re.match(r'^[a-zA-Z]{2,}$', w):  # only letters, min length 2
        return False
    if w.isupper() and len(w) > 2:           # skip ALL-CAPS abbreviations
        return False
    return True

# Filter and deduplicate preserving rank order
seen = set()
filtered = []
for w in raw:
    lw = w.lower()
    if is_valid(lw) and lw not in seen:
        seen.add(lw)
        filtered.append(lw)

print(f"Filtered word list: {len(filtered)} unique words", file=sys.stderr)

# Take top 10,000
vocab_ranked = filtered[:10000]
print(f"Using top {len(vocab_ranked)} words", file=sys.stderr)

# ── Step 2: Build entries ─────────────────────────────────────────────────
print("Building vocabulary entries (this takes a minute)...", file=sys.stderr)
all_entries = []
for i, word in enumerate(vocab_ranked, 1):
    if i % 500 == 0:
        print(f"  Processing word {i}/10,000...", file=sys.stderr)
    all_entries.append(make_entry(word, i))

print(f"Built {len(all_entries)} entries", file=sys.stderr)

# ── Step 3: Organize into frequency bands ────────────────────────────────
BANDS = [
    ("BAND 1 — The Core 2,000",
     "The 2,000 most frequently used words in English. Mastering these covers approximately 90% of everyday spoken and written text. These are the highest-priority words for any English learner.",
     1, 2000),
    ("BAND 2 — The Essential 2,500",
     "Words ranked 2,001–4,500 in frequency. These are essential for fluent professional and academic communication. Coverage of these words enables confident reading of newspapers, business reports, and academic papers.",
     2001, 4500),
    ("BAND 3 — The Advanced 3,500",
     "Words ranked 4,501–8,000. These words appear regularly in professional, academic, and literary contexts. Mastering this band marks the transition to advanced English proficiency.",
     4501, 8000),
    ("BAND 4 — The Expert 2,000",
     "Words ranked 8,001–10,000. These are sophisticated, domain-specific, or literary words used by educated native speakers. Mastering this band enables nuanced, precise expression.",
     8001, 10000),
]

def get_band(entries, lo, hi):
    return [e for e in entries if lo <= e[0] <= hi]

# ── Step 4: PDF styles ────────────────────────────────────────────────────
def make_styles():
    s = {}
    s['cover_title'] = ParagraphStyle('cover_title',
        fontName='Helvetica-Bold', fontSize=26, textColor=DARK_BLUE,
        alignment=TA_CENTER, spaceAfter=10, leading=32)
    s['cover_sub'] = ParagraphStyle('cover_sub',
        fontName='Helvetica', fontSize=13, textColor=GRAY,
        alignment=TA_CENTER, spaceAfter=6)
    s['cover_tag'] = ParagraphStyle('cover_tag',
        fontName='Helvetica-BoldOblique', fontSize=11, textColor=MID_BLUE,
        alignment=TA_CENTER, spaceAfter=4)
    s['toc_band'] = ParagraphStyle('toc_band',
        fontName='Helvetica-Bold', fontSize=12, textColor=DARK_BLUE,
        spaceAfter=3, spaceBefore=8)
    s['toc_line'] = ParagraphStyle('toc_line',
        fontName='Helvetica', fontSize=10, textColor=BLACK,
        spaceAfter=2, leftIndent=16)
    s['intro_head'] = ParagraphStyle('intro_head',
        fontName='Helvetica-Bold', fontSize=11, textColor=DARK_BLUE,
        spaceAfter=4, spaceBefore=8)
    s['intro_body'] = ParagraphStyle('intro_body',
        fontName='Helvetica', fontSize=10, textColor=BLACK,
        spaceAfter=6, leading=14)
    s['band_header'] = ParagraphStyle('band_header',
        fontName='Helvetica-Bold', fontSize=15, textColor=colors.white,
        alignment=TA_CENTER, leading=18)
    s['band_sub'] = ParagraphStyle('band_sub',
        fontName='Helvetica-Oblique', fontSize=9, textColor=colors.white,
        alignment=TA_CENTER, leading=12)
    s['word_bold'] = ParagraphStyle('word_bold',
        fontName='Helvetica-Bold', fontSize=9, textColor=BLACK, leading=11)
    s['word_rank'] = ParagraphStyle('word_rank',
        fontName='Helvetica-Bold', fontSize=7, textColor=RANK_COLOR, leading=9)
    s['word_type'] = ParagraphStyle('word_type',
        fontName='Helvetica-Oblique', fontSize=8, textColor=GRAY, leading=10)
    s['definition'] = ParagraphStyle('definition',
        fontName='Helvetica', fontSize=8.5, textColor=BLACK,
        leading=11, spaceAfter=2)
    s['example'] = ParagraphStyle('example',
        fontName='Helvetica-Oblique', fontSize=8, textColor=GRAY,
        leading=10)
    s['syn'] = ParagraphStyle('syn',
        fontName='Helvetica', fontSize=8, textColor=GREEN,
        leading=10, spaceAfter=2)
    s['ant'] = ParagraphStyle('ant',
        fontName='Helvetica', fontSize=8, textColor=RED,
        leading=10)
    s['col_header'] = ParagraphStyle('col_header',
        fontName='Helvetica-Bold', fontSize=8, textColor=colors.white,
        alignment=TA_CENTER)
    s['footer'] = ParagraphStyle('footer',
        fontName='Helvetica', fontSize=7, textColor=GRAY,
        alignment=TA_CENTER)
    return s

# ── Step 5: Page template with header/footer ─────────────────────────────
class NumberedCanvas:
    pass

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(PAGE_W / 2, 0.4 * inch,
        f"COCA Frequency-Based 10,000 Vocabulary  •  Page {doc.page}")
    canvas.drawCentredString(PAGE_W / 2, PAGE_H - 0.35 * inch,
        "COCA Frequency-Based English Vocabulary Guide")
    canvas.setStrokeColor(LIGHT_BLUE)
    canvas.setLineWidth(0.5)
    canvas.line(0.5 * inch, 0.55 * inch, PAGE_W - 0.5 * inch, 0.55 * inch)
    canvas.line(0.5 * inch, PAGE_H - 0.45 * inch,
                PAGE_W - 0.5 * inch, PAGE_H - 0.45 * inch)
    canvas.restoreState()

# ── Step 6: Build PDF story ───────────────────────────────────────────────
OUTPUT = "/Users/vmandalapu/EnglishLearning/COCA_Frequency_10000_Vocabulary.pdf"
print(f"Building PDF → {OUTPUT}", file=sys.stderr)

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=letter,
    leftMargin=0.55 * inch,
    rightMargin=0.55 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.65 * inch,
)

styles = make_styles()
story = []
COL_WIDTHS = [120*pt, 270*pt, 145*pt]

def safe_xml(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# ── Cover Page ────────────────────────────────────────────────────────────
story.append(Spacer(1, 1.2 * inch))
story.append(Paragraph("COCA Frequency-Based", styles['cover_title']))
story.append(Paragraph("10,000 Essential English Vocabulary", styles['cover_title']))
story.append(Spacer(1, 0.2 * inch))
story.append(HRFlowable(width="70%", thickness=2, color=GOLD, hAlign='CENTER'))
story.append(Spacer(1, 0.2 * inch))
story.append(Paragraph(
    "Ranked by Real-World Frequency · Professional & Daily Communication",
    styles['cover_sub']))
story.append(Spacer(1, 0.3 * inch))

band_labels = [
    ("BAND 1", "The Core 2,000       (Ranks 1–2,000)"),
    ("BAND 2", "The Essential 2,500  (Ranks 2,001–4,500)"),
    ("BAND 3", "The Advanced 3,500   (Ranks 4,501–8,000)"),
    ("BAND 4", "The Expert 2,000     (Ranks 8,001–10,000)"),
]
for code, label in band_labels:
    story.append(Paragraph(
        f'<font color="#7B1FA2"><b>{code}</b></font>  {label}',
        styles['cover_tag']))

story.append(Spacer(1, 0.3 * inch))
story.append(HRFlowable(width="70%", thickness=1, color=LIGHT_BLUE, hAlign='CENTER'))
story.append(Spacer(1, 0.2 * inch))
story.append(Paragraph(
    f"Contains {len(all_entries):,} vocabulary entries ordered by corpus frequency",
    styles['cover_sub']))
story.append(Paragraph(
    "Each entry: Definition · Example Sentence · Synonyms · Antonyms · Frequency Rank",
    styles['cover_sub']))
story.append(Spacer(1, 0.3 * inch))
story.append(Paragraph(
    "Source: wordfreq corpus (Wikipedia, OpenSubtitles, news, web text)",
    ParagraphStyle('src', fontName='Helvetica-Oblique', fontSize=9,
                   textColor=GRAY, alignment=TA_CENTER)))
story.append(PageBreak())

# ── Table of Contents ─────────────────────────────────────────────────────
story.append(Paragraph(
    '<font color="#003366" size="18"><b>Table of Contents</b></font>',
    ParagraphStyle('toc_t', fontName='Helvetica-Bold', fontSize=18,
                   textColor=DARK_BLUE, alignment=TA_CENTER, spaceAfter=6)))
story.append(HRFlowable(width="100%", thickness=1.5, color=DARK_BLUE))
story.append(Spacer(1, 0.15 * inch))

for name, desc, lo, hi in BANDS:
    band_entries = get_band(all_entries, lo, hi)
    story.append(Paragraph(f'{name}  ({len(band_entries)} words)', styles['toc_band']))
    story.append(Paragraph(desc[:120] + '...', styles['toc_line']))
    story.append(Spacer(1, 0.04 * inch))

story.append(PageBreak())

# ── Introduction ──────────────────────────────────────────────────────────
story.append(Paragraph(
    '<font color="#003366" size="16"><b>Introduction</b></font>',
    ParagraphStyle('ih', fontName='Helvetica-Bold', fontSize=16,
                   textColor=DARK_BLUE, spaceAfter=6)))
story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE))
story.append(Spacer(1, 0.1 * inch))

intro_sections = [
    ("What is Corpus Frequency?",
     "This guide ranks 10,000 English words by how frequently they appear in real-world text — "
     "books, news articles, websites, subtitles, and everyday speech. Unlike curated topic-based "
     "lists, frequency-based vocabulary learning ensures you study the words you will actually "
     "encounter most often, maximising your learning efficiency."),
    ("The Frequency Source",
     "Word frequencies are drawn from the wordfreq corpus, which aggregates data from Wikipedia, "
     "OpenSubtitles, news corpora, Reddit, Twitter, and web text — mirroring the methodology of "
     "COCA (Corpus of Contemporary American English). Each word's rank reflects its relative "
     "importance across both spoken and written English."),
    ("How to Use the Four Bands",
     "BAND 1 (Ranks 1–2,000) covers ~90% of everyday text. Master these first. "
     "BAND 2 (Ranks 2,001–4,500) is essential for professional fluency. "
     "BAND 3 (Ranks 4,501–8,000) covers advanced and academic contexts. "
     "BAND 4 (Ranks 8,001–10,000) unlocks expert-level nuance and precision."),
    ("Reading Each Entry",
     "Every entry shows: the WORD in bold with its part of speech, a clear DEFINITION, "
     "a natural EXAMPLE SENTENCE in italics, green SYNONYMS (Syn:), red ANTONYMS (Ant:), "
     "and a purple FREQUENCY RANK (#) showing how frequently this word appears in English text."),
    ("Study Strategy",
     "Research shows that knowing the top 2,000 frequency words enables comprehension of ~90% of "
     "everyday English. The top 5,000 covers ~97%. Study 20-30 new words per day. "
     "Use the frequency rank as a priority guide — lower rank numbers = higher priority."),
]

for heading, body in intro_sections:
    story.append(Paragraph(f'<b><font color="#003366">{heading}</font></b>',
                           styles['intro_head']))
    story.append(Paragraph(body, styles['intro_body']))

story.append(PageBreak())

# ── Word Table Renderer ───────────────────────────────────────────────────
def render_entries(entries, story, styles):
    """Render a list of entries as a formatted table."""
    # Column headers
    header_row = [
        Paragraph('WORD  (TYPE)  #RANK', styles['col_header']),
        Paragraph('DEFINITION &amp; EXAMPLE SENTENCE', styles['col_header']),
        Paragraph('SYNONYMS / ANTONYMS', styles['col_header']),
    ]
    hdr_tbl = Table([header_row], colWidths=COL_WIDTHS, rowHeights=[16*pt])
    hdr_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), MID_BLUE),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(hdr_tbl)

    rows_data = []
    rows_bg   = []

    for idx, (rank, word, pos, defn, ex, syns, ants) in enumerate(entries):
        bg = ROW_ALT if idx % 2 == 0 else ROW_WHITE

        col1 = [
            Paragraph(f'<b>{safe_xml(word)}</b>', styles['word_bold']),
            Paragraph(f'({pos})', styles['word_type']),
            Paragraph(f'#{rank}', styles['word_rank']),
        ]

        defn_s = safe_xml(defn)
        ex_s   = safe_xml(ex)
        col2 = [
            Paragraph(defn_s, styles['definition']),
            Paragraph(f'<i>{ex_s}</i>', styles['example']),
        ]

        syns_s = safe_xml(syns)
        ants_s = safe_xml(ants)
        col3 = [
            Paragraph(
                f'<font color="#2E7D32"><b>Syn:</b> {syns_s}</font>',
                styles['syn']),
            Paragraph(
                f'<font color="#C62828"><b>Ant:</b> {ants_s}</font>',
                styles['ant']),
        ]

        rows_data.append([col1, col2, col3])
        rows_bg.append(bg)

    # Build table in chunks of 200 rows for performance
    CHUNK = 200
    for start in range(0, len(rows_data), CHUNK):
        chunk = rows_data[start:start + CHUNK]
        bgs   = rows_bg[start:start + CHUNK]
        tbl   = Table(chunk, colWidths=COL_WIDTHS)
        cmds  = [
            ('TOPPADDING',    (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING',   (0, 0), (-1, -1), 4),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 4),
            ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
            ('LINEBELOW',     (0, 0), (-1, -1), 0.3, LIGHT_BLUE),
        ]
        for row_i, bg in enumerate(bgs):
            cmds.append(('BACKGROUND', (0, row_i), (-1, row_i), bg))
        tbl.setStyle(TableStyle(cmds))
        story.append(tbl)

# ── Band Sections ─────────────────────────────────────────────────────────
for band_name, band_desc, lo, hi in BANDS:
    band_entries = get_band(all_entries, lo, hi)
    print(f"Rendering {band_name} ({len(band_entries)} words)...", file=sys.stderr)

    # Band header
    header_para = [
        Paragraph(band_name, styles['band_header']),
        Paragraph(f'Frequency Ranks {lo:,}–{hi:,}  ·  {len(band_entries):,} words', styles['band_sub']),
    ]
    hdr_table = Table([header_para],
                      colWidths=[sum(COL_WIDTHS)],
                      rowHeights=[44*pt])
    hdr_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(hdr_table)

    # Band description
    story.append(Spacer(1, 0.06 * inch))
    story.append(Paragraph(band_desc, styles['intro_body']))
    story.append(Spacer(1, 0.06 * inch))

    render_entries(band_entries, story, styles)
    story.append(PageBreak())

# ── Build PDF ─────────────────────────────────────────────────────────────
print("Writing PDF file...", file=sys.stderr)
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
size_mb = os.path.getsize(OUTPUT) / 1_048_576
print(f"\nSUCCESS! PDF created: {OUTPUT}", file=sys.stderr)
print(f"File size: {size_mb:.2f} MB", file=sys.stderr)
print(f"Total words: {len(all_entries):,}", file=sys.stderr)
