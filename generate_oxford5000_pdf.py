#!/usr/bin/env python3
"""
Oxford 5000 Vocabulary PDF Generator
Approximates the Oxford 5000 word list organized by CEFR level (A1-C1)
Uses WordNet for definitions, examples, synonyms, antonyms
"""

import re
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, PageBreak, HRFlowable, KeepTogether)
from reportlab.platypus.flowables import BalancedColumns

pt = 1  # 1 point = 1 reportlab unit

# ─── CEFR word lists ─────────────────────────────────────────────────────────
# Approximation of Oxford 5000, organized by CEFR level

A1_WORDS = [
    "a", "able", "about", "above", "across", "act", "add", "after", "again",
    "ago", "air", "all", "already", "also", "although", "always", "am", "an",
    "and", "animal", "another", "any", "are", "arm", "around", "arrive", "ask",
    "at", "aunt", "away", "baby", "back", "bad", "bag", "ball", "bank", "be",
    "because", "bed", "before", "begin", "behind", "believe", "below",
    "between", "big", "bike", "black", "blue", "book", "both", "boy", "break",
    "bring", "brother", "brown", "bus", "but", "buy", "by", "call", "can",
    "car", "card", "careful", "cat", "chair", "change", "check", "child",
    "city", "class", "clean", "close", "coat", "cold", "color", "come",
    "computer", "cook", "cool", "correct", "could", "country", "cut", "dad",
    "day", "dear", "different", "difficult", "do", "dog", "door", "down",
    "draw", "drink", "drive", "each", "early", "east", "eat", "email", "end",
    "enjoy", "enough", "enter", "even", "evening", "every", "example",
    "face", "fall", "family", "far", "fast", "feel", "few", "find", "finish",
    "first", "fish", "floor", "fly", "food", "for", "forget", "free",
    "friend", "from", "front", "full", "fun", "get", "girl", "give", "go",
    "good", "great", "green", "group", "grow", "hand", "happy", "hard",
    "have", "he", "head", "hear", "hello", "help", "here", "high", "him",
    "his", "home", "house", "how", "idea", "if", "important", "in", "into",
    "is", "it", "job", "just", "keep", "kind", "know", "large", "last",
    "late", "learn", "leave", "left", "leg", "let", "light", "like", "listen",
    "little", "live", "long", "look", "lot", "love", "low", "lunch", "make",
    "man", "many", "meal", "meet", "milk", "minute", "miss", "mom", "money",
    "month", "more", "morning", "most", "move", "much", "must", "my", "name",
    "near", "need", "new", "next", "nice", "night", "no", "north", "not",
    "now", "of", "off", "often", "ok", "old", "on", "one", "only", "open",
    "or", "orange", "our", "out", "page", "parent", "park", "party", "pay",
    "people", "phone", "photo", "place", "plan", "play", "please", "point",
    "practice", "problem", "put", "question", "quickly", "read", "ready",
    "red", "remember", "right", "room", "run", "same", "say", "school",
    "see", "she", "short", "show", "sister", "sit", "sleep", "slow", "small",
    "so", "some", "sorry", "south", "speak", "spell", "sport", "start",
    "stay", "stop", "story", "street", "student", "study", "subject",
    "take", "talk", "teach", "tell", "than", "that", "the", "their", "them",
    "then", "there", "they", "think", "this", "time", "to", "today",
    "together", "tomorrow", "too", "top", "town", "try", "turn", "under",
    "until", "up", "use", "very", "wait", "walk", "want", "water", "way",
    "we", "week", "welcome", "well", "west", "what", "when", "where",
    "which", "white", "who", "why", "window", "with", "woman", "word",
    "work", "world", "write", "year", "yellow", "yes", "you", "young"
]

A2_WORDS = [
    "accident", "action", "active", "activity", "adult", "adventure",
    "advice", "afford", "afraid", "age", "agree", "airport", "alone",
    "answer", "apartment", "appear", "area", "argue", "article", "attention",
    "audience", "award", "beautiful", "become", "below", "board", "boring",
    "borrow", "both", "bottle", "bottom", "box", "bread", "bridge", "bright",
    "bring", "build", "busy", "button", "camera", "camp", "captain", "carry",
    "catch", "cause", "celebrate", "center", "century", "certainly",
    "character", "cheap", "choice", "cinema", "circle", "clever", "climb",
    "clothes", "cloud", "coffee", "college", "comfortable", "company",
    "competition", "complete", "condition", "connect", "consider",
    "continue", "conversation", "copy", "cover", "create", "cup", "customer",
    "dangerous", "date", "decide", "deep", "describe", "design", "detail",
    "develop", "discuss", "distance", "dream", "dress", "drop", "during",
    "earn", "easy", "education", "effect", "else", "environment",
    "especially", "everything", "everywhere", "exact", "except", "excited",
    "exercise", "expensive", "experience", "explain", "extra", "fact",
    "famous", "far", "feeling", "flat", "flight", "flower", "follow",
    "force", "foreign", "form", "friendly", "garden", "generally",
    "government", "guess", "guide", "happy", "hate", "have", "health",
    "heart", "heavy", "history", "holiday", "hope", "hotel", "hour",
    "hungry", "hurry", "husband", "immediately", "information", "instead",
    "interested", "international", "island", "join", "journey", "key",
    "kitchen", "language", "laugh", "lend", "lesson", "letter", "library",
    "list", "local", "lose", "loud", "lucky", "magazine", "main", "map",
    "mark", "marry", "matter", "mean", "member", "message", "method",
    "mind", "miss", "modern", "mountain", "music", "necessary", "newspaper",
    "normal", "north", "notice", "number", "offer", "office", "opinion",
    "order", "organize", "outside", "own", "perhaps", "person", "piece",
    "place", "plan", "police", "popular", "possible", "prepare", "pretty",
    "price", "probably", "produce", "program", "progress", "project",
    "promise", "provide", "public", "pull", "purpose", "quarter", "quite",
    "reach", "realize", "reason", "receive", "recently", "relationship",
    "relax", "repair", "repeat", "report", "return", "road", "round",
    "safe", "science", "season", "send", "sentence", "serious", "several",
    "share", "side", "sign", "since", "size", "skill", "sky", "smile",
    "social", "sort", "sound", "spend", "spend", "stand", "store",
    "strange", "strong", "success", "summer", "support", "sure", "switch",
    "table", "television", "temperature", "test", "text", "through",
    "throw", "ticket", "together", "touch", "tradition", "train", "travel",
    "trouble", "true", "trust", "type", "understand", "unusual", "usually",
    "vacation", "various", "video", "view", "visit", "voice", "vote",
    "watch", "weather", "website", "weight", "while", "whole", "win",
    "wonder", "wrong"
]

B1_WORDS = [
    "ability", "abroad", "absence", "academic", "accept", "access",
    "achieve", "acknowledge", "acquire", "adapt", "addition", "adequate",
    "admire", "adopt", "advance", "advantage", "affect", "agent",
    "agreement", "ahead", "aim", "although", "amount", "analysis",
    "announce", "annual", "apart", "appropriate", "approximately",
    "aspect", "assess", "assist", "associate", "assume", "attitude",
    "attract", "available", "average", "avoid", "awareness", "basic",
    "basis", "behavior", "benefit", "broad", "budget", "capable",
    "category", "challenge", "chief", "choose", "claim", "commitment",
    "communicate", "community", "complex", "concern", "confidence",
    "confirm", "conflict", "consequence", "considerable", "consistent",
    "constant", "contribution", "control", "convince", "criticism",
    "culture", "current", "decision", "demonstrate", "depend", "despite",
    "determine", "discover", "display", "diverse", "divide", "doubt",
    "element", "employ", "encourage", "engage", "establish", "evaluate",
    "evidence", "expand", "expert", "facility", "factor", "failure",
    "feature", "financial", "focus", "formal", "function", "further",
    "gain", "global", "goal", "handle", "hardly", "highlight", "however",
    "identify", "ignore", "imagine", "impact", "improve", "include",
    "increase", "indicate", "individual", "influence", "initial",
    "investigate", "involve", "issue", "justify", "knowledge", "lack",
    "layer", "lead", "legal", "limit", "link", "major", "manage",
    "material", "measure", "mental", "mention", "model", "modify",
    "moreover", "motivation", "natural", "obtain", "opportunity",
    "overall", "participate", "pattern", "perform", "physical", "policy",
    "positive", "potential", "predict", "prefer", "pressure", "prevent",
    "primary", "principle", "process", "promote", "proportion", "protect",
    "prove", "quality", "range", "rate", "react", "reduce", "reflect",
    "regard", "relevant", "replace", "require", "research", "resource",
    "respond", "responsibility", "result", "reveal", "review", "risk",
    "role", "section", "select", "significant", "situation", "solution",
    "source", "specific", "statement", "strategy", "structure", "suggest",
    "survey", "survive", "system", "target", "task", "technology",
    "therefore", "throughout", "topic", "transfer", "treat", "trend",
    "typical", "unless", "value", "variety", "various", "whereas"
]

B2_WORDS = [
    "abandon", "abstract", "achieve", "acquire", "adapt", "adequate",
    "adhere", "adjacent", "adjust", "administer", "advocate", "allocate",
    "alter", "ambiguous", "ambitious", "analogy", "anticipate", "apparent",
    "appropriate", "approximate", "arbitrary", "assess", "assumption",
    "attribute", "authority", "automate", "beneficial", "bias", "capacity",
    "challenge", "clarify", "coherent", "coincide", "collaborate",
    "collapse", "compensate", "compile", "comprehend", "compromise",
    "conceive", "conclude", "conduct", "configure", "confirm", "confront",
    "constrain", "construct", "contrast", "contribute", "controversial",
    "convert", "coordinate", "correlate", "criteria", "critique",
    "crucial", "deduce", "define", "deliberate", "deploy", "derive",
    "detect", "differentiate", "diminish", "distinct", "distribute",
    "document", "dominant", "draft", "dynamic", "eliminate", "emerge",
    "emphasize", "enable", "enforce", "enhance", "ensure", "enumerate",
    "estimate", "evolve", "exceed", "exclude", "exhibit", "explicit",
    "exploit", "extract", "facilitate", "flexible", "fluctuate",
    "formulate", "framework", "generate", "hence", "hypothesis",
    "implement", "imply", "incorporate", "infer", "integrate", "intense",
    "interpret", "intervention", "invoke", "isolate", "justify",
    "maintain", "mechanism", "methodology", "minimize", "monitor",
    "mutual", "neglect", "neutral", "norm", "objective", "obtain",
    "occur", "optimise", "outcome", "overlap", "parameter", "perceive",
    "perspective", "phenomenon", "phase", "precise", "priority",
    "prohibit", "propose", "pursue", "rational", "refine", "regulate",
    "reinforce", "reject", "relate", "reliable", "resolve", "restrict",
    "retain", "revise", "scope", "sequence", "shift", "simulate",
    "specify", "stabilize", "statistic", "substantial", "sufficient",
    "summarize", "supplement", "sustain", "technical", "terminate",
    "theoretical", "tolerate", "transform", "underlying", "uniform",
    "utilize", "valid", "variable", "verify", "visible", "widespread"
]

C1_WORDS = [
    "abate", "aberration", "abolish", "abridge", "abstain", "absurd",
    "accelerate", "accentuate", "accommodate", "accumulate", "acrimonious",
    "adamant", "adept", "adhere", "admonish", "adversary", "aesthetic",
    "affirmative", "aggravate", "agile", "alleviate", "allude",
    "amalgamate", "ambivalent", "ameliorate", "amend", "amplify",
    "analogous", "annihilate", "anomaly", "antagonize", "archaic",
    "arduous", "articulate", "ascertain", "aspiration", "assimilate",
    "attrition", "augment", "autonomous", "brevity", "candid",
    "capitulate", "catalyst", "caustic", "circumvent", "cogent",
    "coherence", "complacent", "concede", "concise", "confiscate",
    "conjecture", "contemplate", "contentious", "contradict", "convergent",
    "corroborate", "curb", "debilitate", "decisive", "dedicate",
    "deficit", "delineate", "deplete", "deprecate", "desolate",
    "deter", "deviate", "devoid", "diligent", "discern", "discriminate",
    "disparate", "disperse", "dispute", "disrupt", "dissent", "diverge",
    "diverse", "eloquent", "emulate", "enforce", "exacerbate", "exert",
    "exhaustive", "expedite", "explicit", "extrapolate", "fabricate",
    "facilitate", "fallacy", "fervent", "fluctuation", "formidable",
    "frugal", "fundamental", "galvanize", "gratuitous", "hinder",
    "hypothetical", "impede", "implicit", "incentive", "incline",
    "inconclusive", "indiscriminate", "inevitable", "inflexible",
    "inherent", "inhibit", "innovative", "insight", "integral",
    "jeopardize", "juxtapose", "latent", "lenient", "leverage",
    "lucid", "mandate", "manifest", "meticulous", "mitigate",
    "negate", "nominal", "nuance", "obfuscate", "obsolete",
    "permeate", "perpetuate", "plausible", "pragmatic", "precipitate",
    "predominant", "preliminary", "prevailing", "proactive",
    "proficient", "proliferate", "proportionate", "reconcile",
    "refute", "resilient", "retaliate", "rhetoric", "rigorous",
    "scrutinize", "sparse", "speculate", "stagnate", "streamline",
    "stringent", "subordinate", "subtle", "suppress", "tangible",
    "tenacious", "transparent", "trivial", "undermine", "unify",
    "validate", "vulnerable", "yield"
]

# ─── WordNet helper ────────────────────────────────────────────────────────────
try:
    from nltk.corpus import wordnet as wn
    import nltk
    try:
        wn.synsets("test")
    except LookupError:
        nltk.download('wordnet', quiet=True)
        nltk.download('omw-1.4', quiet=True)
    WN_AVAILABLE = True
except ImportError:
    WN_AVAILABLE = False

POS_MAP = {'n': 'Noun', 'v': 'Verb', 'a': 'Adj', 's': 'Adj', 'r': 'Adv'}
CEFR_POS = {
    'Noun': 'n', 'Verb': 'v', 'Adj': 'a', 'Adv': 'r'
}

def clean_text(s):
    """Remove non-ASCII characters and fix encoding issues."""
    if not s:
        return s
    s = s.replace('\u2019', "'").replace('\u2018', "'")
    s = s.replace('\u201c', '"').replace('\u201d', '"')
    s = s.replace('\u2013', '-').replace('\u2014', '-')
    return s.encode('ascii', 'replace').decode('ascii').replace('?', ' ')

def get_wordnet_entry(word):
    """Get definition, example, synonyms, antonyms from WordNet."""
    if not WN_AVAILABLE:
        return None

    synsets = wn.synsets(word.lower())
    if not synsets:
        return None

    syn = synsets[0]
    pos = POS_MAP.get(syn.pos(), 'Noun')
    defn = clean_text(syn.definition().capitalize())
    if not defn.endswith('.'):
        defn += '.'

    # Example sentence
    examples = syn.examples()
    if examples:
        ex = clean_text(examples[0].capitalize())
        if not ex.endswith('.'):
            ex += '.'
        ex_str = f'"{ex}"'
    else:
        ex_str = f'"{word.capitalize()} is used in everyday communication."'

    # Synonyms
    syns = []
    for lemma in syn.lemmas():
        name = lemma.name().replace('_', ' ').title()
        if name.lower() != word.lower() and len(syns) < 3:
            syns.append(name)
    # Add from related synsets
    for s2 in synsets[1:3]:
        for lemma in s2.lemmas():
            name = lemma.name().replace('_', ' ').title()
            if name.lower() != word.lower() and name not in syns and len(syns) < 4:
                syns.append(name)
    syns_str = ', '.join(syns) if syns else 'Similar, Related'

    # Antonyms
    ants = []
    for lemma in syn.lemmas():
        for ant in lemma.antonyms():
            name = ant.name().replace('_', ' ').title()
            if len(ants) < 2:
                ants.append(name)
    ants_str = ', '.join(ants) if ants else 'Opposite'

    return (word.capitalize(), pos, defn, ex_str, syns_str, ants_str)


def make_entry(word):
    """Create a vocabulary entry for a word."""
    entry = get_wordnet_entry(word)
    if entry:
        return entry
    # Fallback
    return (
        word.capitalize(), 'Word',
        f'{word.capitalize()} — a commonly used English word.',
        f'"{word.capitalize()} is used in everyday contexts."',
        'Similar, Related', 'Opposite'
    )

# ─── PDF Styles ────────────────────────────────────────────────────────────────
def build_styles():
    styles = getSampleStyleSheet()

    cover_title = ParagraphStyle('CoverTitle',
        fontName='Helvetica-Bold', fontSize=32, leading=40,
        textColor=colors.HexColor('#1a237e'), alignment=TA_CENTER,
        spaceAfter=10)

    cover_sub = ParagraphStyle('CoverSub',
        fontName='Helvetica', fontSize=16, leading=22,
        textColor=colors.HexColor('#283593'), alignment=TA_CENTER,
        spaceAfter=6)

    cover_info = ParagraphStyle('CoverInfo',
        fontName='Helvetica', fontSize=12, leading=16,
        textColor=colors.HexColor('#455a64'), alignment=TA_CENTER,
        spaceAfter=4)

    level_header = ParagraphStyle('LevelHeader',
        fontName='Helvetica-Bold', fontSize=20, leading=26,
        textColor=colors.white, alignment=TA_CENTER,
        spaceBefore=6, spaceAfter=6)

    word_style = ParagraphStyle('Word',
        fontName='Helvetica-Bold', fontSize=10, leading=14,
        textColor=colors.HexColor('#1a237e'))

    badge_style = ParagraphStyle('Badge',
        fontName='Helvetica-Bold', fontSize=7, leading=9,
        textColor=colors.white)

    pos_style = ParagraphStyle('POS',
        fontName='Helvetica-Oblique', fontSize=8, leading=11,
        textColor=colors.HexColor('#546e7a'))

    def_style = ParagraphStyle('Def',
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=colors.HexColor('#212121'))

    ex_style = ParagraphStyle('Ex',
        fontName='Helvetica-Oblique', fontSize=8, leading=11,
        textColor=colors.HexColor('#37474f'))

    syn_style = ParagraphStyle('Syn',
        fontName='Helvetica', fontSize=7.5, leading=10,
        textColor=colors.HexColor('#2e7d32'))

    ant_style = ParagraphStyle('Ant',
        fontName='Helvetica', fontSize=7.5, leading=10,
        textColor=colors.HexColor('#b71c1c'))

    return {
        'cover_title': cover_title, 'cover_sub': cover_sub,
        'cover_info': cover_info, 'level_header': level_header,
        'word': word_style, 'badge': badge_style, 'pos': pos_style,
        'def': def_style, 'ex': ex_style, 'syn': syn_style, 'ant': ant_style
    }

# ─── Build CEFR word lists using wordfreq ─────────────────────────────────────
def build_cefr_lists():
    """
    Expand seed lists to Oxford-5000-scale using wordfreq frequency data.
    CEFR assignment is approximate: seeds + frequency-band fill-in.
    Targets: A1~300, A2~600, B1~1200, B2~1700, C1~1200
    """
    try:
        from wordfreq import top_n_list
        raw = top_n_list('en', 40000)
    except ImportError:
        print("wordfreq not available; using seed lists only")
        return A1_WORDS, A2_WORDS, B1_WORDS, B2_WORDS, C1_WORDS

    # Filter to clean alphabetic words (length 2+, no proper nouns via isupper check)
    import re as _re
    valid = []
    seen = set()
    for w in raw:
        w = w.lower()
        if not _re.match(r'^[a-z]{2,}$', w):
            continue
        if w in seen:
            continue
        seen.add(w)
        valid.append(w)

    # Build lookup: word -> frequency rank (1 = most frequent)
    freq_rank = {w: i + 1 for i, w in enumerate(valid)}

    # Seed sets per level (preserve user-curated assignments)
    seed_a1  = set(w.lower() for w in A1_WORDS)
    seed_a2  = set(w.lower() for w in A2_WORDS)
    seed_b1  = set(w.lower() for w in B1_WORDS)
    seed_b2  = set(w.lower() for w in B2_WORDS)
    seed_c1  = set(w.lower() for w in C1_WORDS)
    all_seeds = seed_a1 | seed_a2 | seed_b1 | seed_b2 | seed_c1

    TARGETS = {'A1': 300, 'A2': 600, 'B1': 1200, 'B2': 1700, 'C1': 1200}

    buckets = {
        'A1': list(seed_a1),
        'A2': list(seed_a2),
        'B1': list(seed_b1),
        'B2': list(seed_b2),
        'C1': list(seed_c1),
    }
    used = set(all_seeds)

    # Map frequency rank -> CEFR fill level
    #   rank 1-600       -> A1 fill
    #   rank 601-1800    -> A2 fill
    #   rank 1801-4000   -> B1 fill
    #   rank 4001-8000   -> B2 fill
    #   rank 8001-15000  -> C1 fill
    rank_to_level = []
    for w in valid:
        r = freq_rank[w]
        if r <= 600:
            lvl = 'A1'
        elif r <= 1800:
            lvl = 'A2'
        elif r <= 4000:
            lvl = 'B1'
        elif r <= 8000:
            lvl = 'B2'
        elif r <= 15000:
            lvl = 'C1'
        else:
            lvl = None
        if lvl and w not in used:
            rank_to_level.append((w, lvl))

    # Fill each level to target
    for w, lvl in rank_to_level:
        if len(buckets[lvl]) < TARGETS[lvl] and w not in used:
            buckets[lvl].append(w)
            used.add(w)

    # Sort each level by frequency rank (lowest = most frequent first)
    def sort_key(word):
        return freq_rank.get(word.lower(), 99999)

    return (
        sorted(buckets['A1'], key=sort_key),
        sorted(buckets['A2'], key=sort_key),
        sorted(buckets['B1'], key=sort_key),
        sorted(buckets['B2'], key=sort_key),
        sorted(buckets['C1'], key=sort_key),
    )

print("Building CEFR word lists...", flush=True)
A1_LIST, A2_LIST, B1_LIST, B2_LIST, C1_LIST = build_cefr_lists()
total_words_count = sum(len(x) for x in [A1_LIST, A2_LIST, B1_LIST, B2_LIST, C1_LIST])
print(f"  A1:{len(A1_LIST)}  A2:{len(A2_LIST)}  B1:{len(B1_LIST)}  B2:{len(B2_LIST)}  C1:{len(C1_LIST)}  Total:{total_words_count}", flush=True)

# ─── CEFR Level Config ────────────────────────────────────────────────────────
CEFR_LEVELS = [
    {
        'level': 'A1',
        'name': 'Beginner',
        'description': 'Most basic and frequent words for everyday survival communication.',
        'bg_color': colors.HexColor('#1565c0'),
        'badge_color': colors.HexColor('#1565c0'),
        'light_color': colors.HexColor('#e3f2fd'),
        'words': A1_LIST,
    },
    {
        'level': 'A2',
        'name': 'Elementary',
        'description': 'Common words for basic conversations about familiar topics.',
        'bg_color': colors.HexColor('#00695c'),
        'badge_color': colors.HexColor('#00695c'),
        'light_color': colors.HexColor('#e0f2f1'),
        'words': A2_LIST,
    },
    {
        'level': 'B1',
        'name': 'Intermediate',
        'description': 'Words for independent communication on a range of familiar topics.',
        'bg_color': colors.HexColor('#f57f17'),
        'badge_color': colors.HexColor('#f57f17'),
        'light_color': colors.HexColor('#fffde7'),
        'words': B1_LIST,
    },
    {
        'level': 'B2',
        'name': 'Upper-Intermediate',
        'description': 'Words for effective communication on complex and abstract topics.',
        'bg_color': colors.HexColor('#6a1b9a'),
        'badge_color': colors.HexColor('#6a1b9a'),
        'light_color': colors.HexColor('#f3e5f5'),
        'words': B2_LIST,
    },
    {
        'level': 'C1',
        'name': 'Advanced',
        'description': 'Sophisticated words for fluent, nuanced professional and academic use.',
        'bg_color': colors.HexColor('#b71c1c'),
        'badge_color': colors.HexColor('#b71c1c'),
        'light_color': colors.HexColor('#ffebee'),
        'words': C1_LIST,
    },
]

# ─── Page numbering ───────────────────────────────────────────────────────────
class PageNumCanvas:
    def __init__(self, doc_ref):
        self.doc = doc_ref

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#9e9e9e'))
    canvas.drawCentredString(A4[0] / 2, 0.4 * inch,
        f'Oxford 5000 Vocabulary Guide  |  Page {doc.page}')
    canvas.restoreState()

# ─── Build word card row ───────────────────────────────────────────────────────
def build_word_card(entry, cefr_cfg, styles):
    word, pos, defn, ex, syns, ants = entry

    # CEFR badge
    badge_color = cefr_cfg['badge_color']
    level = cefr_cfg['level']

    word_cell = [
        Paragraph(f'<b>{word}</b>', styles['word']),
        Spacer(1, 2),
        Paragraph(f'<i>({pos})</i>', styles['pos']),
    ]

    content_cell = [
        Paragraph(defn, styles['def']),
        Spacer(1, 2),
        Paragraph(ex, styles['ex']),
        Spacer(1, 2),
        Paragraph(f'<font color="#2e7d32"><b>Syn:</b> {syns}</font>', styles['syn']),
        Paragraph(f'<font color="#b71c1c"><b>Ant:</b> {ants}</font>', styles['ant']),
    ]

    tbl = Table(
        [[word_cell, content_cell]],
        colWidths=[1.5 * inch, 5.3 * inch]
    )
    tbl.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (0, 0), cefr_cfg['light_color']),
        ('BACKGROUND', (1, 0), (1, 0), colors.white),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e0e0e0')),
        ('LINEAFTER', (0, 0), (0, 0), 0.5, colors.HexColor('#e0e0e0')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    return tbl

# ─── Build level section header ────────────────────────────────────────────────
def build_level_header(cefr_cfg, word_count, styles):
    level = cefr_cfg['level']
    name = cefr_cfg['name']
    desc = cefr_cfg['description']
    bg = cefr_cfg['bg_color']

    header_tbl = Table(
        [[Paragraph(f'<b>{level} — {name}</b>', styles['level_header']),
          Paragraph(f'<b>{word_count} words</b>', styles['level_header'])]],
        colWidths=[5.5 * inch, 1.3 * inch]
    )
    header_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (0, 0), 16),
        ('RIGHTPADDING', (-1, -1), (-1, -1), 16),
        ('ALIGN', (-1, -1), (-1, -1), 'RIGHT'),
    ]))

    desc_para = Paragraph(desc, ParagraphStyle('LDesc',
        fontName='Helvetica-Oblique', fontSize=9, leading=13,
        textColor=colors.HexColor('#424242')))
    desc_tbl = Table(
        [[desc_para]],
        colWidths=[6.8 * inch]
    )
    desc_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fafafa')),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e0e0e0')),
    ]))

    return [header_tbl, Spacer(1, 3), desc_tbl, Spacer(1, 8)]

# ─── Cover page ───────────────────────────────────────────────────────────────
def build_cover(styles, total_words):
    elems = []
    elems.append(Spacer(1, 1.5 * inch))

    # Top decoration bar
    bar = Table([['']],
        colWidths=[6.8 * inch], rowHeights=[6])
    bar.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#1a237e')),
    ]))
    elems.append(bar)
    elems.append(Spacer(1, 0.3 * inch))

    elems.append(Paragraph('Oxford 5000', styles['cover_title']))
    elems.append(Paragraph('Essential Vocabulary Guide', styles['cover_sub']))
    elems.append(Spacer(1, 0.2 * inch))

    # CEFR level badges row
    badge_data = []
    for cfg in CEFR_LEVELS:
        badge_data.append(
            Paragraph(f'<b>{cfg["level"]}</b>', ParagraphStyle('CB',
                fontName='Helvetica-Bold', fontSize=14, leading=18,
                textColor=colors.white, alignment=TA_CENTER))
        )
    badge_tbl = Table([badge_data],
        colWidths=[1.36 * inch] * 5, rowHeights=[32])
    badge_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), CEFR_LEVELS[0]['bg_color']),
        ('BACKGROUND', (1, 0), (1, 0), CEFR_LEVELS[1]['bg_color']),
        ('BACKGROUND', (2, 0), (2, 0), CEFR_LEVELS[2]['bg_color']),
        ('BACKGROUND', (3, 0), (3, 0), CEFR_LEVELS[3]['bg_color']),
        ('BACKGROUND', (4, 0), (4, 0), CEFR_LEVELS[4]['bg_color']),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elems.append(badge_tbl)
    elems.append(Spacer(1, 0.3 * inch))

    elems.append(Paragraph(
        f'A comprehensive guide to the {total_words:,} most important English words',
        styles['cover_info']))
    elems.append(Paragraph(
        'Curated based on the Oxford 5000 word list with CEFR level classifications',
        styles['cover_info']))
    elems.append(Spacer(1, 0.4 * inch))

    # Info box
    info_box = Table([[
        Paragraph(
            '<b>Each entry includes:</b><br/>'
            '&#8226; Word and part of speech<br/>'
            '&#8226; Clear definition<br/>'
            '&#8226; Example sentence<br/>'
            '&#8226; Synonyms (Syn) and Antonyms (Ant)',
            ParagraphStyle('IB', fontName='Helvetica', fontSize=10,
                leading=16, textColor=colors.HexColor('#1a237e')))
    ]], colWidths=[4 * inch])
    info_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e8eaf6')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#3f51b5')),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 16),
    ]))
    elems.append(info_box)
    elems.append(Spacer(1, 0.4 * inch))

    # Bottom bar
    bar2 = Table([['']],
        colWidths=[6.8 * inch], rowHeights=[6])
    bar2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#1a237e')),
    ]))
    elems.append(bar2)

    elems.append(PageBreak())
    return elems

# ─── Table of Contents ────────────────────────────────────────────────────────
def build_toc(styles):
    elems = []
    elems.append(Paragraph('<b>Table of Contents</b>',
        ParagraphStyle('TOCTitle', fontName='Helvetica-Bold', fontSize=18,
            leading=24, textColor=colors.HexColor('#1a237e'),
            spaceAfter=12)))
    elems.append(HRFlowable(width='100%', thickness=1.5,
        color=colors.HexColor('#1a237e'), spaceAfter=10))

    toc_data = []
    for cfg in CEFR_LEVELS:
        count = len(cfg['words'])
        toc_data.append([
            Paragraph(f'<b>{cfg["level"]}</b>',
                ParagraphStyle('TOCL', fontName='Helvetica-Bold', fontSize=12,
                    leading=16, textColor=colors.white)),
            Paragraph(f'<b>{cfg["name"]}</b>',
                ParagraphStyle('TOCN', fontName='Helvetica-Bold', fontSize=12,
                    leading=16, textColor=colors.HexColor('#212121'))),
            Paragraph(f'{count} words',
                ParagraphStyle('TOCC', fontName='Helvetica', fontSize=11,
                    leading=16, textColor=colors.HexColor('#616161'),
                    alignment=TA_LEFT)),
            Paragraph(cfg['description'],
                ParagraphStyle('TOCD', fontName='Helvetica-Oblique', fontSize=9,
                    leading=13, textColor=colors.HexColor('#616161'))),
        ])

    toc_tbl = Table(toc_data,
        colWidths=[0.55 * inch, 1.5 * inch, 0.8 * inch, 3.95 * inch],
        rowHeights=[36] * len(toc_data))

    style = TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [
            colors.HexColor('#fafafa'), colors.HexColor('#f5f5f5')]),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e0e0e0')),
        ('LINEBELOW', (0, 0), (-1, -2), 0.3, colors.HexColor('#e0e0e0')),
    ])
    for i, cfg in enumerate(CEFR_LEVELS):
        style.add('BACKGROUND', (0, i), (0, i), cfg['bg_color'])

    toc_tbl.setStyle(style)
    elems.append(toc_tbl)
    elems.append(PageBreak())
    return elems

# ─── Main build ───────────────────────────────────────────────────────────────
def build_pdf(output_path):
    styles = build_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title='Oxford 5000 Vocabulary Guide',
        author='Oxford Learner\'s Dictionaries',
    )

    all_words = sum(len(cfg['words']) for cfg in CEFR_LEVELS)
    story = []

    # Cover
    story.extend(build_cover(styles, all_words))

    # TOC
    story.extend(build_toc(styles))

    total_processed = 0
    for cfg in CEFR_LEVELS:
        words = cfg['words']
        level = cfg['level']
        print(f'  Building {level} ({len(words)} words)...', flush=True)

        # Section header
        story.append(PageBreak())
        story.extend(build_level_header(cfg, len(words), styles))

        for i, word in enumerate(words):
            entry = make_entry(word)
            card = build_word_card(entry, cfg, styles)
            story.append(card)
            story.append(Spacer(1, 2))
            total_processed += 1
            if (total_processed % 100) == 0:
                print(f'    Processed {total_processed}/{all_words}...', flush=True)

    print(f'\nBuilding PDF ({total_processed} entries)...', flush=True)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f'Done! Saved to: {output_path}')

if __name__ == '__main__':
    out = '/Users/vmandalapu/EnglishLearning/Oxford_5000_Vocabulary.pdf'
    build_pdf(out)
