from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

TOKENS = {
    "PCKONVEKSI": {"used": False},
    "CLIENT456": {"used": False}
}
from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
from fpdf import FPDF
import sqlite3, uuid, os, base64

app = Flask(__name__)

import os
PDF_FOLDER = "pdfs"	
os.makedirs(PDF_FOLDER, exist_ok=True)

def get_db():
    con = sqlite3.connect('mou.db')
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = get_db()
    con.execute('''CREATE TABLE IF NOT EXISTS mou (
        id TEXT PRIMARY KEY,
        nomor TEXT,
        nama1 TEXT, jabatan1 TEXT, email1 TEXT, identitas1 TEXT,
        nama2 TEXT, jabatan2 TEXT, email2 TEXT, identitas2 TEXT,
        judul TEXT, tujuan TEXT, ruang_lingkup TEXT,
        kewajiban1 TEXT, kewajiban2 TEXT,
        tanggal_mulai TEXT, tanggal_selesai TEXT,
        ttd1 TEXT, ttd2 TEXT,
        ip TEXT, waktu TEXT
    )''')
    con.commit()
    con.close()

@app.route("/")
def index():
    return render_template("denied.html")

@app.route("/mou/<token>")
def mou(token):
    if token not in TOKENS or TOKENS[token]["used"]:
        return "Link tidak valid atau sudah digunakan", 403
    return render_template("index.html", token=token)

@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json

    token = data.get("token")

    if token not in TOKENS or TOKENS[token]["used"]:
        return jsonify({"ok": False, "error": "Token tidak valid"})

    TOKENS[token]["used"] = True

    doc_id = str(uuid.uuid4())[:6]
    nomor = f"MOU-{datetime.datetime.now().strftime('%Y%m%d')}-{doc_id}"
    waktu = datetime.datetime.now().strftime("%d %B %Y %H:%M")

    file_path = os.path.join(PDF_FOLDER, f"{doc_id}.pdf")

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

    doc.build(content)

    return jsonify({
        "ok": True,
        "id": doc_id,
        "nomor": nomor,
        "waktu": waktu
    })
def submit_mou():

    d = request.get_json()
@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json   # ✅ DI SINI POSISINYA

    token = data.get("token")

    # validasi token
    if token not in TOKENS or TOKENS[token]["used"]:
        return jsonify({"ok": False, "error": "Token tidak valid"})

    # tandai sudah dipakai
    TOKENS[token]["used"] = True

    nomor = f"MOU-{datetime.datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:6]}"
    waktu = datetime.datetime.now().strftime("%d %B %Y %H:%M")

file_path = os.path.join(PDF_FOLDER, f"{doc_id}.pdf")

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

content.append(Spacer(1, 20))
content.append(Paragraph("Dokumen ini sah secara elektronik (UU ITE)", styles["Italic"]))

    
    doc.build(content)
    return jsonify({
        "ok": True,
        "id": str(uuid.uuid4())[:6],
        "nomor": nomor,
        "waktu": waktu
    })

content.append(Paragraph("Dokumen ini sah secara elektronik (UU ITE)", styles["Normal"]))

doc.build(content)

return jsonify({
    "ok": True,
    "id": str(uuid.uuid4())[:6],
    "nomor": nomor,
    "waktu": waktu
})    mou_id = str(uuid.uuid4())
    now    = datetime.now()
    nomor  = f"MOU/{now.year}/{now.month:02d}/{mou_id[:8].upper()}"
   waktu  = now.strftime('%Y-%m-%d %H:%M:%S')

    con = get_db()
    con.execute('INSERT INTO mou VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
        mou_id, nomor,
        d['nama1'], d['jabatan1'], d['email1'], d.get('identitas1',''),
        d['nama2'], d['jabatan2'], d['email2'], d.get('identitas2',''),
        d['judul'], d['tujuan'], d['ruang_lingkup'],
        d['kewajiban1'], d['kewajiban2'],
        d['tanggal_mulai'], d['tanggal_selesai'],
        d.get('ttd1',''), d.get('ttd2',''),
        request.remote_addr, waktu
    ))
    con.commit(); con.close()

    pdf_path = buat_pdf({**d, 'id':mou_id, 'nomor':nomor, 'waktu':waktu, 'ip':request.remote_addr})

    return jsonify({'ok': True, 'id': mou_id, 'nomor': nomor,
                    'waktu': now.strftime('%d %B %Y, %H:%M WIB')})

@app.route('/download/<mou_id>')
def download(mou_id):
    con = get_db()
    row = con.execute('SELECT * FROM mou WHERE id=?', (mou_id,)).fetchone()
    con.close()
    if not row: return 'Not found', 404
    pdf_path = buat_pdf(dict(row))
    return send_file(pdf_path, as_attachment=True,
                     download_name=f"MoU_{row['nomor'].replace('/','_')}.pdf")

def buat_pdf(m):
    pdf = FPDF(); pdf.add_page()
    pdf.set_margins(20,20,20); pdf.set_auto_page_break(True,20)
    W = 170

    def garis(): pdf.line(20,pdf.get_y(),190,pdf.get_y()); pdf.ln(4)
    def pasal(n,t):
        pdf.set_font('Helvetica','B',11)
        pdf.cell(0,8,f'Pasal {n} - {t}',ln=True)
        pdf.set_font('Helvetica','',11)
    def isi(t): pdf.multi_cell(W,7,t); pdf.ln(3)

    pdf.set_font('Helvetica','B',15)
    pdf.cell(0,10,'MEMORANDUM OF UNDERSTANDING',align='C',ln=True)
    pdf.set_font('Helvetica','',10)
    pdf.cell(0,6,f'Nomor: {m["nomor"]}',align='C',ln=True)
    pdf.ln(3); garis()

    pdf.set_font('Helvetica','B',12)
    pdf.multi_cell(W,8,m['judul'],align='C'); pdf.ln(4)

    tgl = datetime.now().strftime('%d %B %Y')
    pdf.set_font('Helvetica','',11)
    isi(f'Pada hari ini {tgl}, para pihak yang bertanda tangan di bawah ini sepakat '
        f'membuat Memorandum of Understanding dengan ketentuan berikut:')

    def pihak(label,nama,jabatan,email,identitas):
        pdf.set_font('Helvetica','B',11); pdf.cell(0,8,label,ln=True)
        pdf.set_font('Helvetica','',11)
        for k,v in [('Nama',nama),('Jabatan',jabatan),('Email',email)]:
            pdf.cell(40,7,k); pdf.cell(5,7,':'); pdf.cell(0,7,v,ln=True)
        if identitas:
            pdf.cell(40,7,'No. Identitas'); pdf.cell(5,7,':'); pdf.cell(0,7,identitas,ln=True)
        pdf.ln(3)

    pihak('PIHAK PERTAMA',m['nama1'],m['jabatan1'],m['email1'],m.get('identitas1',''))
    pihak('PIHAK KEDUA',  m['nama2'],m['jabatan2'],m['email2'],m.get('identitas2',''))
    garis()

    pasal(1,'Tujuan Kerjasama');   isi(m['tujuan'])
    pasal(2,'Ruang Lingkup');      isi(m['ruang_lingkup'])
    pasal(3,'Kewajiban Para Pihak')
    pdf.set_font('Helvetica','B',11); pdf.cell(0,7,'Kewajiban Pihak Pertama:',ln=True)
    pdf.set_font('Helvetica','',11); isi(m['kewajiban1'])
    pdf.set_font('Helvetica','B',11); pdf.cell(0,7,'Kewajiban Pihak Kedua:',ln=True)
    pdf.set_font('Helvetica','',11); isi(m['kewajiban2'])
    pasal(4,'Jangka Waktu')
    isi(f'Perjanjian ini berlaku mulai {m["tanggal_mulai"]} s/d {m["tanggal_selesai"]}.')
    pasal(5,'Penyelesaian Sengketa')
    isi('Perselisihan diselesaikan secara musyawarah. Jika tidak tercapai kesepakatan, '
        'diselesaikan melalui Pengadilan Negeri yang berwenang.')
    pasal(6,'Keabsahan Dokumen')
    isi(f'Dokumen ini sah berdasarkan UU ITE No.11/2008 dan UU No.19/2016. '
        f'Nomor: {m["nomor"]} | Waktu: {m["waktu"]} | IP: {m["ip"]}')
    garis()

    # Tanda tangan
    pdf.set_font('Helvetica','B',11)
    pdf.cell(0,8,'TANDA TANGAN PARA PIHAK',align='C',ln=True); pdf.ln(4)
    y = pdf.get_y()
    for i,(col,nama,jabatan,ttd_key) in enumerate([
        (0,m['nama1'],m['jabatan1'],'ttd1'),
        (1,m['nama2'],m['jabatan2'],'ttd2'),
    ]):
        x = 20 + i*90
        pdf.set_xy(x,y); pdf.set_font('Helvetica','',10)
        pdf.cell(80,6,['Pihak Pertama','Pihak Kedua'][i],align='C')
        ttd = m.get(ttd_key,'')
        if ttd and ',' in ttd:
            path = f'/tmp/ttd{i}_{m["id"]}.png'
            with open(path,'wb') as f: f.write(base64.b64decode(ttd.split(',')[1]))
            pdf.image(path,x=x+10,y=y+10,w=60,h=30)
        pdf.set_xy(x,y+42); pdf.set_font('Helvetica','B',10)
        pdf.cell(80,6,f'({nama})',align='C')
        pdf.set_xy(x,y+48); pdf.set_font('Helvetica','',9)
        pdf.cell(80,6,jabatan,align='C')

    os.makedirs('pdfs',exist_ok=True)
    path = f'pdfs/mou_{m["id"]}.pdf'
    pdf.output(path)
    return path

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
from flask import send_file

@app.route("/download/<id>")
def download(id):
    path = os.path.join(PDF_FOLDER, f"{id}.pdf")
    return send_file(path, as_attachment=	True)
