"""Quick test: render one video without uploading."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_video import build_video

OUTPUT = os.path.join(os.path.dirname(__file__), "output", "test_preview.mp4")

build_video(
    topic    = "WK 2026 Voetbal",
    question = "Het WK 2026 wordt gespeeld in drie landen tegelijk.",
    answer   = "Waar",
    fun_fact = "Het is de eerste keer dat het WK samen door Canada, de VS én Mexico wordt georganiseerd!",
    output_path = OUTPUT
)
print(f"\n✓ Preview opgeslagen: {OUTPUT}")
