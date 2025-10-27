
import pandas as pd
from pathlib import Path
import datetime as dt
from fpdf import FPDF
from reportlab.graphics.barcode import code128
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from io import BytesIO

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def load_df(name: str, columns: list):
    path = DATA_DIR / f"{name}.csv"
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame(columns=columns)
    return pd.DataFrame(columns=columns)

def save_df(name: str, df: pd.DataFrame):
    path = DATA_DIR / f"{name}.csv"
    df.to_csv(path, index=False)

def today():
    return dt.date.today().isoformat()

def generate_pristupnica_pdf(member: dict, club: dict) -> bytes:
    pdf = FPDF(format="A4")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "PRISTUPNICA – HRVAČKI KLUB PODRAVKA", ln=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, f"{club['name']} • {club['city_zip']}, {club['street']} • web: {club['website']} • e-mail: {club['email']}")
    pdf.cell(0,7, f"OIB: {club['oib']} • žiro-račun: {club['iban']}", ln=1)
    pdf.ln(4)
    pdf.set_font("Helvetica","",12)
    pdf.cell(0,7, f"Ime i prezime: {member.get('name','')}", ln=1)
    pdf.cell(0,7, f"Datum rođenja: {member.get('dob','')}", ln=1)
    pdf.cell(0,7, f"OIB: {member.get('oib','')}", ln=1)
    pdf.ln(3)
    pdf.set_font("Helvetica","",10)
    body = (
        "STATUT KLUBA - ČLANSTVO (sažeto). Puna verzija dostupna je na "
        f"{club['website']}/o-klubu\n\n"
        "Članom Kluba se postaje potpisivanjem pristupnice i izjavom o prihvaćanju Statuta te upisom u Registar članova."
    )
    pdf.multi_cell(0,6,body)
    pdf.ln(8)
    pdf.cell(0,7,"POTPIS ČLANA: ____________________", ln=1)
    pdf.cell(0,7,"POTPIS RODITELJA/STARATELJA: ____________________", ln=1)
    return bytes(pdf.output(dest="S").encode("latin-1"))

def generate_privola_pdf(member: dict, club: dict) -> bytes:
    pdf = FPDF(format="A4")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0,10,"PRIVOLA ZA OBRADU OSOBNIH PODATAKA", ln=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0,7, f"Član: {member.get('name','')} • OIB: {member.get('oib','')} • Datum rođenja: {member.get('dob','')}", ln=1)
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 10)
    body = (
        "Sukladno Zakonu o zaštiti osobnih podataka i GDPR (EU 2016/679)... (skraćeni tekst za demo). "
        "Privola vrijedi do opoziva i može se povući u svakom trenutku."
    )
    pdf.multi_cell(0,6, body)
    pdf.ln(8)
    pdf.cell(0,7,"Član kluba: ____________________", ln=1)
    pdf.cell(0,7,"Potpis: ____________________", ln=1)
    pdf.cell(0,7,"Roditelj/staratelj: ____________________", ln=1)
    return bytes(pdf.output(dest="S").encode("latin-1"))

def generate_uplatnica_pdf(club: dict, member: dict, amount: float, ref: str) -> bytes:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Uplatnica – Članarina")
    c.setFont("Helvetica", 11)
    y -= 24
    c.drawString(40, y, f"Primatelj: {club['name']}, {club['street']}, {club['city_zip']}")
    y -= 16
    c.drawString(40, y, f"IBAN: {club['iban']}")
    y -= 16
    c.drawString(40, y, f"Iznos: {amount:.2f} EUR")
    y -= 16
    c.drawString(40, y, f"Poziv na broj: {ref}")
    y -= 40
    # Barcode
    bc = code128.Code128(ref, barHeight=30, barWidth=0.6)
    bc.drawOn(c, 40, y)
    y -= 50
    c.drawString(40, y, f"Platitelj: {member.get('name','')}")
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
