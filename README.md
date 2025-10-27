# HK Podravka — Streamlit Admin App

## Kako pokrenuti (lokalno)
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy na Streamlit Cloud
1. Napravi **novi GitHub repozitorij** i uploadaj sve ove datoteke.
2. Na https://share.streamlit.io → **New app** → izaberi repo i branch `main`.
3. U polje **Main file path** upiši: `streamlit_app.py`.
4. Deploy.

## Što aplikacija ima
- Osnovni podaci o klubu (logo, kontakt, tijela, upload dokumenata).
- Članovi: dodavanje ručno + import CSV/XLSX (predložak), PDF **Pristupnica** i **Privola**.
- Treneri: unos + upload dokumenata/slika.
- Natjecanja i rezultati: spremanje natjecanja, dodavanje rezultata po sportašu.
- Statistika: brzi agregati (godina, uzrasti).
- Grupe, Veterani, Prisustvo.
- Članarine: kreiranje uplatnica (PDF s barkodom), evidencija plaćenih.

> Napomena: ovo je demo bez trajne baze — podaci se spremaju u `data/*.csv` tijekom rada aplikacije.
