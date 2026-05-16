"""
OnlinePubquizKopen — YouTube Shorts Pipeline
Reads questions from CSV, renders video (disk-based, low RAM), uploads to YouTube.
"""

import os
import sys
import csv
import argparse
import tempfile
import subprocess
from renderer import generate_all_frames, FPS

# ─── Config ───────────────────────────────────────────────────────────────────
QUESTIONS_CSV = os.path.join(os.path.dirname(__file__), "questions.csv")
OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─── Audio helpers ────────────────────────────────────────────────────────────
def make_tts(text, lang="nl"):
    """Generate TTS audio and return path to temp mp3 file."""
    from gtts import gTTS
    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    gTTS(text=text, lang=lang, slow=False).save(tmp.name)
    return tmp.name


# ─── Video builder (disk-based, low RAM) ─────────────────────────────────────
def build_video(topic, question, answer, fun_fact, output_path):
    """Render a complete Short video using disk-based frame storage."""
    print(f"  → Rendering frames for: {question[:50]}...")

    # Create temp directory for frames
    frames_dir = tempfile.mkdtemp(prefix="pubquiz_frames_")

    try:
        # Generate frames and save directly to disk (batched to save RAM)
        frames = generate_all_frames(topic, question, answer, fun_fact)
        total = len(frames)
        print(f"  → Saving {total} frames to disk...")

        for i, frame in enumerate(frames):
            frame_path = os.path.join(frames_dir, f"frame_{i:05d}.jpg")
            frame.save(frame_path, "JPEG", quality=92)
            # Free memory immediately
            frames[i] = None

        del frames

        print(f"  → {total} frames @ {FPS}fps = {total/FPS:.1f}s")

        # Generate TTS audio
        print("  → Generating voice-over...")
        is_waar = str(answer).lower() in ("waar", "true", "yes", "ja", "1")
        tts_q = f"{topic}. {question} Waar of niet waar?"
        tts_a = f"Het antwoord is: {answer}. {fun_fact}"

        q_audio = make_tts(tts_q)
        a_audio = make_tts(tts_a)

        # Combine audio with ffmpeg (question at 0s, answer at 7s)
        combined_audio = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False).name
        silence_cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", q_audio,
            "-i", a_audio,
            "-filter_complex",
            f"[0]adelay=0|0[a0];[1]adelay=7000|7000[a1];[a0][a1]amix=inputs=2:duration=longest",
            combined_audio
        ]
        subprocess.run(silence_cmd, check=True)

        # Assemble video from frames + audio using ffmpeg directly
        print(f"  → Assembling video with FFmpeg...")
        frame_pattern = os.path.join(frames_dir, "frame_%05d.jpg")

        ffmpeg_cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS),
            "-i", frame_pattern,
            "-i", combined_audio,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            output_path
        ]
        subprocess.run(ffmpeg_cmd, check=True)

        # Cleanup
        os.unlink(q_audio)
        os.unlink(a_audio)
        os.unlink(combined_audio)

        print(f"  ✓ Video saved: {output_path}")
        return output_path

    finally:
        # Always clean up temp frames
        import shutil
        shutil.rmtree(frames_dir, ignore_errors=True)


# ─── CSV reader ───────────────────────────────────────────────────────────────
def read_next_question(csv_path=QUESTIONS_CSV):
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    for i, row in enumerate(rows):
        if row.get("status", "").strip().lower() in ("todo", ""):
            return i, row, rows
    return None, None, rows


def mark_done(csv_path, rows, row_index, youtube_url=""):
    rows[row_index]["status"] = "done"
    rows[row_index]["youtube_url"] = youtube_url
    fieldnames = list(rows[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


# ─── YouTube uploader ─────────────────────────────────────────────────────────
def upload_to_youtube(video_path, title, description, tags=None):
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        import json

        token_path = os.path.join(os.path.dirname(__file__), "youtube_token.json")
        if not os.path.exists(token_path):
            print("  ⚠ No YouTube token found. Run: python make_video.py --auth")
            return None

        creds = Credentials.from_authorized_user_file(token_path)
        youtube = build("youtube", "v3", credentials=creds)

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags or ["pubquiz", "quiz", "shorts", "nederland"],
                "categoryId": "22",
                "defaultLanguage": "nl",
            },
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
        }

        media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"  → Upload: {int(status.progress() * 100)}%")

        url = f"https://youtu.be/{response['id']}"
        print(f"  ✓ Uploaded: {url}")
        return url
    except Exception as e:
        print(f"  ✗ Upload failed: {e}")
        return None


def youtube_auth():
    from google_auth_oauthlib.flow import InstalledAppFlow
    client_secrets = os.path.join(os.path.dirname(__file__), "client_secrets.json")
    if not os.path.exists(client_secrets):
        print("ERROR: client_secrets.json not found.")
        sys.exit(1)
    flow = InstalledAppFlow.from_client_secrets_file(
        client_secrets, scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )
    creds = flow.run_local_server(port=8080)
    token_path = os.path.join(os.path.dirname(__file__), "youtube_token.json")
    with open(token_path, "w") as f:
        f.write(creds.to_json())
    print(f"✓ Token saved to {token_path}")


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--auth",      action="store_true")
    parser.add_argument("--no-upload", action="store_true")
    parser.add_argument("--csv",       default=QUESTIONS_CSV)
    args = parser.parse_args()

    if args.auth:
        youtube_auth()
        return

    print("=" * 60)
    print("OnlinePubquizKopen — YouTube Shorts Pipeline")
    print("=" * 60)

    row_index, row, all_rows = read_next_question(args.csv)
    if row is None:
        print("✓ Geen openstaande vragen. Voeg rijen toe met status='todo'.")
        return

    topic    = row["topic"]
    question = row["question"]
    answer   = row["answer"]
    fun_fact = row["fun_fact"]
    title    = row.get("video_title") or f"Pubquiz: {question[:60]}"

    print(f"\nOnderwerp : {topic}")
    print(f"Vraag     : {question}")
    print(f"Antwoord  : {answer}\n")

    safe = "".join(c for c in topic if c.isalnum() or c in " _-").strip()[:30]
    output_path = os.path.join(OUTPUT_DIR, f"short_{safe.replace(' ', '_')}.mp4")

    build_video(topic, question, answer, fun_fact, output_path)

    youtube_url = ""
    if not args.no_upload:
        desc = (
            f"{question}\n\n💡 {fun_fact}\n\n"
            f"🎯 Bestel jouw complete pubquiz op onlinepubquizkopen.nl\n"
            f"✅ Direct te downloaden | ✅ Compleet pakket\n\n"
            f"#Shorts #Pubquiz #QuizVragen #{topic.replace(' ', '')}"
        )
        youtube_url = upload_to_youtube(output_path, title, desc) or ""

    mark_done(args.csv, all_rows, row_index, youtube_url)
    print(f"\n✓ Klaar! Rij {row_index + 2} gemarkeerd als 'done'.")


if __name__ == "__main__":
    main()
