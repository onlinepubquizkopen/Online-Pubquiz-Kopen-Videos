"""
OnlinePubquizKopen — YouTube Shorts Video Renderer v2
Premium design: dark background, animated countdown, bold typography
"""

import os
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

# ─── Constants ────────────────────────────────────────────────────────────────
W, H = 1080, 1920          # 9:16 vertical
FPS = 30
FONT_DIR = os.path.join(os.path.dirname(__file__), "fonts")

# Brand colours (match onlinepubquizkopen.nl)
BG_DARK       = (13, 17, 23)        # near-black
BG_CARD       = (22, 28, 38)        # card background
ACCENT        = (196, 98, 45)       # terracotta brand colour
ACCENT_LIGHT  = (230, 130, 70)      # lighter terracotta
WHITE         = (255, 255, 255)
GREY_LIGHT    = (180, 190, 200)
GREY_MID      = (100, 115, 130)
GREEN_BRIGHT  = (0, 210, 100)       # WAAR answer
RED_BRIGHT    = (220, 50, 50)       # NIET WAAR answer
GOLD          = (255, 200, 50)      # countdown / highlight

# ─── Font loader ──────────────────────────────────────────────────────────────
def load_font(size, bold=False, extrabold=False):
    """Load Montserrat variable font (falls back to Liberation Sans)."""
    var_path = os.path.join(FONT_DIR, "Montserrat-Variable.ttf")
    lib_bold = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    lib_reg  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
    try:
        return ImageFont.truetype(var_path, size)
    except Exception:
        path = lib_bold if (bold or extrabold) else lib_reg
        return ImageFont.truetype(path, size)


# ─── Drawing helpers ──────────────────────────────────────────────────────────
def rounded_rect(draw, xy, radius, fill, outline=None, outline_width=0):
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill,
                           outline=outline, width=outline_width)


def draw_text_centered(draw, text, y, font, color=WHITE, max_width=None, line_spacing=1.15):
    """Draw horizontally centred (and optionally wrapped) text."""
    if max_width:
        # Estimate chars per line
        avg_char_w = font.getlength("A")
        chars_per_line = max(1, int(max_width / avg_char_w))
        lines = textwrap.wrap(text, width=chars_per_line)
    else:
        lines = [text]

    _, _, _, line_h = font.getbbox("Ag")
    total_h = len(lines) * line_h * line_spacing

    current_y = y - total_h / 2
    for line in lines:
        w = font.getlength(line)
        draw.text(((W - w) / 2, current_y), line, font=font, fill=color)
        current_y += line_h * line_spacing
    return current_y  # return bottom y


def draw_gradient_bg(img):
    """Apply a subtle radial gradient overlay to the background."""
    arr = np.array(img, dtype=np.float32)
    cx, cy = W / 2, H * 0.4
    Y, X = np.ogrid[:H, :W]
    dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
    max_dist = np.sqrt(cx**2 + cy**2)
    mask = 1 - np.clip(dist / max_dist, 0, 1) * 0.4
    for c in range(3):
        arr[:, :, c] = np.clip(arr[:, :, c] * mask, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def draw_dots_pattern(draw, color=(255, 255, 255, 18)):
    """Draw a subtle dot grid pattern in the background."""
    spacing = 60
    r = 3
    for x in range(0, W, spacing):
        for y in range(0, H, spacing):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


# ─── Frame builders ───────────────────────────────────────────────────────────
def make_base_frame():
    """Create the base background frame."""
    img = Image.new("RGBA", (W, H), BG_DARK + (255,))
    draw = ImageDraw.Draw(img)

    # Subtle dot grid
    draw_dots_pattern(draw)

    # Top accent bar
    draw.rectangle([0, 0, W, 12], fill=ACCENT)

    # Bottom accent bar
    draw.rectangle([0, H - 12, W, H], fill=ACCENT)

    return img


def make_brand_bar(draw):
    """Draw the brand name + URL at the bottom."""
    font_brand = load_font(36, bold=True)
    font_url   = load_font(28)

    # Semi-transparent pill
    bar_y = H - 130
    rounded_rect(draw, [60, bar_y, W - 60, bar_y + 90], 45,
                 fill=(196, 98, 45, 200))

    draw_text_centered(draw, "🎯  ONLINEPUBQUIZKOPEN.NL", bar_y + 30,
                       font_brand, WHITE)
    draw_text_centered(draw, "Bestel jouw pubquiz →", bar_y + 65,
                       font_url, (255, 220, 180))


def make_topic_badge(draw, topic):
    """Draw the topic badge at the top."""
    font = load_font(38, bold=True)
    text = topic.upper()
    tw = font.getlength(text)
    pad_x, pad_y = 40, 18
    bx1 = (W - tw) / 2 - pad_x
    bx2 = (W + tw) / 2 + pad_x
    by1 = 80
    by2 = by1 + 60 + pad_y * 2

    rounded_rect(draw, [bx1, by1, bx2, by2], 30, fill=ACCENT)
    draw.text(((W - tw) / 2, by1 + pad_y), text, font=font, fill=WHITE)


def make_question_card(draw, question):
    """Draw the main question card."""
    card_x1, card_y1 = 60, 220
    card_x2, card_y2 = W - 60, 820

    # Card shadow (offset rectangle)
    rounded_rect(draw, [card_x1 + 8, card_y1 + 8, card_x2 + 8, card_y2 + 8],
                 32, fill=(0, 0, 0, 80))

    # Card body
    rounded_rect(draw, [card_x1, card_y1, card_x2, card_y2],
                 32, fill=BG_CARD, outline=ACCENT, outline_width=3)

    # "VRAAG" label
    font_label = load_font(32, bold=True)
    label = "VRAAG"
    lw = font_label.getlength(label)
    draw.text(((W - lw) / 2, card_y1 + 40), label, font=font_label, fill=ACCENT_LIGHT)

    # Divider line
    draw.line([(card_x1 + 60, card_y1 + 90), (card_x2 - 60, card_y1 + 90)],
              fill=ACCENT, width=2)

    # Question text
    font_q = load_font(58, bold=True)
    draw_text_centered(draw, question,
                       (card_y1 + card_y2) / 2 + 30,
                       font_q, WHITE,
                       max_width=card_x2 - card_x1 - 80)


def make_countdown_frame(draw, seconds_left, total=5):
    """Draw the countdown timer circle."""
    cx, cy = W // 2, 960
    r_outer = 130
    r_inner = 100

    # Background circle
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
                 fill=(30, 40, 55))

    # Progress arc
    progress = 1 - (seconds_left / total)
    start_angle = -90
    end_angle = start_angle + (360 * (1 - progress))
    draw.arc([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
             start=start_angle, end=end_angle, fill=ACCENT, width=14)

    # Inner circle
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner],
                 fill=BG_CARD)

    # Number
    font_num = load_font(90, extrabold=True)
    num_text = str(max(0, int(seconds_left)))
    nw = font_num.getlength(num_text)
    _, _, _, nh = font_num.getbbox(num_text)
    draw.text(((W - nw) / 2, cy - nh / 2 - 10), num_text,
              font=font_num, fill=GOLD)

    # "Weet jij het?" label
    font_sub = load_font(34)
    sub = "Weet jij het?"
    sw = font_sub.getlength(sub)
    draw.text(((W - sw) / 2, cy + r_outer + 20), sub,
              font=font_sub, fill=GREY_LIGHT)


def make_answer_card(draw, answer_text, is_correct, fun_fact):
    """Draw the answer reveal card."""
    is_waar = is_correct
    bg_color = (0, 140, 70) if is_waar else (180, 30, 30)
    # Use ASCII symbols that render correctly in Liberation Sans
    icon_text = "V" if is_waar else "X"
    label = "WAAR!" if is_waar else "NIET WAAR!"

    # Main answer card
    card_x1, card_y1 = 60, 220
    card_x2, card_y2 = W - 60, 680

    rounded_rect(draw, [card_x1 + 8, card_y1 + 8, card_x2 + 8, card_y2 + 8],
                 32, fill=(0, 0, 0, 80))
    rounded_rect(draw, [card_x1, card_y1, card_x2, card_y2],
                 32, fill=bg_color)

    # Big icon circle — dark circle with white letter
    cx = W // 2
    icon_cy = card_y1 + 150
    r = 90
    # Outer glow ring
    draw.ellipse([cx - r - 8, icon_cy - r - 8, cx + r + 8, icon_cy + r + 8],
                 fill=(255, 255, 255, 40))
    # Dark circle (so letter is visible)
    draw.ellipse([cx - r, icon_cy - r, cx + r, icon_cy + r],
                 fill=(0, 0, 0, 120))
    font_icon = load_font(120, extrabold=True)
    iw = font_icon.getlength(icon_text)
    _, _, _, ih = font_icon.getbbox(icon_text)
    draw.text(((W - iw) / 2, icon_cy - ih / 2 - 5), icon_text,
              font=font_icon, fill=WHITE)

    # Answer label
    font_label = load_font(80, extrabold=True)
    lw = font_label.getlength(label)
    draw.text(((W - lw) / 2, card_y1 + 310), label, font=font_label, fill=WHITE)

    # Fun fact card
    ff_y1 = 720
    ff_y2 = 1150
    rounded_rect(draw, [60, ff_y1, W - 60, ff_y2], 28, fill=BG_CARD,
                 outline=GREY_MID, outline_width=2)

    font_ff_label = load_font(32, bold=True)
    ff_label = "WIST JE DAT..."
    ffw = font_ff_label.getlength(ff_label)
    # Draw gold accent bar left of label
    draw.rectangle([80, ff_y1 + 30, 90, ff_y1 + 75], fill=GOLD)
    draw.text((110, ff_y1 + 30), ff_label, font=font_ff_label, fill=GOLD)

    draw.line([(80, ff_y1 + 90), (W - 80, ff_y1 + 90)],
              fill=GREY_MID, width=1)

    font_ff = load_font(46)
    draw_text_centered(draw, fun_fact,
                       (ff_y1 + ff_y2) / 2 + 30,
                       font_ff, GREY_LIGHT,
                       max_width=W - 160)

    # CTA section below fun fact
    cta_y = ff_y2 + 40
    rounded_rect(draw, [60, cta_y, W - 60, cta_y + 90], 45, fill=ACCENT)
    font_cta = load_font(36, bold=True)
    cta_text = "Bestel jouw pubquiz op onlinepubquizkopen.nl"
    draw_text_centered(draw, cta_text, cta_y + 45, font_cta, WHITE,
                       max_width=W - 160)


# ─── Frame sequence generators ────────────────────────────────────────────────
def generate_question_frames(topic, question, n_countdown=5):
    """
    Generate all frames for the question phase.
    Returns list of PIL Image objects.
    """
    frames = []
    total_frames = (n_countdown + 1) * FPS  # +1s for question display before countdown

    for i in range(total_frames):
        t = i / FPS  # time in seconds

        base = make_base_frame()
        draw = ImageDraw.Draw(base, "RGBA")

        make_topic_badge(draw, topic)
        make_question_card(draw, question)

        if t >= 1.0:
            seconds_left = n_countdown - (t - 1.0)
            make_countdown_frame(draw, seconds_left, total=n_countdown)
        else:
            # "Get ready" phase
            font_ready = load_font(44)
            msg = "Denk snel na..."
            mw = font_ready.getlength(msg)
            draw.text(((W - mw) / 2, 930), msg, font=font_ready, fill=GREY_LIGHT)

        make_brand_bar(draw)
        frames.append(base.convert("RGB"))

    return frames


def generate_answer_frames(topic, answer_text, is_correct, fun_fact, duration=4):
    """
    Generate all frames for the answer reveal phase.
    Returns list of PIL Image objects.
    """
    frames = []
    total_frames = duration * FPS

    for i in range(total_frames):
        base = make_base_frame()
        draw = ImageDraw.Draw(base, "RGBA")

        make_topic_badge(draw, topic)
        make_answer_card(draw, answer_text, is_correct, fun_fact)
        make_brand_bar(draw)

        frames.append(base.convert("RGB"))

    return frames


def generate_all_frames(topic, question, answer, fun_fact):
    """
    Generate the complete frame sequence for a Short.
    Question phase (6s) + Answer phase (4s) = 10s total
    """
    is_correct = str(answer).lower() in ("waar", "true", "yes", "ja", "1")
    q_frames = generate_question_frames(topic, question, n_countdown=5)
    a_frames = generate_answer_frames(topic, answer, is_correct, fun_fact, duration=4)
    return q_frames + a_frames
