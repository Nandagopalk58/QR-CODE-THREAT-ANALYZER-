from flask import Flask, render_template, request, jsonify
import cv2
from pyzbar import pyzbar
import validators
import requests
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==========================
# QR Data Analysis
# ==========================
def analyze_qr_data(data):
    result = {"data": data, "type": "text", "analysis": [], "link": None}

    if validators.url(data):
        result["type"] = "url"
        result["link"] = data
        try:
            response = requests.get(data, timeout=5)
            if response.status_code == 200:
                result["analysis"].append(f"✅ URL reachable ({response.status_code}) — Seems Safe.")
            else:
                result["analysis"].append(f"⚠️ URL reachable but returned status {response.status_code}")
        except Exception as e:
            result["analysis"].append("🚨 This link might be unsafe or phishing-related.")
            result["analysis"].append(str(e))
    else:
        result["analysis"].append("ℹ️ This QR code contains plain text data, not a URL.")

    return result


# ==========================
# Home Page
# ==========================
@app.route("/")
def index():
    return render_template("index.html")


# ==========================
# Upload Image (File Scan)
# ==========================
@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("qrimage")  # Ensure input name = qrimage
    if not file:
        return render_template("result.html", error="❌ No file uploaded")

    # Save file
    file_path = os.path.join(UPLOAD_FOLDER, "uploaded.png")
    file.save(file_path)

    # Read with OpenCV
    image = cv2.imread(file_path)

    if image is None:
        return render_template("result.html", error="❌ Uploaded file is not a valid image")

    decoded = pyzbar.decode(image)

    if not decoded:
        return render_template("result.html", error="❌ No QR code detected in the image")

    results = []
    for obj in decoded:
        try:
            data = obj.data.decode("utf-8")
            results.append(analyze_qr_data(data))
        except:
            results.append({"data": "Unreadable QR", "analysis": ["❌ Could not decode QR data"]})

    return render_template("result.html", results=results)


# ==========================
# Analyze from Camera (AJAX)
# ==========================
@app.route("/analyze", methods=["POST"])
def analyze():
    qr_data = request.form.get("qr_data")
    if not qr_data:
        return jsonify({"error": "No QR data received"}), 400

    result = analyze_qr_data(qr_data)
    return jsonify(result)


# ==========================
# Run App
# ==========================
if __name__ == "__main__":
    app.run(debug=True)
