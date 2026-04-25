from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import uuid, os, base64
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

app = Flask(__name__)

# ========================
# CONFIG
# ========================
PDF_FOLDER = "pdfs"
os.makedirs(PDF_FOLDER, exist_ok=True)

TOKENS = {
    "PCKONVEKSI": {"used": False},
    "CLIENT456": {"used": False}
}

# ========================
# ROUTES
# ========================

@app.route("/")
def index():
    return render_template("denied.html")


@app.route("/mou/<token>")
def mou(token):
    if token not in TOKENS or TOKENS[token]["used"]:
        return "Link tidak valid atau sudah digunakan", 403
    return render_template("index.html", token=token)


# ========================
# SUBMIT
# ========================

@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json

    token = data.get("token")
    ttd1 = data.get("ttd1")
    ttd2 = data.get("ttd2")

    if token not in TOKENS or TOKENS[token]["used"]:
        return jsonify({"ok": False, "error": "Token tidak valid"})

    TOKENS[token]["used"] = True

    doc_id = str(uuid.uuid4())[:6]
    nomor = f"MOU-{datetime.now().strftime('%Y%m%d')}-{doc_id}"
    waktu = datetime.now().strftime("%d %B %Y %H:%M")

    file_path = os.path.join(PDF_FOLDER, f"{doc_id}.pdf")

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []

    # ===== JUDUL =====
    content.append(Paragraph("<b>MEMORANDUM OF UNDERSTANDING</b>", styles["Title"]))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f"Nomor: {nomor}", styles["Normal"]))
    content.append(Spacer(1, 12))

    # ===== PIHAK =====
    content.append(Paragraph("<b>Pihak Pertama</b>", styles["Heading3"]))
    content.append(Paragraph(f"{data.get('nama1')} - {data.get('jabatan1')}", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>Pihak Kedua</b>", styles["Heading3"]))
    content.append(Paragraph(f"{data.get('nama2')} - {data.get('jabatan2')}", styles["Normal"]))
    content.append(Spacer(1, 12))

    # ===== ISI =====
    content.append(Paragraph("<b>Tujuan</b>", styles["Heading3"]))
    content.append(Paragraph(data.get("tujuan"), styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>Ruang Lingkup</b>", styles["Heading3"]))
    content.append(Paragraph(data.get("ruang_lingkup"), styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>Kewajiban</b>", styles["Heading3"]))
    content.append(Paragraph(f"Pihak 1: {data.get('kewajiban1')}", styles["Normal"]))
    content.append(Paragraph(f"Pihak 2: {data.get('kewajiban2')}", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph(
        f"Berlaku dari {data.get('tanggal_mulai')} sampai {data.get('tanggal_selesai')}",
        styles["Normal"]
    ))

    content.append(Spacer(1, 30))

    # ===== TANDA TANGAN =====
    sig1_path = os.path.join(PDF_FOLDER, f"{doc_id}_1.png")
    sig2_path = os.path.join(PDF_FOLDER, f"{doc_id}_2.png")

    if ttd1 and "," in ttd1:
        with open(sig1_path, "wb") as f:
            f.write(base64.b64decode(ttd1.split(",")[1]))

    if ttd2 and "," in ttd2:
        with open(sig2_path, "wb") as f:
            f.write(base64.b64decode(ttd2.split(",")[1]))

    content.append(Paragraph("<b>Tanda Tangan</b>", styles["Heading3"]))
    content.append(Spacer(1, 20))

    if os.path.exists(sig1_path):
        content.append(Paragraph("Pihak Pertama", styles["Normal"]))
        content.append(Image(sig1_path, width=120, height=60))
        content.append(Spacer(1, 20))

    if os.path.exists(sig2_path):
        content.append(Paragraph("Pihak Kedua", styles["Normal"]))
        content.append(Image(sig2_path, width=120, height=60))

content.append(Paragraph("<b>Tanda Tangan</b>", styles["Heading3"]))
content.append(Spacer(1, 20))

if os.path.exists(sig1_path):
    content.append(Paragraph("Pihak Pertama", styles["Normal"]))
    content.append(Image(sig1_path, width=120, height=60))
    content.append(Spacer(1, 20))

if os.path.exists(sig2_path):
    content.append(Paragraph("Pihak Kedua", styles["Normal"]))
    content.append(Image(sig2_path, width=120, height=60))

    # ===== BUILD PDF =====
    doc.build(content)

    return jsonify({
        "ok": True,
        "id": doc_id,
        "nomor": nomor,
        "waktu": waktu
    })


# ========================
# DOWNLOAD
# ========================

@app.route("/download/<id>")
def download(id):
    path = os.path.join(PDF_FOLDER, f"{id}.pdf")
    return send_file(path, as_attachment=True)


# ========================
# RUN
# ========================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
