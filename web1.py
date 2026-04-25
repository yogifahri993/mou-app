from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import uuid, os, base64

app = Flask(__name__)

# ======================
# CONFIG
# ======================
PDF_FOLDER = "pdfs"
os.makedirs(PDF_FOLDER, exist_ok=True)

# mode:
# full = admin (isi semua)
# sign_only = customer (hanya tanda tangan)
TOKENS = {
    "ADMIN123": {"used": False, "mode": "full"},
    "CLIENT123": {"used": False, "mode": "sign_only"}
}

# ======================
# ROUTES
# ======================
@app.route("/")
def index():
    return render_template("denied.html")

@app.route("/mou/<token>")
def mou(token):
    if token not in TOKENS:
        return "Link tidak valid", 403

    return render_template("index.html", token=token, mode=TOKENS[token]["mode"])

@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json
    token = data.get("token")

    if token not in TOKENS or TOKENS[token]["used"]:
        return jsonify({"ok": False, "error": "Token tidak valid"})

    TOKENS[token]["used"] = True

    # ======================
    # GENERATE DATA
    # ======================
    doc_id = str(uuid.uuid4())[:6]
    nomor = f"MOU-{datetime.now().strftime('%Y%m%d')}-{doc_id}"
    waktu = datetime.now().strftime("%d %B %Y %H:%M")

    file_path = os.path.join(PDF_FOLDER, f"{doc_id}.pdf")

    # ======================
    # SIMPAN TTD
    # ======================
    sig1 = data.get("ttd1")
    sig2 = data.get("ttd2")

    sig1_path = os.path.join(PDF_FOLDER, f"{doc_id}_ttd1.png")
    sig2_path = os.path.join(PDF_FOLDER, f"{doc_id}_ttd2.png")

    def save_signature(sig, path):
        if sig and "," in sig:
            img_data = base64.b64decode(sig.split(",")[1])
            with open(path, "wb") as f:
                f.write(img_data)

    save_signature(sig1, sig1_path)
    save_signature(sig2, sig2_path)

    # ======================
    # BUAT PDF
    # ======================
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("<b>MEMORANDUM OF UNDERSTANDING</b>", styles["Title"]))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f"Nomor: {nomor}", styles["Normal"]))
    content.append(Spacer(1, 12))

    content.append(Paragraph("<b>Pihak Pertama</b>", styles["Heading3"]))
    content.append(Paragraph(f"{data.get('nama1')} - {data.get('jabatan1')}", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>Pihak Kedua</b>", styles["Heading3"]))
    content.append(Paragraph(f"{data.get('nama2')} - {data.get('jabatan2')}", styles["Normal"]))
    content.append(Spacer(1, 12))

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

    # ======================
    # TANDA TANGAN
    # ======================
    content.append(Spacer(1, 30))
    content.append(Paragraph("<b>Tanda Tangan</b>", styles["Heading3"]))
    content.append(Spacer(1, 20))

    img1 = Image(sig1_path, width=120, height=60) if os.path.exists(sig1_path) else ""
    img2 = Image(sig2_path, width=120, height=60) if os.path.exists(sig2_path) else ""

    table = Table([
        ["Pihak Pertama", "Pihak Kedua"],
        [img1, img2],
        [data.get("nama1"), data.get("nama2")]
    ], colWidths=[250, 250])

    table.setStyle(TableStyle([
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 12),
    ]))

    content.append(table)

    doc.build(content)

    return jsonify({
        "ok": True,
        "id": doc_id,
        "nomor": nomor,
        "waktu": waktu
    })

@app.route("/download/<id>")
def download(id):
    path = os.path.join(PDF_FOLDER, f"{id}.pdf")
    return send_file(path, as_attachment=True)

# ======================
# RUN
# ======================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
