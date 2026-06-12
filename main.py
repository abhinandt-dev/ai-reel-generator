from flask import Flask, render_template, request, jsonify
import uuid, os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'user_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB per file

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB total upload limit

os.makedirs('static/reels', exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create", methods=["GET", "POST"])
def create():
    myid = uuid.uuid1()
    if request.method == "POST":
        rec_id = request.form.get("uuid", "").strip()
        desc = request.form.get("text", "").strip()

        # Validate inputs
        if not rec_id:
            return render_template("create.html", myid=myid, submitted=False, error="Invalid session. Please try again.")
        if not desc:
            return render_template("create.html", myid=myid, submitted=False, error="Please enter some text for the voiceover.")

        folder_path = os.path.join(app.config['UPLOAD_FOLDER'], rec_id)
        os.makedirs(folder_path, exist_ok=True)

        input_files = []
        seen = set()
        for key in request.files:
            file = request.files[key]
            if file and file.filename:
                if not allowed_file(file.filename):
                    return render_template("create.html", myid=myid, submitted=False, error=f"File '{file.filename}' is not allowed. Only JPG and PNG accepted.")
                filename = secure_filename(file.filename)
                if filename not in seen:
                    seen.add(filename)
                    file.save(os.path.join(folder_path, filename))
                    input_files.append(filename)

        if not input_files:
            return render_template("create.html", myid=myid, submitted=False, error="Please upload at least one image.")

        # Save description
        with open(os.path.join(folder_path, "desc.txt"), "w") as f:
            f.write(desc)

        # Write input.txt
        with open(os.path.join(folder_path, "input.txt"), "w") as f:
            for fl in input_files:
                full_path = os.path.abspath(os.path.join(folder_path, fl))
                f.write(f"file '{full_path}'\nduration 3\n")

        return render_template("create.html", myid=myid, submitted=True, rec_id=rec_id)

    return render_template("create.html", myid=myid, submitted=False)

@app.route("/status/<rec_id>")
def status(rec_id):
    if not rec_id:
        return jsonify({"status": "error", "message": "Invalid ID"})
    reel_path = f"static/reels/{rec_id}.mp4"
    if os.path.exists(reel_path):
        size = os.path.getsize(reel_path)
        if size < 10000:
            return jsonify({"status": "error", "message": "Reel generation failed"})
        return jsonify({"status": "done", "url": f"/static/reels/{rec_id}.mp4"})
    try:
        with open("done.txt", "r") as f:
            done = f.read()
        if rec_id in done:
            return jsonify({"status": "error", "message": "Processing failed"})
    except FileNotFoundError:
        pass
    return jsonify({"status": "processing"})

@app.route("/gallery")
def gallery():
    reels = []
    reel_dir = "static/reels"
    if os.path.exists(reel_dir):
        for fname in os.listdir(reel_dir):
            if fname.endswith(".mp4"):
                rec_id = fname.replace(".mp4", "")
                reel_path = os.path.join(reel_dir, fname)
                if os.path.getsize(reel_path) < 10000:
                    continue  # skip broken reels
                desc_path = f"user_uploads/{rec_id}/desc.txt"
                try:
                    desc = open(desc_path).read()
                except FileNotFoundError:
                    desc = "No description"
                reels.append({"id": rec_id, "url": f"/static/reels/{fname}", "desc": desc})
    return render_template("gallery.html", reels=reels)

@app.errorhandler(413)
def too_large(e):
    return render_template("create.html", myid=uuid.uuid1(), submitted=False, error="Upload too large. Maximum total size is 50MB."), 413

@app.errorhandler(404)
def not_found(e):
    return render_template("index.html"), 404

@app.errorhandler(500)
def server_error(e):
    return render_template("index.html"), 500

if __name__ == "__main__":
    app.run(debug=True)