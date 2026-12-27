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

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def create_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_slide_background(slide):
    # Add a full-bleed dark navy background rectangle
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()
    return bg

def add_header(slide, category, title, subtitle):
    # Category Pill Badge
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(4.5), Inches(0.32))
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
    
    # Title
    p_title = tf.paragraphs[0]
    p_title.text = title
    p_title.font.name = FONT_HEADING
    p_title.font.size = Pt(21)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE
    p_title.space_after = Pt(2)
    
    # Subtitle
    p_sub = tf.add_paragraph()
    p_sub.text = subtitle
    p_sub.font.name = FONT_BODY
    p_sub.font.size = Pt(12)
    p_sub.font.color.rgb = CYAN

def add_footer(slide, slide_num):
    # Top subtle separator line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.05), Inches(11.733), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = CARD_BORDER_MUTED
    line.line.fill.background()

    # Footer Left Text
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(7.08), Inches(9.5), Inches(0.35))
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Rajasthan Police Hackathon 2026  •  Problem Statement PS01: Cyber Fraud, Phishing & Malicious Apps  •  Mohit Meena (Apex University)"
    p.font.name = FONT_BODY
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_DIM

    # Footer Right Slide Number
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

print("Helper definitions loaded successfully.")
