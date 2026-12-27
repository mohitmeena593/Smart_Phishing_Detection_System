import os
import sys
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ==============================================================================
# COLOR PALETTE DEFINITIONS (RAJASTHAN POLICE THEME + CYBERSECURITY NAVY & KHAKI)
# ==============================================================================
BG_DARK = RGBColor(11, 20, 38)          # #0B1426 Deep Navy Blue Primary
CARD_BG = RGBColor(18, 30, 54)          # #121E36 Dark Slate Container
CARD_BG_2 = RGBColor(25, 40, 72)        # #192848 Slightly Lighter Container
CARD_BORDER = RGBColor(42, 65, 105)     # #2A4169 Muted Border
CARD_BORDER_KHAKI = RGBColor(194, 166, 73) # #C2A649 Police Khaki Accent
CARD_BORDER_CYAN = RGBColor(0, 200, 235)   # #00C8EB Subtle Cyber Highlight

KHAKI = RGBColor(212, 175, 55)          # #D4AF37 Refined Police Khaki
KHAKI_MUTED = RGBColor(180, 155, 75)    # #B49B4B Muted Khaki
SAFFRON = RGBColor(245, 130, 32)        # #F58220 Restrained Saffron Accent
CYAN = RGBColor(0, 200, 235)            # #00C8EB Subtle Cybersecurity Highlight
GREEN = RGBColor(16, 185, 129)          # #10B981 Verified / Safe Green
RED = RGBColor(239, 68, 68)             # #EF4444 Malicious / Critical Red
YELLOW = RGBColor(245, 158, 11)         # #F59E0B Warning / High Amber

TEXT_WHITE = RGBColor(255, 255, 255)    # #FFFFFF Primary White
TEXT_LIGHT = RGBColor(226, 232, 240)    # #E2E8F0 High Contrast Text
TEXT_MUTED = RGBColor(148, 163, 184)    # #94A3B8 Secondary Explanatory Text
TEXT_DIM = RGBColor(100, 116, 139)      # #64748B Metadata / Footers

FONT_HEADING = "Trebuchet MS"
FONT_BODY = "Calibri"
FONT_MONO = "Consolas"

def create_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_slide_background(slide):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()
    return bg

def add_header(slide, category, title, subtitle):
    # Police Event Pill Badge
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(5.0), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(14, 24, 46)
    pill.line.color.rgb = KHAKI
    pill.line.width = Pt(1)
    
    tf_p = pill.text_frame
    tf_p.word_wrap = True
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_badge = tf_p.paragraphs[0]
    p_badge.text = f" RAJASTHAN POLICE HACKATHON 2026 | {category.upper()}"
    p_badge.font.name = FONT_HEADING
    p_badge.font.size = Pt(9.5)
    p_badge.font.bold = True
    p_badge.font.color.rgb = KHAKI

    # Title & Subtitle Box
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(11.733), Inches(1.05))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p_title = tf.paragraphs[0]
    p_title.text = title
    p_title.font.name = FONT_HEADING
    p_title.font.size = Pt(21)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE
    p_title.space_after = Pt(2)
    
    p_sub = tf.add_paragraph()
    p_sub.text = subtitle
    p_sub.font.name = FONT_BODY
    p_sub.font.size = Pt(11.5)
    p_sub.font.color.rgb = KHAKI

def add_footer(slide, slide_num):
    # Separator Line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.05), Inches(11.733), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = CARD_BORDER
    line.line.fill.background()

    # Footer Text Left
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(7.08), Inches(9.8), Inches(0.35))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Rajasthan Police Hackathon 2026 • PS01: Cyber Fraud, Phishing & Malicious Apps • Apex University, Jaipur"
    p.font.name = FONT_BODY
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_DIM

    # Footer Slide Number Right
    txBox2 = slide.shapes.add_textbox(Inches(10.8), Inches(7.08), Inches(1.733), Inches(0.35))
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    p2.text = f"Slide {slide_num} of 13"
    p2.font.name = FONT_BODY
    p2.font.size = Pt(9)
    p2.font.bold = True
    p2.font.color.rgb = KHAKI

def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER, border_width=1):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(border_width)
    else:
        card.line.fill.background()
    return card

def add_stat_box(slide, left, top, width, height, number_str, label_str, subtext_str, num_color=KHAKI):
    card = add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER)
    txBox = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.12), width - Inches(0.3), height - Inches(0.24))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p_num = tf.paragraphs[0]
    p_num.text = number_str
    p_num.font.name = FONT_HEADING
    p_num.font.size = Pt(21)
    p_num.font.bold = True
    p_num.font.color.rgb = num_color
    p_num.space_after = Pt(2)

    p_lbl = tf.add_paragraph()
    p_lbl.text = label_str
    p_lbl.font.name = FONT_HEADING
    p_lbl.font.size = Pt(10.5)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = TEXT_WHITE
    p_lbl.space_after = Pt(2)

    p_sub = tf.add_paragraph()
    p_sub.text = subtext_str
    p_sub.font.name = FONT_BODY
    p_sub.font.size = Pt(9)
    p_sub.font.color.rgb = TEXT_MUTED
    return card

# ==============================================================================
# SLIDE BUILDERS (1 TO 13)
# ==============================================================================

def build_slide_1(prs):
    """Slide 1: Title and Team"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)

    # Left Decorative Police Accent Bars (Khaki & Navy)
    b1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.6), Inches(0.22), Inches(5.8))
    b1.fill.solid()
    b1.fill.fore_color.rgb = KHAKI
    b1.line.fill.background()

    b2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.08), Inches(0.6), Inches(0.08), Inches(5.8))
    b2.fill.solid()
    b2.fill.fore_color.rgb = SAFFRON
    b2.line.fill.background()

    # Event Header Badge
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.4), Inches(0.65), Inches(6.8), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(16, 26, 48)
    pill.line.color.rgb = KHAKI
    pill.line.width = Pt(1.2)
    tf_p = pill.text_frame
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_ev = tf_p.paragraphs[0]
    p_ev.text = " RAJASTHAN POLICE HACKATHON 2026  •  PROBLEM STATEMENT: PS01"
    p_ev.font.name = FONT_HEADING
    p_ev.font.size = Pt(10.5)
    p_ev.font.bold = True
    p_ev.font.color.rgb = KHAKI

    # Title & Subtitle
    txBox = slide.shapes.add_textbox(Inches(1.4), Inches(1.2), Inches(11.0), Inches(2.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    p_t1 = tf.paragraphs[0]
    p_t1.text = "SMART PHISHING\nDETECTION SYSTEM"
    p_t1.font.name = FONT_HEADING
    p_t1.font.size = Pt(38)
    p_t1.font.bold = True
    p_t1.font.color.rgb = TEXT_WHITE
    p_t1.space_after = Pt(8)

    p_t2 = tf.add_paragraph()
    p_t2.text = "A Multi-Layer Approach to Phishing Detection and Digital Fraud Prevention"
    p_t2.font.name = FONT_BODY
    p_t2.font.size = Pt(15)
    p_t2.font.bold = True
    p_t2.font.color.rgb = KHAKI

    # 4 Highlights Grid
    highlights = [
        ("🛡️ 6-Layer Defence-in-Depth", "Lexical, network, ML, threat intel, composite scoring & local XAI"),
        ("⚡ 25 Structural & Lexical Vectors", "Zero train-serve skew; entropy, Punycode & brand analysis"),
        ("🧠 Scikit-Learn Random Forest", "99.58% Test Accuracy, 0.0% False Positive Rate on unseen split"),
        ("🔒 100% Sovereign Local Explainability", "Local Ollama LLM triage with deterministic rule fallback")
    ]
    card_w = Inches(5.35)
    card_h = Inches(0.9)
    for i, (title_h, desc_h) in enumerate(highlights):
        col = i % 2
        row = i // 2
        left = Inches(1.4) + col * (card_w + Inches(0.3))
        top = Inches(3.65) + row * (card_h + Inches(0.18))
        c = add_card(slide, left, top, card_w, card_h, bg_color=CARD_BG, border_color=CARD_BORDER_KHAKI if i==0 else CARD_BORDER)
        
        tx = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.1), card_w - Inches(0.3), card_h - Inches(0.2))
        tf_h = tx.text_frame
        tf_h.word_wrap = True
        p1 = tf_h.paragraphs[0]
        p1.text = title_h
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE
        p1.space_after = Pt(2)
        
        p2 = tf_h.add_paragraph()
        p2.text = desc_h
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_MUTED

    # Compact, Elegant Team Box (All 4 Members)
    t_card = add_card(slide, Inches(1.4), Inches(5.8), Inches(11.0), Inches(1.0), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI, border_width=1.2)
    tx_team = slide.shapes.add_textbox(Inches(1.6), Inches(5.88), Inches(10.6), Inches(0.85))
    tf_team = tx_team.text_frame
    tf_team.word_wrap = True

    p_lead = tf_team.paragraphs[0]
    p_lead.text = "TEAM LEADER:  Mohit Meena"
    p_lead.font.name = FONT_HEADING
    p_lead.font.size = Pt(12)
    p_lead.font.bold = True
    p_lead.font.color.rgb = KHAKI
    p_lead.space_after = Pt(2)

    p_members = tf_team.add_paragraph()
    p_members.text = "TEAM MEMBERS:  Madhusudan Sharma   •   Kalpit Kumawat   •   Mukul Rathore"
    p_members.font.name = FONT_HEADING
    p_members.font.size = Pt(10.5)
    p_members.font.bold = True
    p_members.font.color.rgb = TEXT_WHITE
    p_members.space_after = Pt(2)

    p_inst = tf_team.add_paragraph()
    p_inst.text = "Institution: Apex University, Jaipur, Rajasthan, India   •   Course: BCA Cyber Security"
    p_inst.font.name = FONT_BODY
    p_inst.font.size = Pt(9.5)
    p_inst.font.color.rgb = TEXT_MUTED

def build_slide_2(prs):
    """Slide 2: Problem Overview"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "PROBLEM OVERVIEW", "The Escalating Phishing & Cyber Fraud Threat Landscape", 
               "How deceptive communication, fraudulent web infrastructure, and malicious apps victimize citizens across Rajasthan")

    # 4 Stat Boxes Across Top
    box_w = Inches(2.78)
    box_h = Inches(1.25)
    y_top = Inches(1.85)

    add_stat_box(slide, Inches(0.8), y_top, box_w, box_h, "77,769", "Complaints in Rajasthan (2023)", 
                 "Financial cyber fraud complaints via 1930 Helpline & NCRP (MHA Data)", RED)
    add_stat_box(slide, Inches(3.78), y_top, box_w, box_h, "₹354 Crore", "Financial Losses Reported", 
                 "Lost by Rajasthan citizens in 2023 to digital fraud (~₹35,392 Lakhs)", YELLOW)
    add_stat_box(slide, Inches(6.76), y_top, box_w, box_h, "68.9%", "Cybercrimes are Fraud", 
                 "Nationally, 68.9% of registered cyber offenses are fraud-driven (NCRB 2023)", KHAKI)
    add_stat_box(slide, Inches(9.74), y_top, box_w, box_h, "₹39.34 Cr", "Frozen via Early Triage", 
                 "Rapid 1930 helpline triage enabled police lien across 20,899 cases in Rajasthan", GREEN)

    # Victim Encounter Visual Scenario (Horizontal Process Cards)
    y_proc = Inches(3.3)
    p_w = Inches(2.78)
    p_h = Inches(2.2)

    stages = [
        ("1. Social Engineering Lure", SAFFRON, [
            "Mass SMS/WhatsApp message sent with fake urgency.",
            "Examples: 'Electricity disconnected within 2 hrs' or 'SBI Account KYC suspended'.",
            "Victim rushed into acting before verifying."
        ]),
        ("2. Deceptive Transmission", KHAKI, [
            "Deceptive link (shortened or typo-squatted URL) delivered to victim's mobile device.",
            "May prompt direct link visit or malicious APK download (.apk via WhatsApp)."
        ]),
        ("3. Spoofed Infrastructure", CYAN, [
            "Hyper-realistic clone of bank or government portal.",
            "Deceptive SSL/TLS certificate installed (Padlock icon appears 'secure').",
            "Punycode/subdomain deception hides true host."
        ]),
        ("4. Compromise & Siphoning", RED, [
            "Victim submits net-banking credentials and live OTPs.",
            "Immediate unauthorized funds transfer via UPI.",
            "Mule account layering before victim detects loss."
        ])
    ]

    for i, (st_title, st_col, st_bullets) in enumerate(stages):
        x = Inches(0.8) + i * (p_w + Inches(0.2))
        add_card(slide, x, y_proc, p_w, p_h, bg_color=CARD_BG, border_color=st_col, border_width=1.2)
        tx = slide.shapes.add_textbox(x + Inches(0.12), y_proc + Inches(0.12), p_w - Inches(0.24), p_h - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = st_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = st_col
        p1.space_after = Pt(4)

        for b in st_bullets:
            p = tf.add_paragraph()
            p.text = f"• {b}"
            p.font.name = FONT_BODY
            p.font.size = Pt(9)
            p.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(2)

    # Bottom Callout: Why Static Defenses Fail
    bot_card = add_card(slide, Inches(0.8), Inches(5.65), Inches(11.733), Inches(1.25), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI)
    tx_b = slide.shapes.add_textbox(Inches(1.0), Inches(5.72), Inches(11.333), Inches(1.1))
    tf_b = tx_b.text_frame
    tf_b.word_wrap = True

    pb1 = tf_b.paragraphs[0]
    pb1.text = "WHY TRADITIONAL STATIC DEFENSES FAIL IN PRACTICE:"
    pb1.font.name = FONT_HEADING
    pb1.font.size = Pt(10.5)
    pb1.font.bold = True
    pb1.font.color.rgb = KHAKI
    pb1.space_after = Pt(2)

    pb2 = tf_b.add_paragraph()
    pb2.text = "1. Static Blacklist Latency: Phishing domains operate for an average lifespan of only 4–12 hours before rotating infrastructure. Traditional blacklists update too late.\n2. The 'HTTPS Padlock' Fallacy: Over 83% of active phishing sites now deploy valid SSL certificates from free CAs; citizens falsely believe encryption equals safety.\n3. Human Vulnerability: Awareness campaigns alone cannot stop sophisticated social engineering. Automated, evidence-based pre-click triage is essential."
    pb2.font.name = FONT_BODY
    pb2.font.size = Pt(9.5)
    pb2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 2)

def build_slide_3(prs):
    """Slide 3: PS01 Problem Statement"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "PROBLEM STATEMENT ALIGNMENT", "Addressing Rajasthan Police Hackathon PS01", 
               "Comprehensive coverage of threat categories defined in PS01: Cyber Fraud, Phishing & Malicious Apps")

    # 4 Threat Categories Cards (2x2 Grid)
    c_w = Inches(5.76)
    c_h = Inches(2.35)
    y_pos = Inches(1.85)

    categories = [
        ("1. Phishing Messages & Deceptive URLs", RED, [
            ("Threat Nature:", "SMS smishing, WhatsApp lures, QR-code phishing (quishing), and typo-squatted URLs."),
            ("Attacker Objective:", "Coerce victims into clicking links leading to spoofed portals or initiating unauthorized UPI requests."),
            ("PS01 Requirement:", "Unified platform capable of parsing message content, extracting embedded URLs, assessing risk levels, and providing clear supporting reasons.")
        ]),
        ("2. Fraudulent & Cloned Websites", SAFFRON, [
            ("Threat Nature:", "Counterfeit banking portals, fake electricity/utility bill portals, and fake government schemes."),
            ("Attacker Objective:", "Harvest net-banking credentials, credit card details, Aadhaar numbers, and live OTPs."),
            ("PS01 Requirement:", "Deep inspection of domain reputation, SSL certificate authenticity, redirection hops, and brand impersonation markers.")
        ]),
        ("3. Fake Loan & Investment Applications", YELLOW, [
            ("Threat Nature:", "Predatory instant-loan apps, illicit high-yield investment platforms, and fake trading apps."),
            ("Attacker Objective:", "Extortion via contact harvesting, aggressive harassment, and siphoning personal funds."),
            ("PS01 Requirement:", "Triage app-store / APK distribution links; extract developer metadata, destination endpoints, and permissions.")
        ]),
        ("4. Ponzi, MLM & Illegal Betting Scams", KHAKI, [
            ("Threat Nature:", "Telegram/WhatsApp task-based part-time job frauds, multi-level marketing pyramid scams, and illegal betting portals."),
            ("Attacker Objective:", "Layer victim funds across distributed mule bank accounts and UPI IDs across state lines."),
            ("PS01 Requirement:", "Searchable database to cross-reference reported identifiers (domains, phone numbers, UPI IDs) across cases.")
        ])
    ]

    for i, (cat_title, cat_col, cat_bullets) in enumerate(categories):
        col = i % 2
        row = i // 2
        x = Inches(0.8) + col * (c_w + Inches(0.2))
        y = y_pos + row * (c_h + Inches(0.2))

        add_card(slide, x, y, c_w, c_h, bg_color=CARD_BG, border_color=cat_col, border_width=1.2)
        tx = slide.shapes.add_textbox(x + Inches(0.18), y + Inches(0.12), c_w - Inches(0.36), c_h - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = cat_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = cat_col
        p1.space_after = Pt(4)

        for b_lbl, b_val in cat_bullets:
            p = tf.add_paragraph()
            p.text = f"• {b_lbl} "
            p.font.name = FONT_BODY
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = TEXT_WHITE
            run = p.add_run()
            run.text = b_val
            run.font.bold = False
            run.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(3)

    # Bottom Summary Callout
    bot_card = add_card(slide, Inches(0.8), Inches(6.1), Inches(11.733), Inches(0.75), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI)
    tx_sc = slide.shapes.add_textbox(Inches(1.0), Inches(6.15), Inches(11.333), Inches(0.65))
    tf_sc = tx_sc.text_frame
    tf_sc.word_wrap = True
    psc1 = tf_sc.paragraphs[0]
    psc1.text = "PS01 24-HOUR EVALUATION SCOPE & OUR TECHNICAL COMMITMENT:"
    psc1.font.name = FONT_HEADING
    psc1.font.size = Pt(10)
    psc1.font.bold = True
    psc1.font.color.rgb = KHAKI

    psc2 = tf_sc.add_paragraph()
    psc2.text = "Our system delivers verified message and URL triage with evidence-backed risk levels today, while establishing a modular architecture to expand into full APK decompilation and identifier cross-referencing."
    psc2.font.name = FONT_BODY
    psc2.font.size = Pt(9.5)
    psc2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 3)

def build_slide_4(prs):
    """Slide 4: Proposed Solution"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "SOLUTION OVERVIEW", "Smart Phishing Detection System", 
               "A multi-signal triage engine designed to inspect suspicious links, messages, and communication")

    # One-Sentence Definition Callout Card
    def_card = add_card(slide, Inches(0.8), Inches(1.85), Inches(11.733), Inches(0.9), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI, border_width=1.5)
    tx_def = slide.shapes.add_textbox(Inches(1.0), Inches(1.95), Inches(11.333), Inches(0.7))
    tf_def = tx_def.text_frame
    tf_def.word_wrap = True
    p_def = tf_def.paragraphs[0]
    p_def.text = "CORE SYSTEM DEFINITION:"
    p_def.font.name = FONT_HEADING
    p_def.font.size = Pt(11)
    p_def.font.bold = True
    p_def.font.color.rgb = KHAKI
    
    p_def2 = tf_def.add_paragraph()
    p_def2.text = "“A multi-layer security system that analyses suspicious digital content, identifies relevant risk indicators and presents understandable risk assessments.”"
    p_def2.font.name = FONT_BODY
    p_def2.font.size = Pt(13.5)
    p_def2.font.bold = True
    p_def2.font.color.rgb = TEXT_WHITE

    # Two Structured Cards: Current Verified vs Planned Capabilities
    c_w = Inches(5.76)
    c_h = Inches(3.9)
    y_pos = Inches(2.95)

    # Card 1: Verified Capabilities
    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=GREEN, border_width=1.2)
    tx_ver = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(0.15), c_w - Inches(0.4), c_h - Inches(0.3))
    tf_ver = tx_ver.text_frame
    tf_ver.word_wrap = True

    pv1 = tf_ver.paragraphs[0]
    pv1.text = "Currently Implemented & Verified Capabilities"
    pv1.font.name = FONT_HEADING
    pv1.font.size = Pt(13)
    pv1.font.bold = True
    pv1.font.color.rgb = GREEN
    pv1.space_after = Pt(6)

    ver_items = [
        ("Multi-Layer URL Analysis:", "Extracts 25 numerical features, Shannon entropy, Punycode homoglyphs, brand spoofing against 24 brands, and suspicious TLDs."),
        ("Deterministic Network Probing:", "Live socket DNS resolution, SSL/TLS handshake & cert validity, cert expiration audit, and hop-by-hop redirect tracing."),
        ("Calibrated Machine Learning:", "Random Forest (120 trees) trained on 12,000 PhiUSIIL URLs; yields calibrated probability P(Phishing)."),
        ("Multi-Modal Triage Modules:", "Dedicated SMS/WhatsApp urgency & scam pattern scanner + Email display-name spoofing and SPF/DKIM header analyzer."),
        ("Local Sovereign Explainability:", "Local Ollama LLM triages findings without cloud exposure; seamless deterministic rule fallback when offline."),
        ("Security Perimeter & Audit:", "Strict SSRF protection blocking private IPs/cloud metadata + SQLite audit history with privacy data masking.")
    ]

    for lbl, val in ver_items:
        p = tf_ver.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(3)

    # Card 2: Planned Capabilities (Honest Roadmap)
    add_card(slide, Inches(6.76), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=KHAKI, border_width=1.2)
    tx_plan = slide.shapes.add_textbox(Inches(6.96), y_pos + Inches(0.15), c_w - Inches(0.4), c_h - Inches(0.3))
    tf_plan = tx_plan.text_frame
    tf_plan.word_wrap = True

    pp1 = tf_plan.paragraphs[0]
    pp1.text = "Planned & Proposed PS01 Enhancements"
    pp1.font.name = FONT_HEADING
    pp1.font.size = Pt(13)
    pp1.font.bold = True
    pp1.font.color.rgb = KHAKI
    pp1.space_after = Pt(6)

    plan_items = [
        ("Dedicated Android APK Sandbox:", "Static and dynamic analysis of .apk files: AndroidManifest decompilation, permission abuse, and C2 endpoint extraction."),
        ("Payment Identifier Extraction:", "Automated regex & OCR parsing of UPI IDs (e.g. @ybl, @paytm), bank account numbers, and IFSC codes from messages/images."),
        ("Automated Investigation Reports:", "Generation of court-ready, downloadable PDF forensic dossiers complete with timestamped evidence chains and IP lookups."),
        ("Identifier Cross-Referencing:", "Correlating recurring phone numbers, domains, and UPI IDs across multiple independent citizen reports to identify syndicates."),
        ("Browser Extension (Phase 2):", "Real-time pre-click protection overlay warning users before credentials are typed on unverified portals."),
        ("Authorized Police Integration:", "Explored data exchange with 1930 / CCTNS workflows subject to official authorization and compliance.")
    ]

    for lbl, val in plan_items:
        p = tf_plan.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(3)

    add_footer(slide, 4)

def build_slide_5(prs):
    """Slide 5: User Workflow"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "USER WORKFLOW", "System User & Decision Workflow", 
               "From initial submission to evidence-grounded risk assessment, transparent explanation, and safe citizen guidance")

    # 6-Stage Linear Workflow Diagram (6 Connected Cards)
    w_card = Inches(1.84)
    h_card = Inches(3.6)
    y_pos = Inches(1.85)

    stages = [
        ("1. Input", KHAKI, [
            ("Action:", "User submits digital artifact via portal."),
            ("Supported Modalities:", "• Suspicious URL\n• SMS / WhatsApp text\n• Email headers & body"),
            ("Design:", "Zero barrier to entry for non-technical citizens.")
        ]),
        ("2. Validation", RED, [
            ("Action:", "Strict security perimeter screening."),
            ("SSRF Guard:", "Blocks RFC 1918 private ranges, loopback, and cloud metadata."),
            ("Normalization:", "Decodes Punycode, removes deceptive credentials.")
        ]),
        ("3. Security Analysis", CYAN, [
            ("Action:", "Multi-signal inspection execution."),
            ("Parallel Vectors:", "• 25 Lexical features\n• Live socket TLS/DNS\n• Random Forest ML\n• Threat feed signatures"),
            ("Latency:", "<1.5 seconds average.")
        ]),
        ("4. Risk Assessment", YELLOW, [
            ("Action:", "Evidence-weighted score aggregation."),
            ("Scoring Scale:", "0 to 100 Risk Score."),
            ("Classifications:", "• Low (<35)\n• Medium (35-69)\n• High (70-89)\n• Critical (90-100)\n• Inconclusive (DNS fail)")
        ]),
        ("5. Evidence & XAI", GREEN, [
            ("Action:", "Transparent explanation synthesis."),
            ("Local Ollama:", "Plain-language summary of verified indicators."),
            ("Dual-Mode:", "100% deterministic fallback if offline."),
            ("Zero Hallucinations:", "Grounded in evidence only.")
        ]),
        ("6. User Action", KHAKI, [
            ("Action:", "Empowered citizen decision."),
            ("Safety Guidance:", "• 'Do not submit OTP'\n• 'Official URL is sbi.co.in'\n• 'Call 1930 Helpline'"),
            ("Outcome:", "Prevents financial loss before transaction.")
        ])
    ]

    for i, (st_name, st_col, st_points) in enumerate(stages):
        x = Inches(0.8) + i * (w_card + Inches(0.14))
        add_card(slide, x, y_pos, w_card, h_card, bg_color=CARD_BG, border_color=st_col, border_width=1.2)
        
        tx = slide.shapes.add_textbox(x + Inches(0.1), y_pos + Inches(0.12), w_card - Inches(0.2), h_card - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = st_name
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = st_col
        p1.space_after = Pt(6)

        for p_lbl, p_val in st_points:
            p = tf.add_paragraph()
            p.text = f"{p_lbl} "
            p.font.name = FONT_BODY
            p.font.size = Pt(9)
            p.font.bold = True
            p.font.color.rgb = TEXT_WHITE
            run = p.add_run()
            run.text = p_val
            run.font.bold = False
            run.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(4)

    # Bottom Principle Box
    b_card = add_card(slide, Inches(0.8), Inches(5.7), Inches(11.733), Inches(1.2), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI)
    tx_bp = slide.shapes.add_textbox(Inches(1.0), Inches(5.78), Inches(11.333), Inches(1.05))
    tf_bp = tx_bp.text_frame
    tf_bp.word_wrap = True

    pbp1 = tf_bp.paragraphs[0]
    pbp1.text = "CORE DECISION PRINCIPLE: EVIDENCE-GROUNDED ASSESSMENT WITHOUT FALSE CERTAINTY"
    pbp1.font.name = FONT_HEADING
    pbp1.font.size = Pt(10.5)
    pbp1.font.bold = True
    pbp1.font.color.rgb = KHAKI
    pbp1.space_after = Pt(2)

    pbp2 = tf_bp.add_paragraph()
    pbp2.text = "1. Inconclusive Handling: If public DNS records cannot be resolved and no lexical anomalies exist, the system returns 'Inconclusive' — it never assumes a website is safe.\n2. Transparent Reasoning: Every risk score is directly traceable to concrete indicators (e.g., brand mismatch, expired certificate, high entropy) rather than an opaque black-box number.\n3. Citizen Empowerment: Demystifies technical deception so citizens learn to recognize deceptive patterns in future communications."
    pbp2.font.name = FONT_BODY
    pbp2.font.size = Pt(9.5)
    pbp2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 5)

def build_slide_6(prs):
    """Slide 6: Technical Architecture"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "TECHNICAL ARCHITECTURE", "Modular, Sovereign & Extensible System Design", 
               "Verified full-stack implementation using open-source technologies ensuring complete data sovereignty and zero vendor lock-in")

    # 3-Tier Architecture Diagram (3 Columns)
    t_w = Inches(3.78)
    t_h = Inches(4.9)
    y_pos = Inches(1.85)

    tiers = [
        ("Tier 1: Client & User Interface", CYAN, [
            ("Core Framework:", "React 18, TypeScript, Vite, Tailwind CSS"),
            ("Design Aesthetic:", "Clean, dark cyber-themed interface with high contrast and readable typography"),
            ("Implemented Modules:", "• URL Scanner (Single URL Deep Inspection)\n• Message Scanner (SMS & WhatsApp Triage)\n• Email Analyzer (Header & Spoofing Audit)\n• Audit History (Searchable Case Records)\n• Settings Modal (Model Switcher & Config)"),
            ("Security Controls:", "Zero third-party tracking scripts; relative path builds supporting sandboxed offline deployments.")
        ]),
        ("Tier 2: Backend & Security Perimeter", KHAKI, [
            ("API Gateway:", "FastAPI (Python 3.14) + Uvicorn Async Gateway"),
            ("Perimeter Defense:", "Strict RFC 1918, loopback & cloud metadata filter using Python 'ipaddress' module"),
            ("DoS Protection:", "Enforces 1MB maximum payload body limit"),
            ("Core Micro-Services:", "• Feature Extractor: 25 numerical/lexical features\n• Security Prober: Socket TLS & Async DNS resolver\n• ML Detector: Scikit-Learn Random Forest pipeline\n• Threat Intel: In-memory cache + Safe Browsing\n• Risk Engine: 0-100 Evidence-weighted scoring\n• Ollama Client: Async HTTP IPC with local LLM")
        ]),
        ("Tier 3: Storage & Intelligence Tier", SAFFRON, [
            ("Database Layer:", "SQLite via 'aiosqlite' async connection pool"),
            ("Privacy By Design:", "Default masking ('is_masked=1') for sensitive message and email text stored in history"),
            ("Database Indexes:", "Optimized on 'scan_type', 'risk_level', and 'created_at' for sub-millisecond audit queries"),
            ("Serialized ML Engine:", "Joblib pipeline ('model.joblib') with metadata schema ('model_metadata.json')"),
            ("Local AI Inference:", "Ollama Local Daemon (127.0.0.1:11434) running Llama 3.2 3B or Phi-3 Mini locally")
        ])
    ]

    for i, (t_title, t_col, items) in enumerate(tiers):
        left_pos = Inches(0.8) + i * (t_w + Inches(0.2))
        add_card(slide, left_pos, y_pos, t_w, t_h, bg_color=CARD_BG, border_color=t_col, border_width=1.2)
        
        tx = slide.shapes.add_textbox(left_pos + Inches(0.2), y_pos + Inches(0.18), t_w - Inches(0.4), t_h - Inches(0.36))
        tf = tx.text_frame
        tf.word_wrap = True

        p_h = tf.paragraphs[0]
        p_h.text = t_title
        p_h.font.name = FONT_HEADING
        p_h.font.size = Pt(13)
        p_h.font.bold = True
        p_h.font.color.rgb = t_col
        p_h.space_after = Pt(8)

        for l_lbl, l_val in items:
            p = tf.add_paragraph()
            p.text = f"{l_lbl} "
            p.font.name = FONT_BODY
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = TEXT_WHITE
            
            run = p.add_run()
            run.text = l_val
            run.font.bold = False
            run.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(6)

    add_footer(slide, 6)

def build_slide_7(prs):
    """Slide 7: Multi-Layer Detection"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "DETECTION METHODOLOGY", "Multi-Layer Defence-in-Depth Approach", 
               "Verified six-layer inspection engine combining lexical, cryptographic, statistical, and threat intelligence signals")

    # 6 Detailed Layers stacked in 2 columns
    c_w = Inches(5.76)
    c_h = Inches(1.45)
    y_start = Inches(1.85)

    layers = [
        ("Layer 1: Lexical & Structural Analysis (25 Features)", CYAN, 
         "Analyzes URL character distributions, Shannon entropy (>4.2 indicates DGA), Punycode/IDN homoglyph deception, brand spoofing against 24 monitored targets (PayPal, Apple, SBI, etc.), sensitive keywords, and suspicious TLDs (.top, .xyz)."),
        
        ("Layer 2: Network & Cryptographic Verification", KHAKI, 
         "Performs live socket DNS resolution with SSRF defense, TLS/SSL handshake, certificate validity and expiration checks, hop-by-hop redirect tracing, and RDAP domain registration age (<30 days = high risk)."),
        
        ("Layer 3: Machine Learning Model (Random Forest)", SAFFRON, 
         "120-tree Random Forest classifier trained on 12,000 URLs from the peer-reviewed PhiUSIIL dataset. Evaluates multidimensional structural fingerprint to assign calibrated phishing probability P(Phishing)."),
        
        ("Layer 4: Threat Intelligence Feeds", GREEN, 
         "In-memory cached threat intelligence querying curated offline signatures and Google Safe Browsing API v4 (if configured). Protects against known phishing infrastructure instantly."),
        
        ("Layer 5: Evidence Aggregator & Risk Engine", YELLOW, 
         "Deterministic 0-100 evidence weighting engine. Maps score to Low (<35), Medium (35-69), High (70-89), Critical (90-100), or Inconclusive (when DNS fails without red flags)."),
        
        ("Layer 6: Local AI Security Triage & Explanation", KHAKI, 
         "Ollama local LLM (Llama 3.2 3B / Phi-3 Mini) translates raw technical indicators into plain-language citizen guidance with zero data leakage; seamless deterministic fallback if offline.")
    ]

    for i, (l_title, l_col, l_desc) in enumerate(layers):
        col = i % 2
        row = i // 2
        left_pos = Inches(0.8) + col * (c_w + Inches(0.2))
        top_pos = y_start + row * (c_h + Inches(0.18))

        add_card(slide, left_pos, top_pos, c_w, c_h, bg_color=CARD_BG, border_color=l_col, border_width=1)
        tx = slide.shapes.add_textbox(left_pos + Inches(0.18), top_pos + Inches(0.12), c_w - Inches(0.36), c_h - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = l_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = l_col
        p1.space_after = Pt(3)

        p2 = tf.add_paragraph()
        p2.text = l_desc
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_LIGHT

    # Bottom Callout: The HTTPS Fallacy
    https_card = add_card(slide, Inches(0.8), Inches(6.1), Inches(11.733), Inches(0.75), bg_color=CARD_BG_2, border_color=RED, border_width=1)
    tx_h = slide.shapes.add_textbox(Inches(1.0), Inches(6.15), Inches(11.333), Inches(0.65))
    tf_h = tx_h.text_frame
    tf_h.word_wrap = True
    ph1 = tf_h.paragraphs[0]
    ph1.text = "CORE CYBERSECURITY PRINCIPLE: HTTPS DOES NOT EQUAL SAFE"
    ph1.font.name = FONT_HEADING
    ph1.font.size = Pt(10)
    ph1.font.bold = True
    ph1.font.color.rgb = RED

    ph2 = tf_h.add_paragraph()
    ph2.text = "Modern phishing syndicates routinely deploy valid TLS certificates via free automated CAs. The system assigns only 5 points for HTTPS and never considers encryption as proof of legitimacy."
    ph2.font.name = FONT_BODY
    ph2.font.size = Pt(9.5)
    ph2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 7)

def build_slide_8(prs):
    """Slide 8: Machine Learning and Explainability"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "ARTIFICIAL INTELLIGENCE & XAI", "Machine Learning Classification & Explainable AI", 
               "Calibrated Scikit-Learn Random Forest combined with privacy-preserving local LLM explanations")

    # Left Box: Machine Learning Engine
    c_w = Inches(5.76)
    c_h = Inches(4.9)
    y_pos = Inches(1.85)

    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=KHAKI, border_width=1.2)
    tx_ml = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_ml = tx_ml.text_frame
    tf_ml.word_wrap = True

    p_m1 = tf_ml.paragraphs[0]
    p_m1.text = "Scikit-Learn Random Forest Pipeline"
    p_m1.font.name = FONT_HEADING
    p_m1.font.size = Pt(13)
    p_m1.font.bold = True
    p_m1.font.color.rgb = KHAKI
    p_m1.space_after = Pt(6)

    ml_points = [
        ("Model Specification:", "RandomForestClassifier (120 estimators, max_depth=16, min_samples_split=4, min_samples_leaf=2)."),
        ("Training Dataset:", "12,000 balanced samples from the peer-reviewed PhiUSIIL Phishing URL Dataset (Prasad & Chandra, 2023, Elsevier Computers & Security)."),
        ("Zero Train-Serve Skew:", "Single unified feature extraction vectorizer ('backend/ml/features.py') used identically during offline training and real-time inference."),
        ("Key Feature Importances:", "• Protocol (is_https): 53.2%\n• Path & Slash Count: 26.4%\n• Digit Ratio & Lengths: 11.7%\n• Shannon Entropy: 1.9%\n• High-Risk TLD (.top/.xyz): 1.9%"),
        ("Why Random Forest?", "Superior tabular performance over deep learning, high inference speed (<5ms per URL), resistance to overfitting, and transparent feature importances.")
    ]

    for lbl, val in ml_points:
        p = tf_ml.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(5)

    # Right Box: Explainable AI with Local Ollama
    add_card(slide, Inches(6.76), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=CYAN, border_width=1.2)
    tx_ai = slide.shapes.add_textbox(Inches(6.96), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_ai = tx_ai.text_frame
    tf_ai.word_wrap = True

    p_a1 = tf_ai.paragraphs[0]
    p_a1.text = "Local Explainable AI (XAI) via Ollama"
    p_a1.font.name = FONT_HEADING
    p_a1.font.size = Pt(13)
    p_a1.font.bold = True
    p_a1.font.color.rgb = CYAN
    p_a1.space_after = Pt(6)

    ai_points = [
        ("Local Sovereign Hosting:", "Runs 100% locally on localhost:11434 using Llama 3.2 3B or Phi-3 Mini. Zero citizen links or messages transmitted to external cloud APIs."),
        ("Strict Grounding Guardrails:", "System prompt strictly restricts the LLM to explain solely verified indicators collected by Layers 1-5. It is forbidden from hallucinating WHOIS or declaring absolute safety."),
        ("Role in the Pipeline:", "AI does NOT calculate risk scores or override the detection engine; it translates raw technical metrics into actionable, plain-language guidance."),
        ("Zero-Downtime Fallback:", "If Ollama is offline or uninstalled, system immediately generates a deterministic rule-based briefing with zero impact on detection latency."),
        ("Actionable Output Example:", "'High probability of phishing. Brand impersonation of PayPal detected on non-official domain (.top). Never submit passwords or OTPs.'")
    ]

    for lbl, val in ai_points:
        p = tf_ai.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(5)

    add_footer(slide, 8)

def build_slide_9(prs):
    """Slide 9: Application Demonstration"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "APPLICATION DEMONSTRATION", "Working Application Interface & Live Threat Triage", 
               "Verified user interface engineered for both citizen usability and technical investigation")

    # Left Box: Screenshot of actual app
    c_w = Inches(5.76)
    c_h = Inches(4.9)
    y_pos = Inches(1.85)

    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=KHAKI, border_width=1.2)
    
    img_path = os.path.abspath(r"presentation_assets\app_screenshot.png")
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(0.95), y_pos + Inches(0.2), width=c_w - Inches(0.3))
        
        tx_cap = slide.shapes.add_textbox(Inches(0.95), y_pos + Inches(3.9), c_w - Inches(0.3), Inches(0.8))
        tf_c = tx_cap.text_frame
        tf_c.word_wrap = True
        pc = tf_c.paragraphs[0]
        pc.text = "ACTUAL APPLICATION SCREENSHOT: Functional interface with live backend status indicator, dual action buttons, stream terminal console, and multi-modal navigation tabs."
        pc.font.name = FONT_BODY
        pc.font.size = Pt(9)
        pc.font.color.rgb = TEXT_MUTED
    else:
        tx_err = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(1.5), c_w - Inches(0.4), Inches(2.0))
        tx_err.text_frame.paragraphs[0].text = "[Application Screenshot: presentation_assets/app_screenshot.png]"

    # Right Box: Live Triage Walkthrough
    add_card(slide, Inches(6.76), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=SAFFRON, border_width=1.2)
    tx_demo = slide.shapes.add_textbox(Inches(6.96), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_demo = tx_demo.text_frame
    tf_demo.word_wrap = True

    pd1 = tf_demo.paragraphs[0]
    pd1.text = "Controlled Threat Scenario Walkthrough"
    pd1.font.name = FONT_HEADING
    pd1.font.size = Pt(13)
    pd1.font.bold = True
    pd1.font.color.rgb = SAFFRON
    pd1.space_after = Pt(6)

    demo_steps = [
        ("Input Target:", "http://paypal.account-verify.suspicious-login.top/signin.php"),
        ("Step 1: Input & SSRF Check", "Normalized URL; resolved destination safely; confirmed not an internal/private address."),
        ("Step 2: Layer 1 Lexical Triage", "• Flagged High-Risk TLD: .top\n• Flagged Brand Impersonation: 'paypal' in subdomain\n• Flagged Unencrypted HTTP Scheme"),
        ("Step 3: Layer 3 ML Inference", "Random Forest vector prediction: Calibrated Phishing Probability = 100.0% P(Phishing)."),
        ("Step 4: Composite Verdict", "Risk Score: 70.0 / 100  |  Verdict: Likely Phishing  |  Level: High Risk"),
        ("Step 5: Explainable Guidance", "'The brand name Paypal appears in the subdomain while root domain is suspicious-login.top. Do not submit credentials.'")
    ]

    for lbl, val in demo_steps:
        p = tf_demo.add_paragraph()
        p.text = f"{lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = CYAN if "Step" in lbl else KHAKI
        
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(4)

    add_footer(slide, 9)

def build_slide_10(prs):
    """Slide 10: Testing and Validation"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "TESTING & VALIDATION", "Evidence-Based Model & System Evaluation", 
               "Rigorous test set evaluation on unseen data and automated backend test suite verification")

    # Left Box: Model Test Set Performance
    c_w = Inches(5.76)
    c_h = Inches(4.9)
    y_pos = Inches(1.85)

    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=GREEN, border_width=1.2)
    tx_t = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_t = tx_t.text_frame
    tf_t.word_wrap = True

    pt1 = tf_t.paragraphs[0]
    pt1.text = "Model Evaluation on Unseen Test Split (2,400 URLs)"
    pt1.font.name = FONT_HEADING
    pt1.font.size = Pt(13)
    pt1.font.bold = True
    pt1.font.color.rgb = GREEN
    pt1.space_after = Pt(6)

    metrics_text = [
        ("Accuracy", "99.58%", "Overall classification accuracy on 2,400 test URLs"),
        ("Precision", "100.0%", "1,190 / 1,190 phishing predictions were true phishing"),
        ("Recall", "99.17%", "1,190 / 1,200 actual phishing URLs detected"),
        ("F1-Score", "99.58%", "Harmonic mean of precision and recall"),
        ("False Positive Rate", "0.00%", "Zero legitimate websites wrongly classified (0/1,200)")
    ]

    for m_lbl, m_val, m_desc in metrics_text:
        p = tf_t.add_paragraph()
        p.text = f"• {m_lbl}: {m_val} "
        p.font.name = FONT_HEADING
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = f"({m_desc})"
        run.font.name = FONT_BODY
        run.font.bold = False
        run.font.color.rgb = TEXT_MUTED
        p.space_after = Pt(3)

    p_cm = tf_t.add_paragraph()
    p_cm.text = "\nCONFUSION MATRIX (Unseen Stratified Split):"
    p_cm.font.name = FONT_HEADING
    p_cm.font.size = Pt(10)
    p_cm.font.bold = True
    p_cm.font.color.rgb = KHAKI
    p_cm.space_after = Pt(2)

    p_cm_txt = tf_t.add_paragraph()
    p_cm_txt.text = "  • True Negatives (Legitimate Correct):  1,200 / 1,200 (100%)\n  • False Positives (Legitimate Flagged):   0 / 1,200 (0.0%)\n  • True Positives (Phishing Detected):    1,190 / 1,200 (99.17%)\n  • False Negatives (Phishing Missed):       10 / 1,200 (0.83%)"
    p_cm_txt.font.name = FONT_MONO
    p_cm_txt.font.size = Pt(9)
    p_cm_txt.font.color.rgb = CYAN

    p_base = tf_t.add_paragraph()
    p_base.text = "\nBaseline Comparison: Outperformed Logistic Regression baseline (99.50% Acc, 99.50% F1)."
    p_base.font.name = FONT_BODY
    p_base.font.size = Pt(9)
    p_base.font.color.rgb = TEXT_LIGHT

    # Right Box: Automated Test Suite & Nuance
    add_card(slide, Inches(6.76), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=CYAN, border_width=1.2)
    tx_nuance = slide.shapes.add_textbox(Inches(6.96), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_n = tx_nuance.text_frame
    tf_n.word_wrap = True

    pn1 = tf_n.paragraphs[0]
    pn1.text = "System Test Suite & Critical Evaluation Nuance"
    pn1.font.name = FONT_HEADING
    pn1.font.size = Pt(13)
    pn1.font.bold = True
    pn1.font.color.rgb = CYAN
    pn1.space_after = Pt(6)

    suite_items = [
        ("15/15 Automated Tests Passing:", "Pytest automated verification covers API health, SSRF defense, 25-feature vectorizer, ML pipeline, SMS scam detection, and email spoofing."),
        ("Offline vs. Live Web Dynamics:", "Offline test accuracy (99.58%) proves statistical robustness on known distributions, but live web threats feature constant evasion (domain shadowing, fast-flux DNS)."),
        ("Mitigating False Negatives:", "To prevent zero-day ML misses, Layer 2 (SSL/DNS) and Layer 4 (Threat Intel) act as redundant safety nets. If ML confidence is moderate, red flags still trigger warnings."),
        ("Mitigating False Positives:", "Legitimate complex URLs (e.g. CDNs with long query strings) are protected: Layer 2 DNS & valid enterprise TLS certificates counterbalance lexical noise."),
        ("Future Continuous Evaluation:", "Live honeypot and newly registered domain (NRD) feeds planned for Phase 2 to continuously benchmark against evolving zero-day evasion techniques.")
    ]

    for lbl, val in suite_items:
        p = tf_n.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(5)

    add_footer(slide, 10)

def build_slide_11(prs):
    """Slide 11: Innovation and Differentiation"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "INNOVATION & DIFFERENTIATION", "What Makes This Approach Technically Different?", 
               "Comparing the Smart Phishing Detection System against legacy blacklists and commercial cloud scanners")

    # 3-Way Comparative Feature Table
    t_left = Inches(0.8)
    t_top = Inches(1.85)
    t_width = Inches(11.733)
    t_height = Inches(3.4)

    rows = 6
    cols = 4
    table_shape = slide.shapes.add_table(rows, cols, t_left, t_top, t_width, t_height)
    table = table_shape.table
    table.columns[0].width = Inches(2.933)
    table.columns[1].width = Inches(2.6)
    table.columns[2].width = Inches(2.8)
    table.columns[3].width = Inches(3.4)

    headers = [
        ("CAPABILITY / METRIC", TEXT_WHITE),
        ("TRADITIONAL BLACKLISTS", TEXT_MUTED),
        ("COMMERCIAL SCANNERS", TEXT_MUTED),
        ("OUR SYSTEM (SMART PHISHING)", KHAKI)
    ]

    for j, (h_text, h_color) in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(15, 23, 42)
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_HEADING
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = h_color
        p.alignment = PP_ALIGN.CENTER

    data = [
        ("Zero-Day URL Detection", "Fails completely (Known links only)", "Partial (Sandboxes take 3-10 mins)", "Instant (25 Lexical Vectors + ML Inference)"),
        ("Citizen Data Privacy", "Query URLs logged to public servers", "URLs shared with commercial vendors", "100% Local Execution (Local DB + Local LLM)"),
        ("Multi-Modal Threat Triage", "URL strings only", "URLs and File uploads only", "Unified: URLs, SMS/WhatsApp texts & Email headers"),
        ("Explainable Triage Output", "Binary Flag (Blocked or Allowed)", "Opaque Threat Score (e.g., 7/70 flags)", "Plain-language evidence briefing via Local XAI"),
        ("Perimeter SSRF Defense", "None (Client-side lookup only)", "Internal scanner protection varies", "Multi-hop IP re-resolution blocks internal pivoting")
    ]

    for i, row_data in enumerate(data):
        for j, text in enumerate(row_data):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_BG if (i % 2 == 0) else CARD_BG_2
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = text
            p.font.name = FONT_BODY
            p.font.size = Pt(9)
            p.font.color.rgb = TEXT_LIGHT
            if j == 3:
                p.font.bold = True
                p.font.color.rgb = KHAKI
            if j == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE

    # 4 Innovation Callouts Below Table
    c_w = Inches(2.78)
    c_h = Inches(1.5)
    y_b = Inches(5.35)

    innovations = [
        ("1. Multi-Modal Ingestion", "Inspects URLs, SMS scams, and email headers within a single normalized engine.", CYAN),
        ("2. Data Sovereignty", "Local ML and local Ollama ensure no citizen data is transmitted outside the state.", SAFFRON),
        ("3. Evasion-Proof Design", "Does not trust HTTPS alone; multi-hop redirect tracer follows stealth hops.", KHAKI),
        ("4. Zero-Cost Scaling", "Built with open-source tools; eliminates expensive recurring per-API query licenses.", GREEN)
    ]

    for i, (in_title, in_desc, in_col) in enumerate(innovations):
        x = Inches(0.8) + i * (c_w + Inches(0.2))
        add_card(slide, x, y_b, c_w, c_h, bg_color=CARD_BG, border_color=in_col, border_width=1)
        tx = slide.shapes.add_textbox(x + Inches(0.12), y_b + Inches(0.1), c_w - Inches(0.24), c_h - Inches(0.2))
        tf = tx.text_frame
        tf.word_wrap = True
        
        p1 = tf.paragraphs[0]
        p1.text = in_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = in_col
        p1.space_after = Pt(2)

        p2 = tf.add_paragraph()
        p2.text = in_desc
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9)
        p2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 11)

def build_slide_12(prs):
    """Slide 12: PS01 Coverage and Implementation Roadmap"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "PS01 COVERAGE & ROADMAP", "PS01 Coverage & Phased Implementation Roadmap", 
               "Clear, honest demarcation between verified capabilities and prioritized development enhancements")

    # Simple Two-Part Layout: Part A (Current) vs Part B (Proposed Enhancements)
    c_w = Inches(5.76)
    c_h = Inches(4.9)
    y_pos = Inches(1.85)

    # Part A: Current Capabilities
    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=GREEN, border_width=1.2)
    tx_a = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_a = tx_a.text_frame
    tf_a.word_wrap = True

    pa1 = tf_a.paragraphs[0]
    pa1.text = "PART A: CURRENT VERIFIED CAPABILITIES"
    pa1.font.name = FONT_HEADING
    pa1.font.size = Pt(13)
    pa1.font.bold = True
    pa1.font.color.rgb = GREEN
    pa1.space_after = Pt(8)

    cap_items = [
        ("6-Layer Phishing Detection Engine:", "Verified in source code; extracts 25 lexical features, evaluates live DNS/SSL, queries threat feeds, and runs Random Forest ML inference."),
        ("Multi-Modal Triage Modules:", "• SMS/WhatsApp Scanner: regex-based urgency/threat pattern matcher + embedded URL extractor.\n• Email Analyzer: display name spoofing detector + SPF/DKIM header alignment parser."),
        ("Security Perimeter:", "Strict SSRF protection blocking loopback, RFC 1918 private ranges, and cloud metadata (169.254.169.254)."),
        ("Explainable AI Integration:", "Local Ollama LLM integration producing plain-language briefings; 100% deterministic fallback if offline."),
        ("Audit History & Persistence:", "SQLite database with indexed scan records, privacy data masking ('is_masked=1'), and keyword search."),
        ("Automated Quality Assurance:", "15/15 passing pytest test cases verifying API endpoints, feature consistency, and SSRF defenses.")
    ]

    for lbl, val in cap_items:
        p = tf_a.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(4)

    # Part B: Proposed Enhancements
    add_card(slide, Inches(6.76), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=KHAKI, border_width=1.2)
    tx_b = slide.shapes.add_textbox(Inches(6.96), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_b = tx_b.text_frame
    tf_b.word_wrap = True

    pb1 = tf_b.paragraphs[0]
    pb1.text = "PART B: PROPOSED ENHANCEMENTS (ROADMAP)"
    pb1.font.name = FONT_HEADING
    pb1.font.size = Pt(13)
    pb1.font.bold = True
    pb1.font.color.rgb = KHAKI
    pb1.space_after = Pt(8)

    enh_items = [
        ("Phase 2: Browser Extension (Near-Term):", "Passive pre-click inspection overlay for Chrome/Firefox warning users before credentials are typed on unverified domains."),
        ("Phase 3: Android Mobile App (Mid-Term):", "Automated incoming SMS and WhatsApp notification scanner intercepting phishing links before citizen interaction."),
        ("Phase 4: Dedicated APK Sandbox (PS01 Expansion):", "Static and dynamic analysis of .apk files: AndroidManifest decompilation, permission abuse audit, and C2 endpoint extraction."),
        ("Phase 5: Identifier Cross-Referencing:", "Correlating repeated phone numbers, domains, and UPI IDs across multiple independent citizen reports to expose scam syndicates."),
        ("Phase 6: Downloadable Investigation Reports:", "Exporting timestamped, court-ready PDF forensic dossiers for cyber cell investigation."),
        ("Operational Boundary Disclaimer:", "The current prototype is an independent academic project. No authorized live integration with RajCop, NCRP, or police databases currently exists.")
    ]

    for lbl, val in enh_items:
        p = tf_b.add_paragraph()
        p.text = f"• {lbl} "
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(4)

    add_footer(slide, 12)

def build_slide_13(prs):
    """Slide 13: Conclusion: Building a Safer Digital Rajasthan"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "CONCLUSION & VISION", "Building a Safer Digital Rajasthan", 
               "Proactive, explainable, and multi-layered cyber defense empowering citizens and law enforcement")

    # Central Core Closing Statement Card
    c_card = add_card(slide, Inches(0.8), Inches(1.85), Inches(11.733), Inches(1.1), bg_color=CARD_BG_2, border_color=KHAKI, border_width=1.5)
    tx_cp = slide.shapes.add_textbox(Inches(1.0), Inches(1.95), Inches(11.333), Inches(0.9))
    tf_cp = tx_cp.text_frame
    tf_cp.word_wrap = True
    
    p_c1 = tf_cp.paragraphs[0]
    p_c1.text = "OUR GUIDING MISSION FOR RAJASTHAN POLICE HACKATHON 2026:"
    p_c1.font.name = FONT_HEADING
    p_c1.font.size = Pt(11)
    p_c1.font.bold = True
    p_c1.font.color.rgb = KHAKI
    p_c1.space_after = Pt(2)

    p_c2 = tf_cp.add_paragraph()
    p_c2.text = "“Detect suspicious activity. Explain the evidence. Support safer digital decisions.”"
    p_c2.font.name = FONT_BODY
    p_c2.font.size = Pt(15)
    p_c2.font.bold = True
    p_c2.font.color.rgb = TEXT_WHITE

    # 4 Pillar Summaries
    p_w = Inches(2.78)
    p_h = Inches(2.65)
    y_pil = Inches(3.1)

    pillars = [
        ("Direct PS01 Alignment", RED, [
            ("Tackles Root Cause:", "Directly mitigates the #1 entry point in 77,769+ financial fraud cases across Rajasthan."),
            ("Citizen Protection:", "Pre-click intervention before credentials or OTPs are compromised.")
        ]),
        ("Technical Rigor", CYAN, [
            ("6 Defence-in-Depth Layers:", "Combines lexical, cryptographic, network, and threat intelligence."),
            ("99.58% Test Set Accuracy:", "Zero false positives on test split with sub-5ms ML inference.")
        ]),
        ("Citizen-Centric XAI", SAFFRON, [
            ("Grounded Local AI:", "Explains specific indicators in plain language without relying on cloud APIs."),
            ("Behavioral Change:", "Helps users recognize deceptive tactics and build permanent digital vigilance.")
        ]),
        ("Honest Engineering", GREEN, [
            ("Working Prototype:", "Functional backend, verified automated test suite, and runnable web application."),
            ("Clear Roadmap:", "Honest demarcation of completed URL engine vs. planned APK sandbox.")
        ])
    ]

    for i, (pil_title, pil_col, pil_bullets) in enumerate(pillars):
        x = Inches(0.8) + i * (p_w + Inches(0.2))
        add_card(slide, x, y_pil, p_w, p_h, bg_color=CARD_BG, border_color=pil_col, border_width=1)
        
        tx = slide.shapes.add_textbox(x + Inches(0.15), y_pil + Inches(0.15), p_w - Inches(0.3), p_h - Inches(0.3))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = pil_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = pil_col
        p1.space_after = Pt(4)

        for b_lbl, b_val in pil_bullets:
            p = tf.add_paragraph()
            p.text = f"• {b_lbl} "
            p.font.name = FONT_BODY
            p.font.size = Pt(9)
            p.font.bold = True
            p.font.color.rgb = TEXT_WHITE
            run = p.add_run()
            run.text = b_val
            run.font.bold = False
            run.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(3)

    # Closing Team Block & Thank You
    fin_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.9), bg_color=CARD_BG_2, border_color=CARD_BORDER_KHAKI, border_width=1.2)
    tx_fin = slide.shapes.add_textbox(Inches(1.0), Inches(6.02), Inches(11.333), Inches(0.8))
    tf_fin = tx_fin.text_frame
    tf_fin.word_wrap = True

    pf1 = tf_fin.paragraphs[0]
    pf1.text = "TEAM LEADER: Mohit Meena   •   TEAM MEMBERS: Madhusudan Sharma, Kalpit Kumawat, Mukul Rathore"
    pf1.font.name = FONT_HEADING
    pf1.font.size = Pt(10.5)
    pf1.font.bold = True
    pf1.font.color.rgb = KHAKI

    pf2 = tf_fin.add_paragraph()
    pf2.text = "Apex University, Jaipur, Rajasthan   •   Rajasthan Police Hackathon 2026   •   Thank You!"
    pf2.font.name = FONT_BODY
    pf2.font.size = Pt(10.5)
    pf2.font.bold = True
    pf2.font.color.rgb = TEXT_WHITE

    add_footer(slide, 13)

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
def main():
    print("[*] Generating v2 Presentation Deck with Rajasthan Police Theme & Full Team Details...")
    prs = create_presentation()

    print("[*] Building Slide 1: Title and Team (All 4 Members)...")
    build_slide_1(prs)

    print("[*] Building Slide 2: Problem Overview (Victim Scenario & Stats)...")
    build_slide_2(prs)

    print("[*] Building Slide 3: PS01 Problem Statement (4 Core Threat Categories)...")
    build_slide_3(prs)

    print("[*] Building Slide 4: Proposed Solution (Verified vs Planned)...")
    build_slide_4(prs)

    print("[*] Building Slide 5: User Workflow (Input to Action Pipeline)...")
    build_slide_5(prs)

    print("[*] Building Slide 6: Technical Architecture (Full-Stack Tiers)...")
    build_slide_6(prs)

    print("[*] Building Slide 7: Multi-Layer Detection (6 Verified Layers)...")
    build_slide_7(prs)

    print("[*] Building Slide 8: Machine Learning and Explainability...")
    build_slide_8(prs)

    print("[*] Building Slide 9: Application Demonstration...")
    build_slide_9(prs)

    print("[*] Building Slide 10: Testing and Validation (PhiUSIIL Metrics)...")
    build_slide_10(prs)

    print("[*] Building Slide 11: Innovation and Differentiation...")
    build_slide_11(prs)

    print("[*] Building Slide 12: PS01 Coverage and Implementation Roadmap...")
    build_slide_12(prs)

    print("[*] Building Slide 13: Conclusion: Building a Safer Digital Rajasthan...")
    build_slide_13(prs)

    output_pptx = "Rajasthan_Police_Hackathon_2026_Smart_Phishing_Detection.pptx"
    prs.save(output_pptx)
    print(f"[+] PPTX saved successfully: {os.path.abspath(output_pptx)}")

if __name__ == "__main__":
    main()
