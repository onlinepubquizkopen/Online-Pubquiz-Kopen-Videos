"""
Preview: render 3 key frames as PNG images to check the design.
Much faster than rendering the full video.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from renderer import (
    make_base_frame, make_topic_badge, make_question_card,
    make_countdown_frame, make_answer_card, make_brand_bar,
    ImageDraw
)

OUT = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUT, exist_ok=True)

TOPIC    = "WK 2026 Voetbal"
QUESTION = "Het WK 2026 wordt gespeeld in drie landen tegelijk."
ANSWER   = "Waar"
FUN_FACT = "Het is de eerste keer dat het WK samen door Canada, de VS én Mexico wordt georganiseerd — 16 speelsteden!"

# Frame 1: Question screen (t=0, before countdown)
img = make_base_frame()
draw = ImageDraw.Draw(img, "RGBA")
make_topic_badge(draw, TOPIC)
make_question_card(draw, QUESTION)
from renderer import load_font, W, GREY_LIGHT
font_ready = load_font(44)
msg = "Denk snel na..."
mw = font_ready.getlength(msg)
draw.text(((W - mw) / 2, 930), msg, font=font_ready, fill=GREY_LIGHT)
make_brand_bar(draw)
img.convert("RGB").save(os.path.join(OUT, "preview_1_question.png"))
print("✓ preview_1_question.png")

# Frame 2: Countdown (3 seconds left)
img = make_base_frame()
draw = ImageDraw.Draw(img, "RGBA")
make_topic_badge(draw, TOPIC)
make_question_card(draw, QUESTION)
make_countdown_frame(draw, 3, total=5)
make_brand_bar(draw)
img.convert("RGB").save(os.path.join(OUT, "preview_2_countdown.png"))
print("✓ preview_2_countdown.png")

# Frame 3: Answer reveal
img = make_base_frame()
draw = ImageDraw.Draw(img, "RGBA")
make_topic_badge(draw, TOPIC)
make_answer_card(draw, ANSWER, True, FUN_FACT)
make_brand_bar(draw)
img.convert("RGB").save(os.path.join(OUT, "preview_3_answer.png"))
print("✓ preview_3_answer.png")

print("\nAlle preview frames opgeslagen in output/")
