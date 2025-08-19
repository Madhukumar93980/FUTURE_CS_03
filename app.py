from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from werkzeug.utils import secure_filename
from cryptography.fernet import Fernet
import os
import io

# Flask setup
app = Flask(__name__)
app.secret_key = "supersecret"  # required for flash messages

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Encryption key setup
KEY_FILE = os.path.join(BASE_DIR, "secret.key")

def load_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        return key

fernet = Fernet(load_key())

# Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/encrypt_upload", methods=["GET", "POST"])
def encrypt_upload():
    if request.method == "POST":
        file = request.files.get("file")
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            with open(filepath, "rb") as f:
                encrypted_data = fernet.encrypt(f.read())

            encrypted_filename = "enc_" + filename
            encrypted_path = os.path.join(UPLOAD_FOLDER, encrypted_filename)

            # Save encrypted file in uploads/
            with open(encrypted_path, "wb") as f:
                f.write(encrypted_data)

            # Show success page with download + back to home
            return render_template("success.html", filename=encrypted_filename, action="encrypted")

    return render_template("preview.html", action="encrypt")


@app.route("/decrypt_upload", methods=["GET", "POST"])
def decrypt_upload():
    if request.method == "POST":
        file = request.files.get("file")
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            try:
                with open(filepath, "rb") as f:
                    decrypted_data = fernet.decrypt(f.read())

                decrypted_filename = "dec_" + filename
                decrypted_path = os.path.join(UPLOAD_FOLDER, decrypted_filename)

                with open(decrypted_path, "wb") as f:
                    f.write(decrypted_data)

                # Show success page with download + back to home
                return render_template("success.html", filename=decrypted_filename, action="decrypted")

            except Exception:
                flash("❌ Error: Invalid decryption or wrong file!")
                return redirect(url_for("decrypt_upload"))

    return render_template("preview.html", action="decrypt")

@app.route("/download/<filename>")
def download(filename):
    path = os.path.join(UPLOAD_FOLDER, secure_filename(filename))
    if os.path.exists(path):
        return send_file(
            path,
            as_attachment=True,
            download_name=filename
        )
    else:
        flash("File not found!")
        return redirect(url_for("index"))

# Run app
if __name__ == "__main__":
    app.run(debug=True)
