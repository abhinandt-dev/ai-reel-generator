import os, time, subprocess
from txttoaudio import text_to_speech_file

MAX_RETRIES = 3

def texttoaudio(folder):
    desc_path = f"user_uploads/{folder}/desc.txt"
    if not os.path.exists(desc_path):
        raise FileNotFoundError(f"desc.txt missing for {folder}")
    with open(desc_path) as f:
        text = f.read().strip()
    if not text:
        raise ValueError(f"Empty text in {folder}")
    print(f"Generating audio for: {folder}")
    text_to_speech_file(text, folder)

def create_reel(folder):
    audio_file = f"user_uploads/{folder}/audio.mp3"
    output_mp4 = f"static/reels/{folder}.mp4"
    input_txt  = f"user_uploads/{folder}/input.txt"

    if not os.path.exists(audio_file):
        raise FileNotFoundError(f"audio.mp3 missing for {folder}")
    if not os.path.exists(input_txt):
        raise FileNotFoundError(f"input.txt missing for {folder}")

    images = []
    with open(input_txt) as f:
        for line in f:
            line = line.strip()
            if line.startswith("file"):
                path = line.replace("file ", "").strip().strip("'")
                if os.path.exists(path):
                    images.append(path)
                else:
                    print(f"Warning: image not found: {path}")

    if not images:
        raise FileNotFoundError(f"No valid images found for {folder}")

    inputs = []
    for img in images:
        inputs += ["-loop", "1", "-t", "3", "-i", img]
    inputs += ["-i", audio_file]

    n = len(images)
    filter_parts = []
    for i in range(n):
        filter_parts.append(
            f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
            f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=30[v{i}]"
        )
    concat_inputs = "".join([f"[v{i}]" for i in range(n)])
    filter_parts.append(f"{concat_inputs}concat=n={n}:v=1:a=0[vout]")
    filter_complex = ";".join(filter_parts)

    command = ["ffmpeg", "-y"] + inputs + [
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", f"{n}:a",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        output_mp4
    ]

    print(f"Running ffmpeg for {folder}...")
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr[-500:]}")

    size = os.path.getsize(output_mp4)
    if size < 10000:
        raise RuntimeError(f"Output file too small ({size} bytes) — ffmpeg likely failed silently")

    print(f"Reel saved: {output_mp4} ({size} bytes)")

def process_folder(folder):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            texttoaudio(folder)
            create_reel(folder)
            return True
        except Exception as e:
            print(f"Attempt {attempt}/{MAX_RETRIES} failed for {folder}: {e}")
            if attempt == MAX_RETRIES:
                print(f"Giving up on {folder} after {MAX_RETRIES} attempts")
                return False
            time.sleep(2)
    return False

if __name__ == "__main__":
    os.makedirs("static/reels", exist_ok=True)
    os.makedirs("user_uploads", exist_ok=True)

    if not os.path.exists("done.txt"):
        open("done.txt", "w").close()

    while True:
        print("Checking for new uploads...")
        try:
            with open("done.txt", "r") as f:
                done_folders = [l.strip() for l in f.readlines()]

            for folder in os.listdir("user_uploads"):
                folder_path = f"user_uploads/{folder}"
                if not os.path.isdir(folder_path):
                    continue
                if folder not in done_folders:
                    success = process_folder(folder)
                    if success:
                        print(f"Successfully processed: {folder}")
                    else:
                        print(f"Failed to process: {folder}")
                    with open("done.txt", "a") as f:
                        f.write(folder + "\n")

        except Exception as e:
            print(f"Worker error: {e}")

        time.sleep(4)