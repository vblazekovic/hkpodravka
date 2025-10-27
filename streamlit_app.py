
import streamlit as st
import pandas as pd
from io import BytesIO
from helpers import load_df, save_df, today, generate_pristupnica_pdf, generate_privola_pdf, generate_uplatnica_pdf
from pathlib import Path

st.set_page_config(page_title="HK Podravka Admin", page_icon="📘", layout="wide")

CLUB_DEFAULT = {
    "name": "HRVAČKI KLUB PODRAVKA",
    "street": "Miklinovec 6a",
    "city_zip": "48000 Koprivnica",
    "iban": "HR6923860021100518154",
    "oib": "60911784858",
    "email": "hsk-podravka@gmail.com",
    "website": "hk-podravka.com",
    "instagram": "",
    "facebook": "",
    "tiktok": "",
}

# --- Sidebar (navigacija) ---
st.sidebar.image("assets/logo.jpg", use_column_width=True)
st.sidebar.markdown("### HK Podravka – Admin")
page = st.sidebar.radio("Odaberi odjeljak", [
    "Osnovni podaci",
    "Članovi",
    "Treneri",
    "Natjecanja i rezultati",
    "Statistika",
    "Grupe",
    "Veterani",
    "Prisustvo",
    "Obavijesti",
    "Članarine",
])

# Load dataframes
club_df = load_df("club_people", ["role","name","phone","email"])
docs_df = load_df("club_docs", ["type","name","path"])
members_df = load_df("members", ["id","name","dob","sex","oib","city","emailAthlete","emailParent","idCardNumber","idCardValidTo","idCardIssuer","passportNumber","passportValidTo","passportIssuer","active","veteran","paysFee","feeAmount","groupName","photoPath","consentCheckedAt","medicalValidTo"])
coaches_df = load_df("coaches", ["id","name","dob","oib","email","iban","group","photoPath","contractPath"])
groups_df = load_df("groups", ["name"])
if groups_df.empty:
    groups_df = pd.DataFrame({"name":["Početnici","U11","U13","U15","U17","U20/U23","Seniori","Djevojčice","Veterani"]})
    save_df("groups", groups_df)
competitions_df = load_df("competitions", ["id","cat","repSub","name","dateFrom","dateTo","place","style","age","country","countryCode","teamRank","clubCount","nationCount","athleteCount","coaches","notes","bulletinUrl","clubPostUrl"])
results_df = load_df("results", ["compId","memberId","memberName","category","style","bouts","wins","losses","place","winsList","lossesList","note"])
attendance_df = load_df("attendance", ["date","coach","group","from","to","place","athleteIds"])
fees_df = load_df("fees", ["id","memberId","amount","month","year","ref","paid"])

# Club master info stored in a json file
club_info_path = Path("data/club_info.json")
if club_info_path.exists():
    CLUB_INFO = pd.read_json(club_info_path).to_dict(orient="records")[0]
else:
    CLUB_INFO = CLUB_DEFAULT.copy()
    pd.DataFrame([CLUB_INFO]).to_json(club_info_path, orient="records")

def save_club_info(data):
    pd.DataFrame([data]).to_json(club_info_path, orient="records")

def download_df_button(df, filename):
    return st.download_button("Skini Excel", data=df.to_csv(index=False).encode("utf-8"), file_name=filename, mime="text/csv")

if page == "Osnovni podaci":
    st.title("Osnovni podaci o klubu")
    col1, col2 = st.columns([2,1])
    with col1:
        CLUB_INFO["name"] = st.text_input("Naziv kluba", CLUB_INFO["name"])
        CLUB_INFO["street"] = st.text_input("Ulica i broj", CLUB_INFO["street"])
        CLUB_INFO["city_zip"] = st.text_input("Grad i poštanski broj", CLUB_INFO["city_zip"])
        CLUB_INFO["iban"] = st.text_input("IBAN", CLUB_INFO["iban"])
        CLUB_INFO["oib"] = st.text_input("OIB", CLUB_INFO["oib"])
        CLUB_INFO["email"] = st.text_input("E-mail", CLUB_INFO["email"])
        CLUB_INFO["website"] = st.text_input("Web", CLUB_INFO["website"])
        s1, s2, s3 = st.columns(3)
        with s1: CLUB_INFO["instagram"] = st.text_input("Instagram URL", CLUB_INFO["instagram"])
        with s2: CLUB_INFO["facebook"] = st.text_input("Facebook URL", CLUB_INFO["facebook"])
        with s3: CLUB_INFO["tiktok"] = st.text_input("TikTok URL", CLUB_INFO["tiktok"])
        if st.button("Spremi podatke"):
            save_club_info(CLUB_INFO)
            st.success("Spremljeno.")
    with col2:
        st.markdown("#### Uprava i tijela")
        role = st.selectbox("Uloga", ["Predsjednik","Tajnik","Predsjedništvo","Nadzorni odbor"])
        n = st.text_input("Ime i prezime")
        p = st.text_input("Kontakt broj")
        e = st.text_input("E-mail")
        if st.button("Dodaj osobu"):
            club_df.loc[len(club_df)] = [role, n, p, e]
            save_df("club_people", club_df)
            st.success("Dodano.")
        st.dataframe(club_df, use_container_width=True)
        st.markdown("#### Dokumenti")
        up = st.file_uploader("Upload dokumenta (Statut, ostalo)", type=["pdf","doc","docx","jpg","png"], accept_multiple_files=False)
        if up is not None:
            path = Path("data") / up.name
            with open(path, "wb") as f: f.write(up.getbuffer())
            docs_df.loc[len(docs_df)] = ["Dokument", up.name, str(path)]
            save_df("club_docs", docs_df)
            st.success("Dokument spremljen.")
        st.dataframe(docs_df, use_container_width=True)

elif page == "Članovi":
    st.title("Članovi")
    # Template for import
    template_cols = ["Ime i prezime","Datum rođenja (YYYY-MM-DD)","Spol (M/Ž)","OIB","Mjesto prebivališta","Email sportaša","Email roditelja","Broj osobne iskaznice","Osobna vrijedi do","Osobnu izdao","Broj putovnice","Putovnica vrijedi do","Putovnicu izdao","Aktivni (DA/NE)","Veteran (DA/NE)","Plaća članarinu (DA/NE)","Iznos članarine (EUR)","Grupa (naziv)"]
    st.download_button("Predložak (Excel/CSV)", data=",".join(template_cols).encode("utf-8"), file_name="template_clanovi.csv")
    up = st.file_uploader("Upload članova (CSV/XLSX)", type=["csv","xlsx"])
    if up is not None:
        if up.name.endswith(".xlsx"):
            df = pd.read_excel(up)
        else:
            df = pd.read_csv(up)
        # Map to members_df schema
        for _, r in df.iterrows():
            members_df.loc[len(members_df)] = [
                f"id{len(members_df)+1}",
                r.get("Ime i prezime",""),
                r.get("Datum rođenja (YYYY-MM-DD)",""),
                r.get("Spol (M/Ž)",""),
                r.get("OIB",""),
                r.get("Mjesto prebivališta",""),
                r.get("Email sportaša",""),
                r.get("Email roditelja",""),
                r.get("Broj osobne iskaznice",""),
                r.get("Osobna vrijedi do",""),
                r.get("Osobnu izdao",""),
                r.get("Broj putovnice",""),
                r.get("Putovnica vrijedi do",""),
                r.get("Putovnicu izdao",""),
                str(r.get("Aktivni (DA/NE)","NE")).upper()=="DA",
                str(r.get("Veteran (DA/NE)","NE")).upper()=="DA",
                str(r.get("Plaća članarinu (DA/NE)","NE")).upper()=="DA",
                float(r.get("Iznos članarine (EUR)",30)),
                r.get("Grupa (naziv)",""),
                "", "", ""
            ]
        save_df("members", members_df)
        st.success(f"Uvezeno članova: {len(df)}")
    st.dataframe(members_df, use_container_width=True, height=400)
    with st.expander("Dodaj novog člana"):
        c1, c2, c3 = st.columns(3)
        name = c1.text_input("Ime i prezime")
        dob = c2.date_input("Datum rođenja", value=None)
        sex = c3.selectbox("Spol", ["","M","Ž"])
        c4, c5, c6 = st.columns(3)
        oib = c4.text_input("OIB")
        city = c5.text_input("Mjesto prebivališta")
        group = c6.selectbox("Grupa", groups_df["name"].tolist())
        c7, c8, c9 = st.columns(3)
        active = c7.checkbox("Aktivni natjecatelj/ica", value=False)
        veteran = c8.checkbox("Veteran", value=False)
        pays = c9.checkbox("Plaća članarinu", value=False)
        amount = st.number_input("Iznos članarine (EUR)", value=30.0, step=1.0)
        photo = st.file_uploader("Slika člana (jpg/png)", type=["jpg","jpeg","png"])
        if st.button("Spremi člana"):
            pid = f"id{len(members_df)+1}"
            photo_path = ""
            if photo is not None:
                photo_path = f"data/{pid}_{photo.name}"
                with open(photo_path, "wb") as f: f.write(photo.getbuffer())
            members_df.loc[len(members_df)] = [pid, name, str(dob) if dob else "", sex, oib, city, "", "", "", "", "", "", "", "", active, veteran, pays, amount, group, photo_path, today(), ""]
            save_df("members", members_df)
            st.success("Član dodan.")
    st.markdown("#### PDF obrasci")
    sel = st.selectbox("Odaberi člana", options=members_df["name"].tolist() if not members_df.empty else [])
    if sel:
        m = members_df[members_df["name"]==sel].iloc[0].to_dict()
        colA, colB = st.columns(2)
        with colA:
            pdf = generate_pristupnica_pdf(m, CLUB_INFO)
            st.download_button("Pristupnica (PDF)", data=pdf, file_name=f"pristupnica_{m['name']}.pdf", mime="application/pdf")
        with colB:
            pdf2 = generate_privola_pdf(m, CLUB_INFO)
            st.download_button("Privola (PDF)", data=pdf2, file_name=f"privola_{m['name']}.pdf", mime="application/pdf")

elif page == "Treneri":
    st.title("Treneri")
    uph = st.file_uploader("Upload slike/ugovora (opcionalno)", type=["jpg","jpeg","png","pdf"])
    with st.form("coach_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        name = c1.text_input("Ime i prezime")
        dob = c2.text_input("Datum rođenja")
        oib = c3.text_input("OIB")
        c4, c5, c6 = st.columns(3)
        email = c4.text_input("E-mail")
        iban = c5.text_input("IBAN")
        group = c6.selectbox("Grupa", options=load_df("groups", ["name"])["name"].tolist())
        submitted = st.form_submit_button("Spremi trenera")
        if submitted:
            pid = f"t{len(coaches_df)+1}"
            photo_path = ""
            if uph is not None:
                photo_path = f"data/{pid}_{uph.name}"
                with open(photo_path, "wb") as f: f.write(uph.getbuffer())
            coaches_df.loc[len(coaches_df)] = [pid, name, dob, oib, email, iban, group, photo_path, ""]
            save_df("coaches", coaches_df)
            st.success("Trener spremljen.")
    st.dataframe(coaches_df, use_container_width=True)

elif page == "Natjecanja i rezultati":
    st.title("Natjecanja i rezultati")
    with st.form("comp_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        cat = c1.selectbox("Vrsta natjecanja", ["","PRVENSTVO HRVATSKE","MEĐUNARODNI TURNIR","REPREZENTATIVNI NASTUP","HRVAČKA LIGA ZA SENIORE","MEĐUNARODNA HRVAČKA LIGA ZA KADETE","REGIONALNO PRVENSTVO","LIGA ZA DJEVOJČICE","OSTALO"])
        repSub = c2.selectbox("Podvrsta (za reprezentaciju)", ["","PRVENSTVO EUROPE","PRVENSTVO SVIJETA","PRVENSTVO BALKANA","UWW TURNIR"])
        name = c3.text_input("Ime natjecanja")
        d1, d2, d3 = st.columns(3)
        dateFrom = d1.text_input("Datum od (YYYY-MM-DD)")
        dateTo = d2.text_input("Datum do (opcionalno)")
        place = d3.text_input("Mjesto")
        s1, s2, s3 = st.columns(3)
        style = s1.selectbox("Stil", ["","GR","FS","WW","BW","MODIFICIRANO"])
        age = s2.selectbox("Uzrast", ["","POČETNICI","U11","U13","U15","U17","U20","U23","SENIORI"])
        country = s3.text_input("Država")
        c4, c5, c6 = st.columns(3)
        teamRank = c4.text_input("Ekipni poredak")
        clubCount = c5.text_input("Broj klubova")
        nationCount = c6.text_input("Broj zemalja")
        coaches = st.text_input("Treneri (zarezno)")
        notes = st.text_area("Zapažanje trenera / tekst za objavu")
        bulletinUrl = st.text_input("Rezultati/bilten URL")
        clubPostUrl = st.text_input("Objava na webu URL")
        submitted = st.form_submit_button("Spremi natjecanje")
        if submitted:
            cid = f"c{len(competitions_df)+1}"
            competitions_df.loc[len(competitions_df)] = [cid, cat, repSub, name, dateFrom, dateTo, place, style, age, country, (country[:3].upper() if country else ""), teamRank, clubCount, nationCount, "", coaches, notes, bulletinUrl, clubPostUrl]
            save_df("competitions", competitions_df)
            st.success("Natjecanje spremljeno.")
    st.dataframe(competitions_df, use_container_width=True)

    st.markdown("#### Rezultati po natjecatelju")
    if not competitions_df.empty and not members_df.empty:
        csel = st.selectbox("Natjecanje", competitions_df["name"].fillna(competitions_df["cat"]).tolist())
        msel = st.selectbox("Član", members_df["name"].tolist())
        r1, r2, r3 = st.columns(3)
        category = r1.text_input("Kategorija")
        rstyle = r2.text_input("Stil")
        place = r3.text_input("Plasman")
        rr1, rr2, rr3 = st.columns(3)
        bouts = rr1.number_input("Ukupno borbi", value=0, step=1)
        wins = rr2.number_input("Pobjede", value=0, step=1)
        losses = rr3.number_input("Porazi", value=0, step=1)
        winsList = st.text_input("Pobjede nad (ime/klub; ; razdvojeno)")
        lossesList = st.text_input("Porazi od (ime/klub; ; razdvojeno)")
        note = st.text_area("Napomena")
        if st.button("Spremi rezultat"):
            compId = competitions_df.iloc[competitions_df.index[competitions_df["name"]==csel][0]]["id"] if "id" in competitions_df.columns else "c1"
            member = members_df[members_df["name"]==msel].iloc[0]
            results_df.loc[len(results_df)] = [compId, member["id"], member["name"], category, rstyle, bouts, wins, losses, place, winsList, lossesList, note]
            save_df("results", results_df)
            st.success("Rezultat spremljen.")
    st.dataframe(results_df, use_container_width=True)

elif page == "Statistika":
    st.title("Statistika")
    if competitions_df.empty:
        st.info("Nema podataka.")
    else:
        year = st.text_input("Godina", value=str(pd.Timestamp.today().year))
        comps = competitions_df[competitions_df["dateFrom"].fillna("").str.startswith(year)]
        total_comps = len(comps)
        total_athletes = len(results_df[results_df["compId"].isin(comps["id"])]) if "id" in comps.columns else 0
        wins = int(results_df[results_df["compId"].isin(comps["id"])]['wins'].sum()) if "id" in comps.columns else 0
        losses = int(results_df[results_df["compId"].isin(comps["id"])]['losses'].sum()) if "id" in comps.columns else 0
        medals = int((results_df[(results_df["compId"].isin(comps["id"])) & (results_df["place"].astype(str).isin(["1","2","3"]))]).shape[0]) if "id" in comps.columns else 0
        c1,c2,c3,c4,c5 = st.columns(5)
        c1.metric("Natjecanja", total_comps)
        c2.metric("Nastupa", total_athletes)
        c3.metric("Pobjeda", wins)
        c4.metric("Poraza", losses)
        c5.metric("Medalja", medals)
        st.markdown("#### Po uzrastima")
        st.dataframe(comps.groupby("age").size().reset_index(name="Natjecanja"))

elif page == "Grupe":
    st.title("Grupe")
    new = st.text_input("Nova grupa")
    if st.button("Dodaj grupu") and new:
        groups_df.loc[len(groups_df)] = [new]
        save_df("groups", groups_df)
        st.success("Dodano.")
    st.dataframe(groups_df, use_container_width=True)

elif page == "Veterani":
    st.title("Veterani")
    vets = members_df[members_df["veteran"]==True]
    st.dataframe(vets, use_container_width=True)

elif page == "Prisustvo":
    st.title("Prisustvo")
    c1,c2,c3 = st.columns(3)
    date = c1.text_input("Datum (YYYY-MM-DD)", value=today())
    coach = c2.text_input("Trener")
    group = c3.selectbox("Grupa", groups_df["name"].tolist())
    c4,c5 = st.columns(2)
    from_h = c4.text_input("Od (HH:MM)", value="18:00")
    to_h = c5.text_input("Do (HH:MM)", value="19:30")
    place = st.selectbox("Mjesto", ["DVORANA SJEVER","IGRALIŠTE ANG","IGRALIŠTE SREDNJA","DRUGO"])
    ids = st.multiselect("Odaberi sportaše", options=members_df["id"].tolist(), format_func=lambda x: members_df[members_df['id']==x]["name"].iloc[0])
    if st.button("Spremi prisustvo"):
        attendance_df.loc[len(attendance_df)] = [date, coach, group, from_h, to_h, place, ";".join(ids)]
        save_df("attendance", attendance_df)
        st.success("Prisustvo spremljeno.")
    st.dataframe(attendance_df, use_container_width=True)

elif page == "Obavijesti":
    st.title("Obavijesti (demo)")
    ids = st.multiselect("Primatelji", options=members_df["id"].tolist(), format_func=lambda x: members_df[members_df['id']==x]["name"].iloc[0] if not members_df.empty else x)
    msg = st.text_area("Poruka")
    if st.button("Pošalji e-mail (demo)"):
        st.info(f"Slanje e-mail poruke {len(ids)} primatelja... (demo)")

elif page == "Članarine":
    st.title("Članarine")
    mth, yr = st.columns(2)
    month = mth.number_input("Mjesec", value=1, min_value=1, max_value=12, step=1)
    year = yr.number_input("Godina", value=pd.Timestamp.today().year, step=1)
    scope = st.selectbox("Za koga", ["Svi koji plaćaju", "Pojedinačno"])
    member = None
    if scope == "Pojedinačno" and not members_df.empty:
        member = st.selectbox("Član", options=members_df["name"].tolist())
    if st.button("Kreiraj uplatnice"):
        if scope == "Svi koji plaćaju":
            subset = members_df[members_df["paysFee"]==True]
        else:
            subset = members_df[members_df["name"]==member]
        created = 0
        for _, m in subset.iterrows():
            ref = f"{m['oib'] or '00000000000'}-{m['id'][:6]}-{month}/{year}"
            fee_id = f"{m['id']}-{year}-{month}"
            fees_df.loc[len(fees_df)] = [fee_id, m['id'], float(m.get('feeAmount',30.0)), month, year, ref, False]
            created += 1
        save_df("fees", fees_df)
        st.success(f"Kreirano uplatnica: {created}")
    st.dataframe(fees_df, use_container_width=True)
    st.markdown("#### Skini uplatnicu (PDF)")
    if not fees_df.empty:
        fsel = st.selectbox("Odaberi uplatnicu", options=fees_df["id"].tolist())
        fee = fees_df[fees_df["id"]==fsel].iloc[0]
        mem = members_df[members_df["id"]==fee["memberId"]].iloc[0].to_dict()
        pdf = generate_uplatnica_pdf(CLUB_INFO, mem, float(fee["amount"]), fee["ref"])
        st.download_button("Uplatnica (PDF)", data=pdf, file_name=f"uplatnica_{mem['name']}_{fee['month']}-{fee['year']}.pdf", mime="application/pdf")
        paid = st.checkbox("Označi kao plaćeno")
        if st.button("Spremi status plaćanja"):
            fees_df.loc[fees_df["id"]==fsel, "paid"] = paid
            save_df("fees", fees_df)
            st.success("Status ažuriran.")
