from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import sqlite3
import os
import uuid
import subprocess
import json

app = Flask(__name__)

# ================= PATHS =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "uploads"
)

DB_PATH = os.path.join(
    BASE_DIR,
    "..",
    "database",
    "consultbae.db"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ================= DATABASE =================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            filename TEXT NOT NULL,
            duration REAL,
            sample_rate REAL,
            bitrate REAL,
            loudness REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ================= AUDIO METADATA =================

def get_audio_metadata(filepath):

    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries",
        "format=duration,bit_rate",
        "-show_entries",
        "stream=sample_rate,bit_rate",
        "-of", "json",
        filepath
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise Exception("Could not read audio file.")

    data = json.loads(result.stdout)

    # Duration
    duration = None

    format_data = data.get("format", {})

    if format_data.get("duration"):
        duration = float(
            format_data["duration"]
        )

    # Sample rate
    sample_rate = None

    streams = data.get("streams", [])

    if streams:

        stream = streams[0]

        if stream.get("sample_rate"):
            sample_rate = (
                float(stream["sample_rate"]) / 1000
            )

    # Bitrate
    bitrate = None

    if streams:

        if streams[0].get("bit_rate"):

            bitrate = (
                float(streams[0]["bit_rate"]) / 1000
            )

    # If stream bitrate is unavailable,
    # use format bitrate
    if bitrate is None:

        if format_data.get("bit_rate"):

            bitrate = (
                float(format_data["bit_rate"]) / 1000
            )

    return duration, sample_rate, bitrate


# ================= LOUDNESS =================

def get_loudness(filepath):

    command = [
        "ffmpeg",
        "-i",
        filepath,
        "-af",
        "volumedetect",
        "-f",
        "null",
        "-"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    for line in result.stderr.splitlines():

        if "mean_volume:" in line:

            try:

                value = (
                    line
                    .split("mean_volume:")[1]
                    .strip()
                    .split(" ")[0]
                )

                return float(value)

            except Exception:
                pass

    return None


# ================= CONVERT AUDIO =================

def convert_to_mp3(input_file):

    output_filename = (
        uuid.uuid4().hex + ".mp3"
    )

    output_path = os.path.join(
        UPLOAD_FOLDER,
        output_filename
    )

    command = [
        "ffmpeg",
        "-y",
        "-i",
        input_file,
        "-vn",
        "-codec:a",
        "libmp3lame",
        "-b:a",
        "128k",
        output_path
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        raise Exception(
            "Audio conversion failed."
        )

    return output_filename, output_path


# ================= HOME PAGE =================

@app.route("/")
def index():

    conn = get_db()

    submissions = conn.execute("""
        SELECT *
        FROM submissions
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        submissions=submissions
    )


# ================= SUBMIT AUDIO =================

@app.route("/submit", methods=["POST"])
def submit():

    name = request.form.get(
        "name",
        ""
    ).strip()

    phone = request.form.get(
        "phone",
        ""
    ).strip()

    audio = request.files.get("audio")

    # Check required fields
    if not name or not phone or not audio:

        return (
            "Name, phone and audio are required.",
            400
        )

    if audio.filename == "":

        return (
            "Please select an audio file.",
            400
        )

    # Allowed formats
    extension = os.path.splitext(
        audio.filename
    )[1].lower()

    allowed_formats = {
        ".wav",
        ".mp3",
        ".m4a",
        ".ogg",
        ".webm",
        ".flac",
        ".mp4"
    }

    if extension not in allowed_formats:

        return (
            "Unsupported audio format.",
            400
        )

    # Temporary filename
    temp_filename = (
        uuid.uuid4().hex + extension
    )

    temp_path = os.path.join(
        UPLOAD_FOLDER,
        temp_filename
    )

    # Save uploaded audio
    audio.save(temp_path)

    try:

        # Extract metadata
        duration, sample_rate, bitrate = (
            get_audio_metadata(temp_path)
        )

        # Extract loudness
        loudness = get_loudness(temp_path)

        # Browser-friendly playback
        if extension in {".mp3", ".wav"}:

            final_filename = temp_filename

        else:

            final_filename, final_path = (
                convert_to_mp3(temp_path)
            )

            # Remove original file
            if os.path.exists(temp_path):
                os.remove(temp_path)

        # Save record in Task 1 database
        conn = get_db()

        conn.execute("""
            INSERT INTO submissions
            (
                name,
                phone,
                filename,
                duration,
                sample_rate,
                bitrate,
                loudness
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            phone,
            final_filename,
            duration,
            sample_rate,
            bitrate,
            loudness
        ))

        conn.commit()
        conn.close()

    except Exception as error:

        if os.path.exists(temp_path):
            os.remove(temp_path)

        return (
            f"Audio processing failed: {error}"
        ), 400

    return redirect(
        url_for("index")
    )


# ================= AUDIO PLAYBACK =================

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    if not os.path.exists(filepath):

        return (
            "Audio file not found.",
            404
        )

    return send_from_directory(
        UPLOAD_FOLDER,
        filename,
        as_attachment=False
    )


# ================= RUN APP =================

if __name__ == "__main__":

    init_db()

    app.run(
        debug=True
    )