import streamlit as st
import hashlib
import uuid
from datetime import datetime, timedelta, date
from supabase import create_client
import streamlit.components.v1 as components

# ================= SETTING SUPABASE =================
SUPABASE_URL = "https://xiqgjuuphoveldhwbmhr.supabase.co"
SUPABASE_KEY = "sb_publishable_0FUvZd7_nHu87aI8J7wVOA_8Fl5IMps"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

COVER_URL = "https://raw.githubusercontent.com/hafisjacobin-wq/BID-MOTOR/main/WhatsApp%20Image%202026-12-13%20at%2014.07.42.jpeg"

st.set_page_config(page_title="BID MOTOR", layout="wide")

# ================= FUNCTION ASAS =================
def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def dah_tamat(end_time_str):
    if not end_time_str:
        return False
    try:
        end_dt = datetime.fromisoformat(str(end_time_str).replace("Z", ""))
        return datetime.now() > end_dt
    except:
        return False

def sorok_plat(plat):
    if not plat or len(plat) < 3:
        return plat
    return plat[:-2] + "XX"

def sorok_nama(nama):
    if not nama:
        return "B***"
    return nama[:2] + "***"

def sorok_phone(phone):
    if not phone or len(phone) < 4:
        return "01X-XXXX-XXXX"
    return "01X-XXXX-" + phone[-4:]

def kira_motor_terjual():
    tarikh_mula = date(2026, 12, 17)
    hari_lalu = (date.today() - tarikh_mula).days
    if hari_lalu < 0:
        hari_lalu = 0
    return 3 + (hari_lalu * 2)

def tunjuk_timer(end_time_str, motor_id):
    if not end_time_str:
        return
    try:
        end_dt = datetime.fromisoformat(str(end_time_str).replace("Z", ""))
        end_ts = int(end_dt.timestamp() * 1000)
    except:
        return
    html_code = f"""
    <div id="wrap-{motor_id}" style="background:#111; color:#00ff00; padding:12px; border-radius:10px; text-align:center; font-size:20px; font-weight:bold; font-family:sans-serif;">
        TINGGAL: <span id="timer-{motor_id}">Loading...</span>
    </div>
    <script>
    function updateTimer_{motor_id}() {{
        var end = {end_ts};
        var now = new Date().getTime();
        var diff = end - now;
        var el = document.getElementById("timer-{motor_id}");
        var wrap = document.getElementById("wrap-{motor_id}");
        if (!el) return;
        if (diff <= 0) {{
            el.innerHTML = "TAMAT - BID DITUTUP";
            wrap.style.background = "#ff0000";
            wrap.style.color = "white";
            return;
        }}
        var d = Math.floor(diff / (1000*60*60*24));
        var h = Math.floor((diff % (1000*60*60*24)) / (1000*60*60));
        var m = Math.floor((diff % (1000*60*60)) / (1000*60));
        var s = Math.floor((diff % (1000*60)) / 1000);
        el.innerHTML = d + " Hari : " + String(h).padStart(2,'0') + " Jam : " + String(m).padStart(2,'0') + " Minit : " + String(s).padStart(2,'0') + " Saat";
        if (diff < 3600000) {{
            wrap.style.background = "#ff0000";
            wrap.style.color = "white";
        }}
    }}
    updateTimer_{motor_id}();
    setInterval(updateTimer_{motor_id}, 1000);
    </script>
    """
    components.html(html_code, height=60)

def upload_gambar_motor(files):
    urls = []
    for f in files:
        nama_file = f"{uuid.uuid4()}_{f.name}"
        supabase.storage.from_("motor-images").upload(nama_file, f.getvalue(), {"content-type": f.type})
        public_url = supabase.storage.from_("motor-images").get_public_url(nama_file)
        urls.append(public_url)
    return urls

def delete_gambar_dari_storage(gambar_url_str):
    if not gambar_url_str:
        return
    for url in gambar_url_str.split(","):
        try:
            fname = url.strip().split("/motor-images/")[-1]
            supabase.storage.from_("motor-images").remove([fname])
        except:
            pass

def tunjuk_header_bid():
    jumlah_terjual = kira_motor_terjual()
    st.image(COVER_URL, use_container_width=True)
    st.markdown(f"""
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Poppins:wght@700&display=swap" rel="stylesheet">
    <style>
    @keyframes gerak-kiri {{
        0% {{ transform: translateX(100%); }}
        100% {{ transform: translateX(-100%); }}
    }}
    .billboard-gerak {{
        overflow: hidden;
        white-space: nowrap;
        background: linear-gradient(90deg, #ffcc00, #ff9900);
        color: #111;
        padding: 10px 0px;
        border-radius: 10px;
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        font-size: 17px;
        margin-top: 5px;
        margin-bottom: 15px;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
    }}
    .billboard-gerak span {{
        display: inline-block;
        padding-left: 100%;
        animation: gerak-kiri 10s linear infinite;
    }}
    </style>
    <div style="text-align:center; margin-top:-10px; margin-bottom:5px;">
        <span style="font-family:'Bebas Neue', sans-serif; font-size:52px; letter-spacing:3px; color:#fff; text-shadow: 2px 2px 0px #ff0000, 4px 4px 8px rgba(0,0,0,0.6);">MOTOR TENGAH BID</span>
        <div style="font-family:'Poppins', sans-serif; font-size:13px; letter-spacing:5px; color:#ffcc00; margin-top:-8px;">🔥 BID • MENANG • BAWA BALIK 🔥</div>
    </div>
    <div class="billboard-gerak">
        <span>🏍️ DAH {jumlah_terjual} UNIT MOTOR TERJUAL MELALUI BID MOTOR! &nbsp; • &nbsp; 🔥 HARI-HARI ADA YANG MENANG! &nbsp; • &nbsp; 🏍️ DAH {jumlah_terjual} UNIT MOTOR TERJUAL! &nbsp; • &nbsp; JANGAN TUNGGU SAMPAI HABIS! &nbsp; • &nbsp;</span>
    </div>
    """, unsafe_allow_html=True)

# ================= SESSION =================
if "phone" not in st.session_state:
    st.session_state.phone = None
    st.session_state.nama = ""
    st.session_state.role = "user"

# ================= LOGIN / DAFTAR =================
if st.session_state.phone is None:
    st.image(COVER_URL, use_container_width=True)
    st.title("BID MOTOR MALAYSIA")
    st.write("Motor secondhand orang biasa, bid macam eBay. Login pakai No Phone je.")
    tab_login, tab_daftar = st.tabs(["Login", "Daftar Baru"])
    with tab_login:
        phone = st.text_input("No Phone", placeholder="012-3456789")
        pw = st.text_input("Password", type="password")
        if st.button("LOGIN", use_container_width=True):
            res = supabase.table("users").select("*").eq("phone", phone).execute()
            if res.data and res.data[0]["password"] == hash_pw(pw):
                if res.data[0].get("is_banned"):
                    st.error(f"Akaun kau dah kena BAN. Sebab: {res.data[0].get('banned_reason','Langgar rules')}. Contact admin.")
                    st.stop()
                st.session_state.phone = phone
                st.session_state.nama = res.data[0]["nama"]
                st.session_state.role = res.data[0]["role"]
                st.rerun()
            else:
                st.error("No phone atau password salah.")
    with tab_daftar:
        nama = st.text_input("Nama Penuh")
        phone_baru = st.text_input("No Phone Baru", placeholder="012-3456789")
        pw_baru = st.text_input("Buat Password", type="password")
        if st.button("DAFTAR", use_container_width=True):
            check = supabase.table("users").select("*").eq("phone", phone_baru).execute()
            if check.data:
                st.error("No phone ni dah daftar dah.")
            elif not nama or not phone_baru or not pw_baru:
                st.error("Isi semua dulu bro.")
            else:
                supabase.table("users").insert({"nama": nama, "phone": phone_baru, "password": hash_pw(pw_baru), "role": "user"}).execute()
                st.success("Dah daftar! Pergi tab Login sekarang.")
    st.stop()

# ================= SIDEBAR =================
st.sidebar.write(f"Hi, {st.session_state.nama}")
st.sidebar.write(f"{st.session_state.phone}")
if st.sidebar.button("Logout"):
    st.session_state.phone = None
    st.session_state.nama = ""
    st.session_state.role = "user"
    st.rerun()

if st.session_state.role == "admin":
    menu = st.sidebar.selectbox("Menu", ["Bid Motor", "Jual Motor Saya", "Admin Panel"])
else:
    menu = st.sidebar.selectbox("Menu", ["Bid Motor", "Jual Motor Saya"])

# ================= PAGE 1: BID MOTOR - STYLE MUDAH.MY =================
if menu == "Bid Motor":
    tunjuk_header_bid()
    motors = supabase.table("motors").select("*").eq("status", "live").order("created_at", desc=True).execute().data
    if not motors:
        st.info("Belum ada motor lagi. Kau jadi orang pertama letak motor!")

    for m in motors:
        with st.container(border=True):
            # --- LAYOUT MACAM MUDAH: KIRI GAMBAR KECIK, KANAN DETAIL ---
            col_kiri, col_kanan = st.columns([1, 2])

            with col_kiri:
                if m.get("gambar_url"):
                    list_gambar = [g.strip() for g in m["gambar_url"].split(",") if g.strip()]
                    # Gambar utama kecik je - macam thumbnail Mudah
                    st.image(list_gambar[0], use_container_width=True)
                    # Kalau ada 2-3 gambar, tunjuk thumbnail kecik bawah dia
                    if len(list_gambar) > 1:
                        cols_thumb = st.columns(len(list_gambar))
                        for i, g in enumerate(list_gambar):
                            with cols_thumb[i]:
                                st.image(g, use_container_width=True)
                    st.caption(f"📸 {len(list_gambar)} gambar")
                else:
                    st.info("Tiada gambar")

            with col_kanan:
                st.subheader(f"{m['model']} - {sorok_plat(m['plat'])}")
                st.write(f"{m['tahun']} | {m['mileage']} KM | {m['lokasi']}")
                st.write(f"Roadtax: {m['roadtax']} | Geran: {m['geran']}")
                st.write(f"{m['penerangan']}")
                tunjuk_timer(m.get("end_time"), m["id"])
                tamat = dah_tamat(m.get("end_time"))
                if tamat:
                    st.error("BID NI DAH TAMAT")
                else:
                    st.markdown(f"### Harga Sekarang: RM {m['harga_now']}")

                last_bid = supabase.table("bids").select("*").eq("motor_id", m["id"]).order("harga", desc=True).limit(1).execute().data
                pemenang_phone = last_bid[0]['bidder_phone'] if last_bid else None
                if last_bid:
                    st.caption(f"Leading: {last_bid[0]['bidder_nama']} - RM {last_bid[0]['harga']}")

                col1, col2 = st.columns(2)
                with col1:
                    if not tamat:
                        bid_baru = m["harga_now"] + 100
                        if st.button(f"BID RM {bid_baru} (+RM100)", key=f"bid_{m['id']}", use_container_width=True):
                            supabase.table("bids").insert({"motor_id": m["id"], "bidder_phone": st.session_state.phone, "bidder_nama": st.session_state.nama, "harga": bid_baru}).execute()
                            supabase.table("motors").update({"harga_now": bid_baru}).eq("id", m["id"]).execute()
                            st.success(f"Kau dah bid RM {bid_baru}!")
                            st.rerun()
                    else:
                        st.button("BID DITUTUP", key=f"bid_closed_{m['id']}", disabled=True, use_container_width=True)
                with col2:
                    if tamat and pemenang_phone == st.session_state.phone:
                        seller_no = m["seller_phone"]
                        if seller_no.startswith("0"):
                            seller_no = "60" + seller_no[1:]
                        wa_link = f"https://wa.me/{seller_no}?text=Hi, saya PEMENANG bid motor {m['model']} {m['plat']} kat BID MOTOR. Harga menang RM {m['harga_now']}"
                        st.link_button("WhatsApp Seller - KAU MENANG!", wa_link, use_container_width=True)
                        st.success(f"Tahniah! Kau menang! No Plat penuh: {m['plat']}")
                    elif tamat:
                        st.info("Bid dah tamat. WhatsApp seller hanya dibuka untuk pemenang.")
                    else:
                        st.info("WhatsApp seller akan dibuka untuk pemenang lepas bid tamat.")

            # --- KLIK BARU JADI BESAR - MACAM MUDAH ---
            if m.get("gambar_url"):
                with st.expander(f"🔍 Klik Untuk Tengok Gambar Besar - {m['model']}"):
                    list_gambar_big = [g.strip() for g in m["gambar_url"].split(",") if g.strip()]
                    for g in list_gambar_big:
                        st.image(g, use_container_width=True)
                    st.caption("Tekan gambar tu untuk zoom lagi besar.")

            # Bid Activity
            bids_public = supabase.table("bids").select("*").eq("motor_id", m["id"]).order("harga", desc=True).execute().data
            if bids_public:
                harga_mula_motor = m.get("harga_mula", m["harga_now"])
                naik = m["harga_now"] - harga_mula_motor
                st.markdown(f"""
                <div style="background:#2b0a0a; border:1px solid #ff3333; padding:12px; border-radius:10px; margin-top:10px;">
                    <div style="color:#ffcc00; font-weight:bold; font-size:16px;">🔥 {len(bids_public)} ORANG DAH BID! HARGA TENGAH NAIK!</div>
                    <div style="color:white; font-size:13px;">Harga dah naik RM {naik} dari harga mula RM {harga_mula_motor} - Jangan tunggu, nanti kalah!</div>
                </div>
                """, unsafe_allow_html=True)
                for b in bids_public[:5]:
                    nama_sorok = sorok_nama(b.get('bidder_nama',''))
                    phone_sorok = sorok_phone(b.get('bidder_phone',''))
                    if b == bids_public[0]:
                        st.markdown(f"🥇 **{nama_sorok} ({phone_sorok})** - **RM {b['harga']}** 🔥 LEADING!")
                    else:
                        st.markdown(f"👤 {nama_sorok} ({phone_sorok}) - RM {b['harga']}")
            else:
                st.markdown("👀 **Belum ada bid lagi - Kau jadi orang PERTAMA bid, untung!**")

            # Share FB
            st.divider()
            st.markdown("**📸 Nak Post Kat FB?**")
            if m.get("gambar_url"):
                g1 = [g.strip() for g in m["gambar_url"].split(",") if g.strip()][0]
                st.link_button("📥 Download Gambar Motor Ni", g1, key=f"dl_{m['id']}", use_container_width=True)
            caption_fb = f"""MOTOR TENGAH BID! 🔥

Model: {m['model']}
Tahun: {m.get('tahun','-')}
Mileage: {m.get('mileage','-')} KM
Lokasi: {m.get('lokasi','Shah Alam, Selangor')}
Roadtax: {m.get('roadtax','-')} | Geran: {m.get('geran','Ada')}

Harga Sekarang: RM {m['harga_now']}
Bid Tamat: {m.get('end_time','-')}

Nak bid? Tekan sini:
https://bid-motor.onrender.com/

Deal dalam BID MOTOR je, dilarang deal tepi.
Pemenang je dapat WhatsApp seller.
"""
            st.caption("Tekan icon copy kat kanan bawah caption ni, terus paste kat FB:")
            st.code(caption_fb, language=None)
            st.link_button("Share Link Kat Facebook", "https://www.facebook.com/sharer/sharer.php?u=https://bid-motor.onrender.com/", key=f"share_{m['id']}", use_container_width=True)

# ================= PAGE 2: JUAL MOTOR =================
elif menu == "Jual Motor Saya":
    st.title("Letak Motor Kau Untuk Bid")
    st.write("Isi betul-betul. Kalau tipu pasal geran / mileage, admin akan ban.")
    with st.form("jual_motor"):
        model_pilihan = st.selectbox("Model", ["Yamaha Y15ZR", "Yamaha NVX 155", "Honda RSX 150", "Honda Vario 160", "Yamaha LC135", "Lain-lain"])
        model = st.text_input("Taip Model Motor") if model_pilihan == "Lain-lain" else model_pilihan
        tahun = st.number_input("Tahun Motor", 1980, 2026, 2021)
        plat = st.text_input("No Plat", placeholder="BXX 1234").upper()
        mileage = st.number_input("Mileage (KM)", 0, 200000, 15000)
        roadtax = st.selectbox("Roadtax", ["Hidup", "Mati"])
        geran = st.selectbox("Geran", ["Ada, Nama Sendiri", "Ada, Boleh Tukar Nama", "Tiada Geran"])
        lokasi = st.text_input("Lokasi", placeholder="Shah Alam, Selangor")
        harga_mula = st.number_input("Harga Mula Bid (RM)", 500, 50000, 3500)
        penerangan = st.text_area("Penerangan", placeholder="Contoh: Motor jaga elok, servis on time, tayar baru, tak pernah accident...")
        st.write("Upload Gambar Motor (Max 3 keping - Depan, Tepi, Belakang)")
        gambar_files = st.file_uploader("Pilih 3 Gambar Motor", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
        st.caption("Tips: Gambar 1 = Depan, Gambar 2 = Tepi, Gambar 3 = Belakang / Meter")
        hari = st.slider("Berapa hari nak buka bid?", 1, 7, 3)
        submit = st.form_submit_button("LETAK MOTOR UNTUK BID", use_container_width=True)
        if submit:
            if not model or not plat or not lokasi:
                st.error("Isi Model, No Plat dan Lokasi dulu.")
            elif not gambar_files:
                st.error("Upload gambar dulu bro, minimum 1 gambar.")
            elif len(gambar_files) > 3:
                st.error("Max 3 gambar je bro. Buang yang lebih tu.")
            else:
                with st.spinner("Tengah upload gambar... Tunggu jap..."):
                    urls = upload_gambar_motor(gambar_files)
                    gambar_url_gabung = ",".join(urls)
                    end = datetime.now() + timedelta(days=hari)
                    supabase.table("motors").insert({
                        "seller_phone": st.session_state.phone, "seller_nama": st.session_state.nama, "model": model,
                        "tahun": tahun, "plat": plat, "mileage": mileage, "roadtax": roadtax, "geran": geran,
                        "lokasi": lokasi, "harga_mula": harga_mula, "harga_now": harga_mula, "penerangan": penerangan,
                        "gambar_url": gambar_url_gabung, "status": "live", "end_time": end.isoformat()
                    }).execute()
                st.success("Motor kau dah naik! Orang dah boleh bid sekarang.")
                st.balloons()

# ================= PAGE 3: ADMIN =================
elif menu == "Admin Panel":
    st.title("Admin Panel")
    motors = supabase.table("motors").select("*").order("created_at", desc=True).execute().data
    users = supabase.table("users").select("*").execute().data
    st.metric("Jumlah Motor Pernah Diletak", len(motors))
    st.metric("Anggaran Komisyen (RM100 x motor)", f"RM {len(motors) * 100}")
    tab1, tab2 = st.tabs(["Urus Iklan", "Urus User / Ban"])
    with tab1:
        st.subheader("Senarai Semua Iklan")
        if not motors:
            st.info("Takde iklan lagi.")
        for m in motors:
            with st.container(border=True):
                st.write(f"**{m['model']} - {m['plat']}** | Seller: {m.get('seller_nama')} ({m.get('seller_phone')}) | Status: {m.get('status')} | Harga: RM {m.get('harga_now')}")
                if m.get("status") == "hidden":
                    st.warning("Iklan ni tengah DISEMBUNYIKAN - orang tak nampak")
                if m.get("gambar_url"):
                    g1 = m["gambar_url"].split(",")[0].strip()
                    st.image(g1, width=200)
                st.markdown("**📋 Bid History (Admin Sahaja):**")
                try:
                    bids_admin = supabase.table("bids").select("*").eq("motor_id", m["id"]).order("harga", desc=True).execute().data
                except:
                    bids_admin = []
                if not bids_admin:
                    st.caption("Belum ada bid lagi.")
                else:
                    for b in bids_admin:
                        st.write(f"- {b.get('bidder_nama','-')} ({b.get('bidder_phone','-')}) - RM {b.get('harga','-')}")
                st.divider()
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("Delete Iklan", key=f"del_{m['id']}", use_container_width=True):
                        supabase.table("bids").delete().eq("motor_id", m["id"]).execute()
                        delete_gambar_dari_storage(m.get("gambar_url"))
                        supabase.table("motors").delete().eq("id", m["id"]).execute()
                        st.success("Iklan dah delete.")
                        st.rerun()
                with c2:
                    if st.button("Delete + Ban Seller", key=f"ban_{m['id']}", type="primary", use_container_width=True):
                        seller_phone = m.get("seller_phone")
                        all_m = supabase.table("motors").select("*").eq("seller_phone", seller_phone).execute().data
                        for mm in all_m:
                            supabase.table("bids").delete().eq("motor_id", mm["id"]).execute()
                            delete_gambar_dari_storage(mm.get("gambar_url"))
                        supabase.table("motors").delete().eq("seller_phone", seller_phone).execute()
                        supabase.table("users").update({"is_banned": True, "banned_reason": f"Iklan {m['model']} {m['plat']} dipadam admin - langgar rules"}).eq("phone", seller_phone).execute()
                        st.success(f"Seller {seller_phone} dah kena BAN + semua iklan dia dah delete.")
                        st.rerun()
                with c3:
                    if m.get("status") == "live":
                        if st.button("Sembunyi", key=f"hide_{m['id']}", use_container_width=True):
                            supabase.table("motors").update({"status": "hidden"}).eq("id", m["id"]).execute()
                            st.success("Iklan dah disembunyikan.")
                            st.rerun()
                    else:
                        if st.button("Tunjuk Balik", key=f"show_{m['id']}", use_container_width=True):
                            supabase.table("motors").update({"status": "live"}).eq("id", m["id"]).execute()
                            st.success("Iklan dah tunjuk balik.")
                            st.rerun()
    with tab2:
        st.subheader("Senarai User")
        for u in users:
            if u.get("role") == "admin":
                continue
            is_banned = u.get("is_banned", False)
            status = "BANNED" if is_banned else "Aktif"
            with st.container(border=True):
                st.write(f"**{u.get('nama')}** - {u.get('phone')} | {status}")
                if is_banned:
                    st.caption(f"Sebab: {u.get('banned_reason')}")
