import os
import sys
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ==============================================================================
# COLOR PALETTE DEFINITIONS (CYBERSECURITY DARK MODE + HACKATHON SAFFRON)
# ==============================================================================
BG_DARK = RGBColor(10, 17, 40)        # #0A1128 Deep Cyber Navy
CARD_BG = RGBColor(17, 28, 56)        # #111C38 Dark Slate Container
CARD_BG_2 = RGBColor(24, 38, 74)      # #18264A Slightly Lighter Slate
CARD_BORDER = RGBColor(37, 99, 235)   # #2563EB Primary Blue Border
CARD_BORDER_CYAN = RGBColor(0, 210, 255) # #00D2FF Cyber Cyan Border
CARD_BORDER_MUTED = RGBColor(51, 65, 85) # #334155 Muted Border

CYAN = RGBColor(0, 210, 255)          # #00D2FF Accent Cyan
BLUE = RGBColor(59, 130, 246)         # #3B82F6 Electric Blue
SAFFRON = RGBColor(255, 153, 51)      # #FF9933 Rajasthan / Indian Saffron
GREEN = RGBColor(16, 185, 129)        # #10B981 Verified / Safe Green
RED = RGBColor(239, 68, 68)           # #EF4444 Malicious / Critical Red
YELLOW = RGBColor(245, 158, 11)       # #F59E0B Warning / High Amber

TEXT_WHITE = RGBColor(255, 255, 255)  # #FFFFFF Primary White
TEXT_LIGHT = RGBColor(226, 232, 240)  # #E2E8F0 Secondary High Contrast
TEXT_MUTED = RGBColor(148, 163, 184)  # #94A3B8 Informational Text
TEXT_DIM = RGBColor(100, 116, 139)    # #64748B Subtle / Metadata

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
    # Category Pill Badge
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(4.8), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(15, 23, 42)
    pill.line.color.rgb = SAFFRON
    pill.line.width = Pt(1)
    
    tf_p = pill.text_frame
    tf_p.word_wrap = True
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_badge = tf_p.paragraphs[0]
    p_badge.text = f"  PS01: CYBER FRAUD  |  {category.upper()}"
    p_badge.font.name = FONT_HEADING
    p_badge.font.size = Pt(9.5)
    p_badge.font.bold = True
    p_badge.font.color.rgb = SAFFRON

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
    p_sub.font.size = Pt(12)
    p_sub.font.color.rgb = CYAN

def add_footer(slide, slide_num):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.05), Inches(11.733), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = CARD_BORDER_MUTED
    line.line.fill.background()

    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(7.08), Inches(9.5), Inches(0.35))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Rajasthan Police Hackathon 2026  •  Problem Statement PS01: Cyber Fraud, Phishing & Malicious Apps  •  Mohit Meena (Apex University)"
    p.font.name = FONT_BODY
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_DIM

    txBox2 = slide.shapes.add_textbox(Inches(10.5), Inches(7.08), Inches(2.033), Inches(0.35))
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    p2.text = f"Slide {slide_num} of 13"
    p2.font.name = FONT_BODY
    p2.font.size = Pt(9)
    p2.font.bold = True
    p2.font.color.rgb = CYAN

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

def add_stat_box(slide, left, top, width, height, number_str, label_str, subtext_str, num_color=CYAN):
    card = add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER_MUTED)
    txBox = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.12), width - Inches(0.3), height - Inches(0.24))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p_num = tf.paragraphs[0]
    p_num.text = number_str
    p_num.font.name = FONT_HEADING
    p_num.font.size = Pt(22)
    p_num.font.bold = True
    p_num.font.color.rgb = num_color
    p_num.space_after = Pt(2)

    p_lbl = tf.add_paragraph()
    p_lbl.text = label_str
    p_lbl.font.name = FONT_HEADING
    p_lbl.font.size = Pt(11)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = TEXT_WHITE
    p_lbl.space_after = Pt(2)

    p_sub = tf.add_paragraph()
    p_sub.text = subtext_str
    p_sub.font.name = FONT_BODY
    p_sub.font.size = Pt(9.5)
    p_sub.font.color.rgb = TEXT_MUTED
    return card

# ==============================================================================
# SLIDE BUILDERS (1 TO 13)
# ==============================================================================

def build_slide_1(prs):
    """Slide 1: Title Slide (Cover)"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)

    # Accent decorative bars
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.6), Inches(0.25), Inches(5.8))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = SAFFRON
    top_bar.line.fill.background()

    top_bar2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(0.6), Inches(0.08), Inches(5.8))
    top_bar2.fill.solid()
    top_bar2.fill.fore_color.rgb = CYAN
    top_bar2.line.fill.background()

    # Event Pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.4), Inches(0.65), Inches(6.5), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(17, 28, 56)
    pill.line.color.rgb = SAFFRON
    pill.line.width = Pt(1.2)
    tf_p = pill.text_frame
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_ev = tf_p.paragraphs[0]
    p_ev.text = " RAJASTHAN POLICE HACKATHON 2026  •  PROBLEM STATEMENT: PS01"
    p_ev.font.name = FONT_HEADING
    p_ev.font.size = Pt(11)
    p_ev.font.bold = True
    p_ev.font.color.rgb = SAFFRON

    # Main Title
    txBox = slide.shapes.add_textbox(Inches(1.4), Inches(1.2), Inches(11.0), Inches(2.3))
    tf = txBox.text_frame
    tf.word_wrap = True
    p_t1 = tf.paragraphs[0]
    p_t1.text = "SMART PHISHING\nDETECTION SYSTEM"
    p_t1.font.name = FONT_HEADING
    p_t1.font.size = Pt(38)
    p_t1.font.bold = True
    p_t1.font.color.rgb = TEXT_WHITE
    p_t1.space_after = Pt(10)

    p_t2 = tf.add_paragraph()
    p_t2.text = "A Multi-Layer Defence-in-Depth Approach to Phishing Detection and Digital Fraud Prevention"
    p_t2.font.name = FONT_BODY
    p_t2.font.size = Pt(16)
    p_t2.font.bold = True
    p_t2.font.color.rgb = CYAN

    # Key Highlights Grid (4 Pills)
    highlights = [
        ("🛡️ 6-Layer Defence-in-Depth", "Lexical, Network, ML, Threat Intel, Scoring & Local XAI"),
        ("⚡ 25 Structural & Lexical Vectors", "Zero train-serve skew; entropy, Punycode & brand analysis"),
        ("🧠 Scikit-Learn Random Forest", "99.58% Test Accuracy, 0.0% False Positive Rate on unseen split"),
        ("🔒 100% Sovereign Local XAI", "Privacy-first Ollama local LLM with zero-cloud fallback")
    ]
    card_w = Inches(5.35)
    card_h = Inches(0.95)
    for i, (title_h, desc_h) in enumerate(highlights):
        col = i % 2
        row = i // 2
        left = Inches(1.4) + col * (card_w + Inches(0.3))
        top = Inches(3.7) + row * (card_h + Inches(0.2))
        c = add_card(slide, left, top, card_w, card_h, bg_color=CARD_BG, border_color=CARD_BORDER_CYAN if i==0 else CARD_BORDER_MUTED)
        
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

    # Presenter Card at Bottom
    p_card = add_card(slide, Inches(1.4), Inches(5.85), Inches(11.0), Inches(0.9), bg_color=CARD_BG_2, border_color=SAFFRON, border_width=1.2)
    tx_pres = slide.shapes.add_textbox(Inches(1.6), Inches(5.95), Inches(10.6), Inches(0.7))
    tf_pres = tx_pres.text_frame
    tf_pres.word_wrap = True
    
    p_p1 = tf_pres.paragraphs[0]
    p_p1.text = "PRESENTER: MOHIT MEENA   |   COURSE: BCA CYBER SECURITY"
    p_p1.font.name = FONT_HEADING
    p_p1.font.size = Pt(12)
    p_p1.font.bold = True
    p_p1.font.color.rgb = SAFFRON
    p_p1.space_after = Pt(2)

    p_p2 = tf_pres.add_paragraph()
    p_p2.text = "Institution: Apex University, Jaipur, Rajasthan, India   •   Domain: Cybersecurity, Machine Learning & Digital Safety"
    p_p2.font.name = FONT_BODY
    p_p2.font.size = Pt(10.5)
    p_p2.font.color.rgb = TEXT_LIGHT

def build_slide_2(prs):
    """Slide 2: The Problem: Phishing and Digital Fraud"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "THREAT LANDSCAPE & PROBLEM CONTEXT", "The Escalating Phishing & Cyber Fraud Crisis", 
               "Why traditional static defenses and user vigilance alone fail against modern socially engineered digital attacks")

    # 4 KPI Stat Boxes across top
    box_w = Inches(2.78)
    box_h = Inches(1.3)
    y_top = Inches(1.85)
    
    add_stat_box(slide, Inches(0.8), y_top, box_w, box_h, "77,769", "Complaints in Rajasthan (2023)", 
                 "Citizen financial cyber fraud complaints via 1930 Helpline & NCRP (MHA Data)", RED)
    add_stat_box(slide, Inches(3.78), y_top, box_w, box_h, "₹354 Crore", "Financial Loss Reported", 
                 "Reported lost by Rajasthan citizens in 2023 alone (~₹35,392 Lakhs, NCRP)", YELLOW)
    add_stat_box(slide, Inches(6.76), y_top, box_w, box_h, "68.9%", "Cybercrimes are Fraud", 
                 "Nationally, 68.9% of registered cyber offenses are fraud-driven (NCRB 2023)", CYAN)
    add_stat_box(slide, Inches(9.74), y_top, box_w, box_h, "₹39.34 Cr", "Frozen via Early Triage", 
                 "Timely 1930 reporting enabled police lien across 20,899 cases in Rajasthan", GREEN)

    # 3 Analytical Attack Vector Cards
    c_w = Inches(3.78)
    c_h = Inches(3.45)
    y_card = Inches(3.35)

    vectors = [
        ("Modus Operandi in Rajasthan", SAFFRON, [
            ("Localized Social Engineering:", "Mass SMS/WhatsApp lures: fake electricity disconnection ('bijli cut within 2 hrs'), e-Challan alerts, and bank KYC blocks."),
            ("Credential Harvesting Portals:", "Hyper-realistic clones of SBI, PNB, and net-banking interfaces that capture usernames, passwords, and real-time OTPs."),
            ("Malicious APK Vector:", "Victims coerced into installing deceptive Android apps (.apk) via WhatsApp, bypassing Google Play security checks.")
        ]),
        ("The 'Legitimate HTTPS' Trap", CYAN, [
            ("Padlock Illusion:", "Over 83% of phishing portals now deploy valid SSL/TLS certificates using free, automated CAs (Let's Encrypt)."),
            ("Misplaced Public Trust:", "Citizens are conditioned to believe 'HTTPS + Padlock = Safe'. In reality, TLS only encrypts the transit to the attacker's server."),
            ("Domain Spoofing & IDN:", "Attackers employ Punycode homoglyphs and deceptive subdomains (e.g., 'sbi.bank-auth-portal.com') that pass basic visual checks.")
        ]),
        ("Failure of Static Blacklists", RED, [
            ("Short-Lived Threat Windows:", "Phishing domains operate for an average lifespan of only 4–12 hours before rotating infrastructure."),
            ("Zero-Day Ineffective Blocklists:", "Static blacklists only know yesterday's threats. By the time a link is reported and indexed, victims are already compromised."),
            ("Need for Multi-Signal Triage:", "Effective defense demands instant lexical, structural, cryptographic, and machine learning feature analysis at runtime.")
        ])
    ]

    for i, (v_title, v_color, bullet_points) in enumerate(vectors):
        left_pos = Inches(0.8) + i * (c_w + Inches(0.2))
        add_card(slide, left_pos, y_card, c_w, c_h, bg_color=CARD_BG, border_color=v_color, border_width=1)
        
        tx = slide.shapes.add_textbox(left_pos + Inches(0.2), y_card + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
        tf = tx.text_frame
        tf.word_wrap = True
        
        p_hdr = tf.paragraphs[0]
        p_hdr.text = v_title
        p_hdr.font.name = FONT_HEADING
        p_hdr.font.size = Pt(13)
        p_hdr.font.bold = True
        p_hdr.font.color.rgb = v_color
        p_hdr.space_after = Pt(8)

        for b_title, b_desc in bullet_points:
            p = tf.add_paragraph()
            p.text = f"• {b_title} "
            p.font.name = FONT_BODY
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = TEXT_WHITE
            
            # Add secondary description text
            run = p.add_run()
            run.text = b_desc
            run.font.bold = False
            run.font.color.rgb = TEXT_MUTED
            p.space_after = Pt(6)

    add_footer(slide, 2)

def build_slide_3(prs):
    """Slide 3: Problem Statement Alignment"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "HACKATHON MAPPING", "Addressing Rajasthan Police Hackathon PS01", 
               "Direct mapping between PS01 core challenges, implemented system capabilities, and citizen safety impact")

    # Table styling for 3-column mapping
    t_left = Inches(0.8)
    t_top = Inches(1.85)
    t_width = Inches(11.733)
    t_height = Inches(4.9)

    rows = 5
    cols = 3
    table_shape = slide.shapes.add_table(rows, cols, t_left, t_top, t_width, t_height)
    table = table_shape.table
    table.columns[0].width = Inches(3.6)
    table.columns[1].width = Inches(4.6)
    table.columns[2].width = Inches(3.533)

    headers = [
        ("PS01 CYBER FRAUD CHALLENGE", SAFFRON),
        ("OUR SYSTEM CAPABILITY (IMPLEMENTED / SCOPED)", CYAN),
        ("EXPECTED OPERATIONAL & CITIZEN BENEFIT", GREEN)
    ]

    for j, (h_text, h_color) in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(15, 23, 42)
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_HEADING
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = h_color
        p.alignment = PP_ALIGN.CENTER

    data = [
        ("Suspicious Links & Deceptive URLs\n(Mass distribution of spoofed banking, electricity, and utility portals)",
         "Layer 1 Lexical Engine (25 features) + Layer 3 Random Forest ML + Brand Impersonation Detector\n[STATUS: VERIFIED & FULLY FUNCTIONAL]",
         "Instant pre-click risk score (0-100) and warning before citizens submit passwords or banking OTPs."),
        
        ("Smishing & WhatsApp Scam Messages\n(Urgent coercion: 'Electricity disconnected', 'KYC suspended', lottery prizes)",
         "Message Scanner Engine: NLP Urgency & Financial Coercion Regex + Automatic Embedded URL Deep Scan\n[STATUS: VERIFIED & FULLY FUNCTIONAL]",
         "Detects social engineering pressure tactics and evaluates embedded links in SMS/WhatsApp in seconds."),
        
        ("Departmental & Executive Email Spoofing\n(Attacker emails mimicking Rajasthan Government or corporate domains)",
         "Email Analyzer: Display Name Spoofing Detector + Live SPF/DKIM/DMARC Header Alignment Parser\n[STATUS: VERIFIED & FULLY FUNCTIONAL]",
         "Exposes sender identity mismatches and freemail addresses masquerading as official state departments."),
        
        ("Malicious APK Applications\n(Deceptive Android apps distributed via WhatsApp/SMS e-Challan links)",
         "Current: Real-time download URL, redirection hop, and domain reputation analysis\nPhase 4 Scoped: Static & Dynamic APK Sandbox\n[STATUS: URL TRIAGE READY; APK ENGINE IN ROADMAP]",
         "Explicit Scope Distinction: URL distribution vector is triaged immediately; dedicated APK decompilation scoped for Phase 4.")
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
            p.font.size = Pt(9.5)
            p.font.color.rgb = TEXT_LIGHT
            if "[STATUS:" in text:
                # Highlight status
                p.font.color.rgb = TEXT_WHITE
            if j == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE

    add_footer(slide, 3)

def build_slide_4(prs):
    """Slide 4: Proposed Solution: Smart Phishing Detection System"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "SOLUTION OVERVIEW", "Smart Phishing Detection System", 
               "A multi-signal triage engine designed to inspect suspicious links, messages, and communication")

    # One sentence definition callout card
    def_card = add_card(slide, Inches(0.8), Inches(1.85), Inches(11.733), Inches(0.9), bg_color=CARD_BG_2, border_color=CYAN, border_width=1.5)
    tx_def = slide.shapes.add_textbox(Inches(1.0), Inches(1.95), Inches(11.333), Inches(0.7))
    tf_def = tx_def.text_frame
    tf_def.word_wrap = True
    p_def = tf_def.paragraphs[0]
    p_def.text = "CORE SYSTEM DEFINITION:"
    p_def.font.name = FONT_HEADING
    p_def.font.size = Pt(11)
    p_def.font.bold = True
    p_def.font.color.rgb = SAFFRON
    
    p_def2 = tf_def.add_paragraph()
    p_def2.text = "“A smart phishing detection system that combines multiple security signals to assess suspicious digital content and provide evidence-based risk assessments.”"
    p_def2.font.name = FONT_BODY
    p_def2.font.size = Pt(13.5)
    p_def2.font.bold = True
    p_def2.font.color.rgb = TEXT_WHITE

    # 6-Stage User & Triage Journey (6 Horizontal Cards)
    steps = [
        ("1. User Submission", "Citizen or cyber officer submits suspicious URL, SMS text, or raw email into interface."),
        ("2. SSRF Sanitization", "Strict security perimeter blocks loopback, private RFC 1918, and cloud metadata targets."),
        ("3. Multi-Signal Probing", "Executes 25 lexical features, live SSL/DNS probing, ML inference, and threat intel."),
        ("4. Risk Aggregation", "Evidence-weighted engine scores target (0-100) into Low, Medium, High, or Critical."),
        ("5. Local XAI Synthesis", "Local Ollama LLM explains findings in clear plain language with zero cloud leakage."),
        ("6. Mitigation Checklist", "User receives instant actionable advice: 'Do not click', 'Change password', 'Call 1930'.")
    ]

    card_w = Inches(1.84)
    card_h = Inches(2.9)
    y_pos = Inches(2.95)

    for i, (s_title, s_desc) in enumerate(steps):
        left_pos = Inches(0.8) + i * (card_w + Inches(0.14))
        c = add_card(slide, left_pos, y_pos, card_w, card_h, bg_color=CARD_BG, border_color=CARD_BORDER_CYAN if i%2==0 else CARD_BORDER, border_width=1)
        
        tx = slide.shapes.add_textbox(left_pos + Inches(0.1), y_pos + Inches(0.15), card_w - Inches(0.2), card_h - Inches(0.3))
        tf = tx.text_frame
        tf.word_wrap = True
        
        p1 = tf.paragraphs[0]
        p1.text = s_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = CYAN if i%2==0 else SAFFRON
        p1.space_after = Pt(8)

        p2 = tf.add_paragraph()
        p2.text = s_desc
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_LIGHT
        p2.space_after = Pt(6)

    # Bottom Guardrail Note
    note_card = add_card(slide, Inches(0.8), Inches(6.05), Inches(11.733), Inches(0.8), bg_color=CARD_BG, border_color=CARD_BORDER_MUTED, border_width=1)
    tx_note = slide.shapes.add_textbox(Inches(1.0), Inches(6.12), Inches(11.333), Inches(0.65))
    tf_note = tx_note.text_frame
    tf_note.word_wrap = True
    p_n = tf_note.paragraphs[0]
    p_n.text = "CRITICAL CYBERSECURITY GUARDRAIL & ASSESSMENT PRINCIPLE:"
    p_n.font.name = FONT_HEADING
    p_n.font.size = Pt(10)
    p_n.font.bold = True
    p_n.font.color.rgb = YELLOW

    p_n2 = tf_note.add_paragraph()
    p_n2.text = "A risk assessment is an evidence-grounded evaluation of identified threat markers, not an infallible binary guarantee. The system never classifies an unknown or unresolvable URL as 'safe' purely because no malicious records were found."
    p_n2.font.name = FONT_BODY
    p_n2.font.size = Pt(9.5)
    p_n2.font.color.rgb = TEXT_MUTED

    add_footer(slide, 4)

def build_slide_5(prs):
    """Slide 5: System Workflow"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "EXECUTION PIPELINE", "End-to-End Processing & Decision Workflow", 
               "Step-by-step data transformation with fail-safe error handling and zero-trust verification")

    # 8 Workflow Cards in 2 rows of 4
    workflow_steps = [
        ("Step 1: Input Normalization", "Scheme enforcement (HTTP/HTTPS), hostname extraction, Punycode/homoglyph decoding, credential removal.", CYAN),
        ("Step 2: SSRF Perimeter Guard", "Safe DNS resolution via socket/getaddrinfo; blocks loopback, private RFC 1918 & cloud metadata.", RED),
        ("Step 3: Lexical Vectorization", "25 structural features extracted: Shannon entropy (>4.2 DGA), brand matching, digit ratio, TLD check.", CYAN),
        ("Step 4: Network & TLS Verification", "Live SSL handshake, certificate issuer audit, expiration calculation, and hop-by-hop redirect tracing.", BLUE),
        ("Step 5: Machine Learning Inference", "Calibrated Random Forest (120 trees) computes statistical probability of phishing P(Phishing).", SAFFRON),
        ("Step 6: Threat Intel Verification", "Curated local phishing signature feeds + Google Safe Browsing API v4 check with in-memory caching.", GREEN),
        ("Step 7: Composite Risk Aggregator", "Evidence weighting formula scores target 0-100; handles unresolvable states as 'Inconclusive'.", YELLOW),
        ("Step 8: Grounded XAI Synthesis", "Local Ollama LLM triages findings into actionable advice; 100% deterministic fallback if offline.", CYAN)
    ]

    c_w = Inches(2.78)
    c_h = Inches(1.85)

    for i, (title_w, desc_w, col_w) in enumerate(workflow_steps):
        row = i // 4
        col = i % 4
        x = Inches(0.8) + col * (c_w + Inches(0.2))
        y = Inches(1.85) + row * (c_h + Inches(0.2))

        c = add_card(slide, x, y, c_w, c_h, bg_color=CARD_BG, border_color=col_w, border_width=1.2)
        tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.12), c_w - Inches(0.3), c_h - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = title_w
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = col_w
        p1.space_after = Pt(4)

        p2 = tf.add_paragraph()
        p2.text = desc_w
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_LIGHT

    # Fail-safe handling callout at bottom
    err_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.9), bg_color=CARD_BG_2, border_color=CARD_BORDER_MUTED)
    tx_err = slide.shapes.add_textbox(Inches(1.0), Inches(6.02), Inches(11.333), Inches(0.75))
    tf_err = tx_err.text_frame
    tf_err.word_wrap = True
    
    pe1 = tf_err.paragraphs[0]
    pe1.text = "FAIL-SAFE ERROR HANDLING & RESILIENCE DESIGN:"
    pe1.font.name = FONT_HEADING
    pe1.font.size = Pt(10)
    pe1.font.bold = True
    pe1.font.color.rgb = SAFFRON

    pe2 = tf_err.add_paragraph()
    pe2.text = "• DNS Failure: Target flagged as 'Inconclusive' (never safe).  • SSRF Detection: Immediate perimeter block (Critical score 100).  • Threat Intel Offline: Falls back gracefully to ML & lexical rules without crashing.  • Local LLM Offline: Seamlessly activates deterministic rule-based explainability."
    pe2.font.name = FONT_BODY
    pe2.font.size = Pt(9.5)
    pe2.font.color.rgb = TEXT_LIGHT

    add_footer(slide, 5)

def build_slide_6(prs):
    """Slide 6: Technical Architecture"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "SYSTEM ARCHITECTURE", "Modular, Sovereign & Extensible Architecture", 
               "Built entirely with open technologies ensuring complete data privacy, modularity, and zero vendor lock-in")

    # 3 Tier Architecture Containers
    t_w = Inches(3.78)
    t_h = Inches(4.9)
    y_pos = Inches(1.85)

    tiers = [
        ("Tier 1: Client & UI Tier", CYAN, [
            ("Core Framework:", "React 18, TypeScript, Vite, Tailwind CSS"),
            ("UI Design System:", "Glassmorphic Cyberpunk Theme with Orbitron & Fira Code typography"),
            ("Functional Modules:", "• URL Scanner (Single URL Deep Inspection)\n• Message Scanner (SMS & WhatsApp Triage)\n• Email Analyzer (Headers & Content Parsing)\n• Scan History (Privacy-Masked Audit Log)\n• System Settings (Model Switcher & Config)"),
            ("Design Principle:", "Accessible to non-technical citizens while providing forensic depth for cyber police officers.")
        ]),
        ("Tier 2: Backend & Security Perimeter", BLUE, [
            ("API Gateway:", "FastAPI (Python 3.14) + Uvicorn Async Gateway"),
            ("SSRF Perimeter Guard:", "Strict RFC 1918, loopback & cloud metadata filter using Python 'ipaddress' module"),
            ("DoS & Payload Guard:", "Enforces 1MB max payload body limits"),
            ("Detection Micro-Services:", "• Feature Extractor: 25 numerical/lexical features\n• Security Checks: Socket TLS & Async DNS resolver\n• ML Detector: Scikit-Learn Random Forest pipeline\n• Threat Intel: In-memory cache + Google Safe Browsing\n• Risk Engine: 0-100 Evidence-weighted scoring\n• Ollama Client: Async HTTP IPC with local LLM")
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
    """Slide 7: Multi-Layer Detection Approach"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "DETECTION METHODOLOGY", "Beyond Static URL Blacklists: 6-Layer Defence", 
               "Why relying on a single indicator fails, and how multi-signal aggregation ensures robust, evasion-resistant detection")

    # 6 Detailed Layers stacked in 2 columns
    c_w = Inches(5.76)
    c_h = Inches(1.45)
    y_start = Inches(1.85)

    layers = [
        ("Layer 1: Lexical & Structural Analysis (25 Features)", CYAN, 
         "Analyzes URL character distributions, Shannon entropy (>4.2 DGA), Punycode/IDN homoglyph deception, brand spoofing against 24 targets (PayPal, Apple, SBI, etc.), sensitive keywords, and suspicious TLDs (.top, .xyz)."),
        
        ("Layer 2: Network & Cryptographic Verification", BLUE, 
         "Performs live socket DNS resolution with SSRF defense, TLS/SSL handshake, certificate validity and expiration checks, hop-by-hop redirect tracing, and RDAP domain registration age (<30 days = high risk)."),
        
        ("Layer 3: Machine Learning Model (Random Forest)", SAFFRON, 
         "120-tree Random Forest classifier trained on 12,000 URLs from the peer-reviewed PhiUSIIL dataset. Evaluates multidimensional structural fingerprint to assign calibrated phishing probability P(Phishing)."),
        
        ("Layer 4: Threat Intelligence Feeds", GREEN, 
         "In-memory cached threat intelligence querying curated offline signatures and Google Safe Browsing API v4 (if configured). Protects against known phishing infrastructure instantly."),
        
        ("Layer 5: Evidence Aggregator & Risk Engine", YELLOW, 
         "Deterministic 0-100 evidence weighting engine. Maps score to Low (<35), Medium (35-69), High (70-89), Critical (90-100), or Inconclusive (when DNS fails without red flags)."),
        
        ("Layer 6: Local AI Security Triage & Explanation", CYAN, 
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
    ph2.text = "Modern phishing syndicates routinely deploy valid TLS certificates via free automated CAs. The system gives only 5 points for HTTPS and never considers encryption as proof of legitimacy."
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

    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=SAFFRON, border_width=1.2)
    tx_ml = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(0.18), c_w - Inches(0.4), c_h - Inches(0.36))
    tf_ml = tx_ml.text_frame
    tf_ml.word_wrap = True

    p_m1 = tf_ml.paragraphs[0]
    p_m1.text = "Scikit-Learn Random Forest Pipeline"
    p_m1.font.name = FONT_HEADING
    p_m1.font.size = Pt(13)
    p_m1.font.bold = True
    p_m1.font.color.rgb = SAFFRON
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
    """Slide 9: Application Interface and Demonstration"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "PRACTICAL DEMONSTRATION", "Working Application Interface & Live Triage", 
               "A functional, cyber-themed interface engineered for both citizen usability and technical investigation")

    # Left Box: Screenshot of actual app
    c_w = Inches(5.76)
    c_h = Inches(4.9)
    y_pos = Inches(1.85)

    add_card(slide, Inches(0.8), y_pos, c_w, c_h, bg_color=CARD_BG, border_color=CYAN, border_width=1.2)
    
    # Check if app screenshot exists
    img_path = os.path.abspath(r"presentation_assets\app_screenshot.png")
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(0.95), y_pos + Inches(0.2), width=c_w - Inches(0.3))
        
        # Caption below image
        tx_cap = slide.shapes.add_textbox(Inches(0.95), y_pos + Inches(3.9), c_w - Inches(0.3), Inches(0.8))
        tf_c = tx_cap.text_frame
        tf_c.word_wrap = True
        pc = tf_c.paragraphs[0]
        pc.text = "ACTUAL SYSTEM SCREENSHOT: Cybertool Interface (Orbitron & Fira Code design with live backend connection status and 4 multi-modal scanner tabs)."
        pc.font.name = FONT_BODY
        pc.font.size = Pt(9)
        pc.font.color.rgb = TEXT_MUTED
    else:
        tx_err = slide.shapes.add_textbox(Inches(1.0), y_pos + Inches(1.5), c_w - Inches(0.4), Inches(2.0))
        tx_err.text_frame.paragraphs[0].text = "[Application Interface Screenshot: presentation_assets/app_screenshot.png]"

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
        p.font.color.rgb = CYAN if "Step" in lbl else SAFFRON
        
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(4)

    add_footer(slide, 9)

def build_slide_10(prs):
    """Slide 10: Testing, Validation, and Performance"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "EVALUATION & BENCHMARKS", "Evidence-Based Model & System Evaluation", 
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

    # Mini Table for Metrics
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

    # Confusion matrix visual
    p_cm = tf_t.add_paragraph()
    p_cm.text = "\nCONFUSION MATRIX (Unseen Stratified Split):"
    p_cm.font.name = FONT_HEADING
    p_cm.font.size = Pt(10)
    p_cm.font.bold = True
    p_cm.font.color.rgb = SAFFRON
    p_cm.space_after = Pt(2)

    p_cm_txt = tf_t.add_paragraph()
    p_cm_txt.text = "  • True Negatives (Legitimate Correct):  1,200 / 1,200 (100%)\n  • False Positives (Legitimate Flagged):   0 / 1,200 (0.0%)\n  • True Positives (Phishing Detected):    1,190 / 1,200 (99.17%)\n  • False Negatives (Phishing Missed):       10 / 1,200 (0.83%)"
    p_cm_txt.font.name = FONT_MONO
    p_cm_txt.font.size = Pt(9)
    p_cm_txt.font.color.rgb = CYAN

    # Baseline comparison note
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
    add_header(slide, "TECHNICAL ADVANTAGES", "What Makes This Approach Technically Different?", 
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
        ("OUR SYSTEM (SMART PHISHING)", CYAN)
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
                p.font.color.rgb = CYAN
            if j == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE

    # 4 Innovation Callout Cards below table
    c_w = Inches(2.78)
    c_h = Inches(1.5)
    y_b = Inches(5.35)

    innovations = [
        ("1. Multi-Modal Ingestion", "Inspects URLs, SMS scams, and email headers within a single normalized engine.", CYAN),
        ("2. Data Sovereignty", "Local ML and local Ollama ensure no citizen data is transmitted outside the state.", SAFFRON),
        ("3. Evasion-Proof Design", "Does not trust HTTPS alone; multi-hop redirect tracer follows stealth hops.", BLUE),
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
    """Slide 12: Rajasthan Police Use Cases & Roadmap"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "OPERATIONAL ROADMAP", "From Prototype to Law Enforcement Support", 
               "Practical use cases for Rajasthan Police and a phased trajectory toward operational maturity")

    # Top Half: 3 Practical Police & Citizen Use Cases
    c_w = Inches(3.78)
    c_h = Inches(2.1)
    y_top = Inches(1.85)

    use_cases = [
        ("Citizen Self-Triage Portal / WhatsApp Bot", SAFFRON, [
            ("Pre-Click Link Verification:", "Citizens forward suspicious SMS/WhatsApp links before clicking or transferring money."),
            ("Immediate Cyber Hygiene:", "Reduces successful phishing victimization for electricity bill and KYC scams across Rajasthan districts.")
        ]),
        ("Cyber Police Station & 1930 Triage Assist", CYAN, [
            ("Rapid Complaint Enrichment:", "Duty officers paste URLs reported via 1930/NCRP into the system for instant forensic breakdown."),
            ("Automated Evidence Dossier:", "Generates timestamped audit records with IP resolutions, TLS cert data, and threat indicators.")
        ]),
        ("Cyber Awareness & Community Training", BLUE, [
            ("Interactive Police Demonstrations:", "Used during Cyber Security Awareness Month (राष्ट्रीय साइबर सुरक्षा माह)."),
            ("Educational Demystification:", "Visually illustrates how attackers spoof domains and why the 'HTTPS padlock' cannot be blindly trusted.")
        ])
    ]

    for i, (uc_title, uc_col, uc_bullets) in enumerate(use_cases):
        left_pos = Inches(0.8) + i * (c_w + Inches(0.2))
        add_card(slide, left_pos, y_top, c_w, c_h, bg_color=CARD_BG, border_color=uc_col, border_width=1.2)
        
        tx = slide.shapes.add_textbox(left_pos + Inches(0.18), y_top + Inches(0.14), c_w - Inches(0.36), c_h - Inches(0.28))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = uc_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = uc_col
        p1.space_after = Pt(4)

        for b_lbl, b_val in uc_bullets:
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

    # Bottom Half: 5-Phase Roadmap (Honest Status Mapping)
    r_w = Inches(2.22)
    r_h = Inches(2.65)
    y_bot = Inches(4.15)

    roadmap_phases = [
        ("Phase 1: Core Engine", "CURRENT STATUS: COMPLETED", GREEN, [
            "6-Layer URL Detection",
            "Scikit-Learn ML Model",
            "Message & Email Scanners",
            "SSRF Perimeter Hardening",
            "FastAPI REST Endpoints",
            "SQLite Audit History"
        ]),
        ("Phase 2: Extension", "NEAR-TERM (Q1 2026)", CYAN, [
            "Browser Extension (Chrome)",
            "Passive pre-click inspection",
            "Real-time domain reputation",
            "Local warning overlay before credential entry"
        ]),
        ("Phase 3: Mobile App", "MID-TERM (Q2 2026)", BLUE, [
            "Android Mobile App",
            "Incoming SMS link reader",
            "WhatsApp link interceptor",
            "Emergency 1930 speed dial & fraud reporting assist"
        ]),
        ("Phase 4: APK Sandbox", "PS01 EXPANSION (Q3 2026)", SAFFRON, [
            "Dedicated APK Reverse Engine",
            "Static AndroidManifest audit",
            "Dangerous permission checks",
            "C2 network endpoint extraction and decompilation"
        ]),
        ("Phase 5: Pilot & Review", "FUTURE INTEGRATION", YELLOW, [
            "Controlled pilot testing in select Rajasthan cyber cells",
            "Privacy & compliance review",
            "Explored integration with 1930 / CCTNS workflows"
        ])
    ]

    for i, (rp_title, rp_status, rp_col, rp_bullets) in enumerate(roadmap_phases):
        left_pos = Inches(0.8) + i * (r_w + Inches(0.158))
        add_card(slide, left_pos, y_bot, r_w, r_h, bg_color=CARD_BG, border_color=rp_col, border_width=1)
        
        tx = slide.shapes.add_textbox(left_pos + Inches(0.1), y_bot + Inches(0.12), r_w - Inches(0.2), r_h - Inches(0.24))
        tf = tx.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = rp_title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = rp_col
        p1.space_after = Pt(1)

        p_s = tf.add_paragraph()
        p_s.text = rp_status
        p_s.font.name = FONT_BODY
        p_s.font.size = Pt(8)
        p_s.font.bold = True
        p_s.font.color.rgb = TEXT_WHITE
        p_s.space_after = Pt(4)

        for b in rp_bullets:
            p = tf.add_paragraph()
            p.text = f"• {b}"
            p.font.name = FONT_BODY
            p.font.size = Pt(8.5)
            p.font.color.rgb = TEXT_MUTED
            p.space_after = Pt(2)

    add_footer(slide, 12)

def build_slide_13(prs):
    """Slide 13: Conclusion and Final Pitch"""
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    set_slide_background(slide)
    add_header(slide, "SUMMARY & VISION", "Detect Earlier. Explain Clearly. Help Users Act Safely.", 
               "Empowering citizens and law enforcement with proactive, multi-layered cyber defense")

    # Central Core Value Proposition Box
    c_card = add_card(slide, Inches(0.8), Inches(1.85), Inches(11.733), Inches(1.1), bg_color=CARD_BG_2, border_color=CYAN, border_width=1.5)
    tx_cp = slide.shapes.add_textbox(Inches(1.0), Inches(1.95), Inches(11.333), Inches(0.9))
    tf_cp = tx_cp.text_frame
    tf_cp.word_wrap = True
    
    p_c1 = tf_cp.paragraphs[0]
    p_c1.text = "THE CORE TAKEAWAY FOR RAJASTHAN POLICE HACKATHON PS01:"
    p_c1.font.name = FONT_HEADING
    p_c1.font.size = Pt(11)
    p_c1.font.bold = True
    p_c1.font.color.rgb = SAFFRON
    p_c1.space_after = Pt(2)

    p_c2 = tf_cp.add_paragraph()
    p_c2.text = "“Smart Phishing Detection System delivers a robust, multi-signal triage architecture designed to identify digital deception before credentials, funds, or personal data are lost.”"
    p_c2.font.name = FONT_BODY
    p_c2.font.size = Pt(14)
    p_c2.font.bold = True
    p_c2.font.color.rgb = TEXT_WHITE

    # 4 Pillar Summaries
    p_w = Inches(2.78)
    p_h = Inches(2.65)
    y_pil = Inches(3.1)

    pillars = [
        ("Direct PS01 Alignment", RED, [
            ("Tackles Root Cause:", "Directly mitigates the #1 initial access vector in 77,769+ financial fraud cases in Rajasthan."),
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

    # Closing Presenter Banner & Q&A
    fin_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.9), bg_color=CARD_BG_2, border_color=SAFFRON, border_width=1.2)
    tx_fin = slide.shapes.add_textbox(Inches(1.0), Inches(6.05), Inches(11.333), Inches(0.75))
    tf_fin = tx_fin.text_frame
    tf_fin.word_wrap = True

    pf1 = tf_fin.paragraphs[0]
    pf1.text = "PRESENTED BY MOHIT MEENA  •  BCA CYBER SECURITY  •  APEX UNIVERSITY, JAIPUR, RAJASTHAN"
    pf1.font.name = FONT_HEADING
    pf1.font.size = Pt(11)
    pf1.font.bold = True
    pf1.font.color.rgb = SAFFRON

    pf2 = tf_fin.add_paragraph()
    pf2.text = "Thank You to the Rajasthan Police Hackathon 2026 Jury & Technical Committee  •  Open for Live Demonstration & Technical Q&A"
    pf2.font.name = FONT_BODY
    pf2.font.size = Pt(11)
    pf2.font.bold = True
    pf2.font.color.rgb = CYAN

    add_footer(slide, 13)

# ==============================================================================
# MAIN GENERATION ROUTINE
# ==============================================================================
def main():
    print("[*] Initializing Presentation Object (16:9 Widescreen)...")
    prs = create_presentation()

    print("[*] Generating Slide 1: Title Slide (Cover)...")
    build_slide_1(prs)

    print("[*] Generating Slide 2: The Problem (Threat Landscape)...")
    build_slide_2(prs)

    print("[*] Generating Slide 3: Problem Statement Alignment (PS01)...")
    build_slide_3(prs)

    print("[*] Generating Slide 4: Proposed Solution Overview...")
    build_slide_4(prs)

    print("[*] Generating Slide 5: System Workflow (Execution Pipeline)...")
    build_slide_5(prs)

    print("[*] Generating Slide 6: Technical Architecture (Full-Stack)...")
    build_slide_6(prs)

    print("[*] Generating Slide 7: Multi-Layer Detection Approach...")
    build_slide_7(prs)

    print("[*] Generating Slide 8: Machine Learning & Explainable AI...")
    build_slide_8(prs)

    print("[*] Generating Slide 9: Application Interface & Demonstration...")
    build_slide_9(prs)

    print("[*] Generating Slide 10: Testing, Validation & Performance...")
    build_slide_10(prs)

    print("[*] Generating Slide 11: Innovation & Differentiation...")
    build_slide_11(prs)

    print("[*] Generating Slide 12: Rajasthan Police Use Cases & Roadmap...")
    build_slide_12(prs)

    print("[*] Generating Slide 13: Conclusion & Final Pitch...")
    build_slide_13(prs)

    pptx_filename = "Rajasthan_Police_Hackathon_2026_Smart_Phishing_Detection.pptx"
    prs.save(pptx_filename)
    print(f"[+] PPTX successfully generated: {os.path.abspath(pptx_filename)}")

if __name__ == "__main__":
    main()
