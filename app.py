import streamlit as st
import hashlib
import uuid
import os
import requests
from datetime import datetime, timedelta, date
from supabase import create_client
import streamlit.components.v1 as components

def ambil_secret(nama):
    try:
        if nama in st.secrets:
            return str(st.secrets[nama])
    except Exception:
        pass
    return os.environ.get(nama, "")

SUPABASE_URL = ambil_secret("SUPABASE_URL")
SUPABASE_KEY = ambil_secret("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
COVER_URL = ambil_secret("COVER_URL")
ADMIN_WA = ambil_secret("ADMIN_WA")
NOTIF_PAGE_URL = ambil_secret("NOTIF_PAGE_URL")
APP_URL = ambil_secret("APP_URL") or "https://bid-motor.streamlit.app"
ONESIGNAL_APP_ID = ambil_secret("ONESIGNAL_APP_ID")
ONESIGNAL_REST_API_KEY = ambil_secret("ONESIGNAL_REST_API_KEY")

def hantar_notif_onesignal(external_user_id, tajuk, mesej):
    if not ONESIGNAL_APP_ID or not ONESIGNAL_REST_API_KEY or not external_user_id:
        return
    try:
        requests.post(
            "https://api.onesignal.com/notifications",
            headers={"Authorization": f"Key {ONESIGNAL_REST_API_KEY}", "Content-Type": "application/json"},
            json={"app_id": ONESIGNAL_APP_ID, "include_external_user_ids": [str(external_user_id)], "headings": {"en": tajuk}, "contents": {"en": mesej}, "url": APP_URL},
            timeout=10
        )
    except Exception:
        pass

st.set_page_config(page_title="BID MOTOR", layout="wide")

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

def normalize_phone(p):
    if not p:
        return ""
    return str(p).replace("-", "").replace(" ", "").replace("+", "").strip()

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
    <div id="wrap-{motor_id}" style="background:#111; color:#00ff00; padding:6px; border-radius:8px; text-align:center; font-size:14px; font-weight:bold; font-family:sans-serif;">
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
            el.innerHTML = "TAMAT";
            wrap.style.background = "#ff0000";
            wrap.style.color = "white";
            return;
        }}
        var d = Math.floor(diff / (1000*60*60*24));
        var h = Math.floor((diff % (1000*60*60*24)) / (1000*60*60));
        var m = Math.floor((diff % (1000*60*60)) / (1000*60));
        var s = Math.floor((diff % (1000*60)) / 1000);
        el.innerHTML = d + "H : " + String(h).padStart(2,'0') + "J : " + String(m).padStart(2,'0') + "M : " + String(s).padStart(2,'0') + "S";
        if (diff < 3600000) {{
            wrap.style.background = "#ff0000";
            wrap.style.color = "white";
        }}
    }}
    updateTimer_{motor_id}();
    setInterval(updateTimer_{motor_id}, 1000);
    </script>
    """
    components.html(html_code, height=38)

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
    teks_billboard = f"🏍️ DAH {jumlah_terjual} UNIT MOTOR TERJUAL! &nbsp; • &nbsp; 🔥 HARI-HARI ADA YANG MENANG! &nbsp; • &nbsp; JANGAN TUNGGU SAMPAI HABIS! &nbsp; • &nbsp; "
    teks_billboard2 = "🔒 NAK BID KENA VERIFIED DULU! &nbsp; • &nbsp; DAFTAR DENGAN ADMIN UNTUK ELAK JOYBIDDER &nbsp; • &nbsp; 💰 RM10 SETAHUN JE UNTUK KOS URUS PLATFORM &nbsp; • &nbsp; 🚨 JOYBIDDER KENA BAN TERUS! &nbsp; • &nbsp; ✅ VERIFIED = BIDDER SERIUS JE &nbsp; • &nbsp; "
    st.markdown(f"""
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Poppins:wght@700&display=swap" rel="stylesheet">
    <style>
    @keyframes gerak-kiri {{
        0% {{ transform: translateX(0%); }}
        100% {{ transform: translateX(-50%); }}
    }}
    @keyframes gerak-kanan {{
        0% {{ transform: translateX(-50%); }}
        100% {{ transform: translateX(0%); }}
    }}
    .billboard-gerak {{
        overflow: hidden; white-space: nowrap;
        background: linear-gradient(90deg, #ffcc00, #ff9900);
        color: #111; padding: 8px 0px; border-radius: 8px;
        font-family: 'Poppins', sans-serif; font-weight: 700; font-size: 15px;
        margin-top: 5px; margin-bottom: 5px;
    }}
    .billboard-gerak span {{ display: inline-block; animation: gerak-kiri 10s linear infinite; }}
    .billboard-gerak2 {{
        overflow: hidden; white-space: nowrap;
        background: linear-gradient(90deg, #00ff88, #00ccff);
        color: #111; padding: 8px 0px; border-radius: 8px;
        font-family: 'Poppins', sans-serif; font-weight: 700; font-size: 14px;
        margin-top: 0px; margin-bottom: 8px;
    }}
    .billboard-gerak2 span {{ display: inline-block; animation: gerak-kanan 14s linear infinite; }}
    </style>
    <div style="text-align:center; margin-top:-10px; margin-bottom:2px;">
        <span style="font-family:'Bebas Neue', sans-serif; font-size:46px; letter-spacing:3px; color:#fff; text-shadow: 2px 2px 0px #ff0000, 4px 4px 8px rgba(0,0,0,0.6);">MOTOR TENGAH BID</span>
        <div style="font-family:'Poppins', sans-serif; font-size:12px; letter-spacing:5px; color:#ffcc00; margin-top:-8px;">🔥 BID • MENANG • BAWA BALIK 🔥</div>
    </div>
    <div class="billboard-gerak">
        <span>{teks_billboard}{teks_billboard}</span>
    </div>
    <div class="billboard-gerak2">
        <span>{teks_billboard2}{teks_billboard2}</span>
    </div>
    <div style="text-align:center; background:#25D366; color:white; padding:11px; border-radius:10px; font-family:'Poppins', sans-serif; font-weight:700; font-size:16px; margin-bottom:12px;">💬 ADA MASALAH? MESEJ ADMIN KAT BAWAH 👇</div>
    """, unsafe_allow_html=True)

if "phone" not in st.session_state:
    st.session_state.phone = None
    st.session_state.nama = ""
    st.session_state.role = "user"

if st.session_state.phone is None:
    try:
        qp = st.query_params
        phone_simpan = qp.get("phone", None)
        if phone_simpan:
            res_auto = supabase.table("users").select("*").eq("phone", phone_simpan).execute()
            if res_auto.data:
                st.session_state.phone = phone_simpan
                st.session_state.nama = res_auto.data[0]["nama"]
                st.session_state.role = res_auto.data[0]["role"]
    except:
        pass

components.html("""
<script>
setInterval(function(){ fetch(window.location.href, {method:'HEAD'}); }, 240000);
</script>
""", height=0)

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
                st.query_params["phone"] = phone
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

st.sidebar.write(f"Hi, {st.session_state.nama}")
st.sidebar.write(f"{st.session_state.phone}")
st.sidebar.link_button("🔔 ON Notification - Tekan Sini Dulu", f"{NOTIF_PAGE_URL}?phone={st.session_state.phone}", use_container_width=True)
st.sidebar.caption("Tekan sekali je seumur hidup, lepas tu bila kena potong bid, phone akan bunyi notification walau app tutup.")
if st.sidebar.button("Logout"):
    st.query_params.clear()
    st.session_state.phone = None
    st.session_state.nama = ""
    st.session_state.role = "user"
    st.rerun()

if st.session_state.role == "admin":
    menu = st.sidebar.selectbox("Menu", ["Join Bid", "Listing My Bid", "Admin Panel"])
else:
    menu = st.sidebar.selectbox("Menu", ["Join Bid", "Listing My Bid", "✅ Mohon Verified"])

if menu == "Join Bid":
    tunjuk_header_bid()
    with st.expander("💬 CONTACT ADMIN - Hantar Mesej Kat Admin"):
        st.caption("Tulis je apa masalah kau - admin akan baca kat Admin Panel.")
        mesej_admin = st.text_area("Mesej kau", placeholder="Contoh: Hi admin, saya dah menang bid tapi seller tak reply...", key="mesej_admin_input")
        if st.button("HANTAR MESEJ KAT ADMIN", use_container_width=True, type="primary"):
            if not mesej_admin.strip():
                st.error("Tulis mesej dulu bro.")
            else:
                supabase.table("admin_messages").insert({"sender_phone": st.session_state.phone, "sender_nama": st.session_state.nama, "mesej": mesej_admin.strip()}).execute()
                st.success("Mesej dah hantar! Admin akan baca nanti.")
                st.rerun()
    kategori_filter = st.selectbox("Kategori Bid", ["Semua", "Motor", "Helmet", "Riding Jacket", "Shoes", "Gloves", "Riding Pants", "Lain-lain Accessories"])
    query_motors = supabase.table("motors").select("*").eq("status", "live")
    if kategori_filter != "Semua":
        query_motors = query_motors.eq("kategori", kategori_filter)
    motors = query_motors.order("created_at", desc=True).execute().data
    if not motors:
        if kategori_filter == "Semua":
            st.info("Belum ada barang lagi. Kau jadi orang pertama letak barang!")
        elif kategori_filter == "Motor":
            st.info("Belum ada motor lagi. Kau jadi orang pertama letak motor!")
        else:
            nama_kategori = kategori_filter.lower()
            st.info(f"Belum ada {nama_kategori} lagi. Kau jadi orang pertama letak {nama_kategori}!")
    try:
        users_all = supabase.table("users").select("phone,is_verified").execute().data
        verified_map = {u["phone"]: bool(u.get("is_verified", False)) for u in users_all}
    except:
        verified_map = {}
    for m in motors:
        with st.container(border=True):
            col_kiri, col_kanan = st.columns([1, 3])
            with col_kiri:
                if m.get("gambar_url"):
                    list_gambar = [g.strip() for g in m["gambar_url"].split(",") if g.strip()]
                    gambar_html = "".join([f'<img src="{g}" style="width:65px; height:65px; object-fit:cover; border-radius:8px; margin-right:4px;">' for g in list_gambar])
                    st.markdown(f'<div style="display:flex;">{gambar_html}</div>', unsafe_allow_html=True)
                    st.caption(f"📸 {len(list_gambar)} gambar - klik bawah untuk besar")
                else:
                    st.info("Tiada gambar")
            with col_kanan:
                kategori_papar = m.get("kategori", "Motor")
                badge_verified = " ✅ Verified" if verified_map.get(m.get("seller_phone"), False) else ""
                if kategori_papar == "Motor":
                    st.markdown(f"**{m['model']} - {sorok_plat(m['plat'])}**")
                    st.caption(f"📦 Kategori: {kategori_papar} | Seller: {m.get('seller_nama','-')}{badge_verified}")
                    st.caption(f"{m['tahun']} | {m['mileage']} KM | {m['lokasi']} | Roadtax: {m['roadtax']} | Geran: {m['geran']}")
                else:
                    st.markdown(f"**{m['model']}**")
                    st.caption(f"📦 Kategori: {kategori_papar} | Seller: {m.get('seller_nama','-')}{badge_verified}")
                    st.caption(f"{m['lokasi']}")
                st.caption(f"{m['penerangan']}")
                tunjuk_timer(m.get("end_time"), m["id"])
                tamat = dah_tamat(m.get("end_time"))
                if tamat:
                    st.error("BID NI DAH TAMAT")
                else:
                    tapak = m.get("harga_mula", m["harga_now"])
                    step = m.get("bid_step", 100) or 100
                    st.markdown(f"**Harga Sekarang: RM {m['harga_now']}**")
                    st.caption(f"🏁 Tapak: RM {tapak} | 📈 Kenaikan: RM {step} / bid")
                last_bid = supabase.table("bids").select("*").eq("motor_id", m["id"]).order("harga", desc=True).limit(1).execute().data
                pemenang_phone = last_bid[0]['bidder_phone'] if last_bid else None
                phone_saya = normalize_phone(st.session_state.phone)
                phone_pemenang = normalize_phone(pemenang_phone)
                saya_menang = (tamat and pemenang_phone and phone_saya == phone_pemenang)
                if last_bid:
                    is_verified_leader = verified_map.get(last_bid[0]['bidder_phone'], False)
                    badge_leader = " ✅" if is_verified_leader else ""
                    st.caption(f"Leading: {last_bid[0]['bidder_nama']}{
