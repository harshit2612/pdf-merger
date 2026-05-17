import os
import uuid
import threading
import time
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from pypdf import PdfWriter, PdfReader
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "/tmp/pdf_uploads"
MERGED_FOLDER = "/tmp/pdf_merged"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MERGED_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def delete_file_after_delay(filepath, delay=10):
    """Delete a file after a short delay to ensure download completes."""
    def _delete():
        time.sleep(delay)
        if os.path.exists(filepath):
            os.remove(filepath)
    thread = threading.Thread(target=_delete, daemon=True)
    thread.start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/merge", methods=["POST"])
def merge_pdfs():
    if "files" not in request.files:
        return jsonify({"error": "No files provided"}), 400

    files = request.files.getlist("files")
    output_name = request.form.get("output_name", "merged").strip()

    if not output_name:
        output_name = "merged"

    output_name = secure_filename(output_name)
    if not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"

    if len(files) < 2:
        return jsonify({"error": "Please upload at least 2 PDF files"}), 400

    for f in files:
        if not allowed_file(f.filename):
            return jsonify({"error": f"'{f.filename}' is not a valid PDF file"}), 400

    session_id = str(uuid.uuid4())
    session_upload_dir = os.path.join(UPLOAD_FOLDER, session_id)
    os.makedirs(session_upload_dir, exist_ok=True)

    saved_paths = []
    try:
        for idx, f in enumerate(files):
            filename = secure_filename(f.filename) or f"file_{idx}.pdf"
            path = os.path.join(session_upload_dir, f"{idx}_{filename}")
            f.save(path)
            saved_paths.append(path)

        writer = PdfWriter()
        total_pages = 0
        for path in saved_paths:
            reader = PdfReader(path)
            for page in reader.pages:
                writer.add_page(page)
            total_pages += len(reader.pages)

        merged_path = os.path.join(MERGED_FOLDER, f"{session_id}_{output_name}")
        with open(merged_path, "wb") as out_f:
            writer.write(out_f)

    except Exception as e:
        return jsonify({"error": f"Failed to merge PDFs: {str(e)}"}), 500
    finally:
        for path in saved_paths:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(session_upload_dir):
            try:
                os.rmdir(session_upload_dir)
            except OSError:
                pass

    return jsonify({
        "success": True,
        "session_id": session_id,
        "output_name": output_name,
        "total_pages": total_pages,
        "file_count": len(files)
    })


@app.route("/api/download/<session_id>/<filename>", methods=["GET"])
def download_merged(session_id, filename):
    safe_filename = secure_filename(filename)
    filepath = os.path.join(MERGED_FOLDER, f"{session_id}_{safe_filename}")

    if not os.path.exists(filepath):
        return jsonify({"error": "File not found or already downloaded"}), 404

    delete_file_after_delay(filepath, delay=10)

    return send_file(
        filepath,
        as_attachment=True,
        download_name=safe_filename,
        mimetype="application/pdf"
    )


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
