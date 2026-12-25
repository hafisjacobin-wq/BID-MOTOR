import streamlit as st
import hashlib
import uuid
import os
import requests
from datetime import datetime, timedelta, date
from supabase import create_client
import streamlit.components.v1 as components

# ================= SETTING SUPABASE =================
SUPABASE_URL = "https://xiqgjuuphoveldhwbmhr.supabase.co"
SUPABASE_KEY = "sb_publishable_0FUvZd7_nHu87aI8J7wVOA_8Fl5IMps"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

COVER_URL = "https://raw.githubusercontent.com/hafisjacobin-wq/BID-MOTOR/main/WhatsApp%20Image%202026-12-13%20at%2014.07.42.jpeg"
ADMIN_WA = "60193490003"

# ================= SETTING ONESIGNAL - BACA DARI SECRETS (Streamlit Cloud) ATAU ENV (Render) =================
def ambil_secret(nama):
    try:
        if nama in st.secrets:
            return str(st.secrets[nama])
    except Exception:
        pass
    return os.environ.get(nama, "")

ONESIGNAL_APP_ID = ambil_secret("ONESIGNAL_APP_ID")
ONESIGNAL_REST_API_KEY = ambil_secret("ONESIGNAL_REST_API_KEY")

def hantar_notif_onesignal(external_user_id, tajuk, mesej):
    if not ONESIGNAL_APP_ID or not ONESIGNAL_REST_API_KEY or not external_user_id:
        return
    try:
        requests.post(
            "https://api.onesignal.com/notifications",
            headers={"Authorization": f"Key {ONESIGNAL_REST_API_KEY}", "Content-Type": "application/json"},
            json={
                "app_id": ONESIGNAL_APP_ID,
                "include_external_user_ids": [str(external_user_id)],
                "headings": {"en": tajuk},
                "contents": {"en": mesej},
                "url": "https://bid-motor.streamlit.app/"
            },
            timeout=10
        )
    except Exception:
        pass

st.set_page_config(page_title="BID MOTOR", layout="wide")

# ===== ONESIGNAL POPUP ALLOW - TEMBAK KE PARENT =====
if ONESIGNAL_APP_ID:
    components.html(f"""
    <script>
    try {{
      var p = window.parent.document;
      if (!p.getElementById('onesignal-sdk')) {{
        var s = p.createElement('script');
        s.id = 'onesignal-sdk';
        s.src = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';
        s.defer = true;
        p.head.appendChild(s);
        var s2 = p.createElement('script');
        s2.text = `
          window.OneSignalDeferred = window.OneSignalDeferred || [];
          OneSignalDeferred.push(async function(OneSignal) {{
            await OneSignal.init({{ appId: "{ONESIGNAL_APP_ID}" }});
            await OneSignal.Slidedown.promptPush();
          }});
        `;
        p.head.appendChild(s2);
      }}
    }} catch(e) {{}}
    </script>
    """, height=0)

# ===== CSS PADAT + BACKGROUND KELABU GELAP =====
st.markdown("""
<style>
.stApp { background-color: #1e1e1e !important; }
.block-container { padding-top: 1rem !important; padding-bottom: 1rem !important; }
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #2a2a2a !important;
    padding: 8px 10px !important;
    margin-bottom: 8px !important;
    border: 1px solid #3a3a3a !important;
    border-radius: 10px !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] p { margin-bottom: 2px !important; line-height: 1.2 !important; color: #f0f0f0 !important; }
div[data-testid="stVerticalBlockBorderWrapper"] h3 { margin-bottom: 2px !important; margin-top: 0px !important; font-size: 18px !important; }
</style>
""", unsafe_allow_html=True)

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

# ================= SESSION =================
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

# ===== ONESIGNAL - LINK PHONE USER LEPAS LOGIN =====
if st.session_state.phone and ONESIGNAL_APP_ID:
    components.html(f"""
    <script>
    try {{
      var p = window.parent.document;
      var s = p.createElement('script');
      s.text = `
        window.OneSignalDeferred = window.OneSignalDeferred || [];
        OneSignalDeferred.push(async function(OneSignal) {{
          try {{ await OneSignal.login("{st.session_state.phone}"); }} catch(e) {{}}
        }});
      `;
      p.head.appendChild(s);
    }} catch(e) {{}}
    </script>
    """, height=0)

components.html("""
<script>
setInterval(function(){ fetch(window.location.href, {method:'HEAD'}); }, 240000);
</script>
""", height=0)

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

# ================= SIDEBAR =================
st.sidebar.write(f"Hi, {st.session_state.nama}")
st.sidebar.write(f"{st.session_state.phone}")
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

# ================= PAGE 1: JOIN BID =================
if menu == "Join Bid":
    tunjuk_header_bid()

    with st.expander("💬 CONTACT ADMIN - Hantar Mesej Kat Admin"):
        st.caption("Tulis je apa masalah kau - admin akan baca kat Admin Panel.")
        mesej_admin = st.text_area("Mesej kau", placeholder="Contoh: Hi admin, saya dah menang bid tapi seller tak reply...", key="mesej_admin_input")
        if st.button("HANTAR MESEJ KAT ADMIN", use_container_width=True, type="primary"):
            if not mesej_admin.strip():
                st.error("Tulis mesej dulu bro.")
            else:
                supabase.table("admin_messages").insert({
                    "sender_phone": st.session_state.phone,
                    "sender_nama": st.session_state.nama,
                    "mesej": mesej_admin.strip()
                }).execute()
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
                    st.caption(f"Leading: {last_bid[0]['bidder_nama']}{badge_leader} - RM {last_bid[0]['harga']}")

                if saya_menang:
                    seller_no = normalize_phone(m["seller_phone"])
                    if seller_no.startswith("0"):
                        seller_no = "60" + seller_no[1:]
                    wa_link = f"https://wa.me/{seller_no}?text=Hi, saya PEMENANG bid {m['model']} {m['plat']} kat BID MOTOR. Harga menang RM {m['harga_now']}"
                    st.success(f"🏆 TAHNIAH! KAU MENANG! No Plat penuh: {m['plat']}")
                    st.link_button("📲 WhatsApp Seller - KAU MENANG!", wa_link, use_container_width=True, type="primary")

                col1, col2 = st.columns(2)
                with col1:
                    if not tamat:
                        step = m.get("bid_step", 100) or 100
                        bid_baru = m["harga_now"] + step
                        if st.button(f"BID RM {bid_baru} (+RM {step})", key=f"bid_{m['id']}", use_container_width=True):
                            supabase.table("bids").insert({"motor_id": m["id"], "bidder_phone": st.session_state.phone, "bidder_nama": st.session_state.nama, "harga": bid_baru}).execute()
                            supabase.table("motors").update({"harga_now": bid_baru}).eq("id", m["id"]).execute()
                            if last_bid and last_bid[0]['bidder_phone'] != st.session_state.phone:
                                hantar_notif_onesignal(last_bid[0]['bidder_phone'], "Bid kau dah kena potong! 😱", f"{m['model']} dah kena bid RM {bid_baru}. Bid balik sekarang!")
                            if m.get("seller_phone") and m.get("seller_phone") != st.session_state.phone:
                                hantar_notif_onesignal(m.get("seller_phone"), "Ada orang bid barang kau! 🔥", f"{m['model']} sekarang RM {bid_baru}.")
                            st.success(f"Kau dah bid RM {bid_baru}!")
                            st.rerun()
                    else:
                        st.button("BID DITUTUP", key=f"bid_closed_{m['id']}", disabled=True, use_container_width=True)
                with col2:
                    if tamat and not saya_menang:
                        st.caption("Bid dah tamat. WhatsApp untuk pemenang sahaja.")
                    elif not tamat:
                        st.caption("WhatsApp dibuka untuk pemenang lepas bid tamat.")

            if m.get("gambar_url"):
                with st.expander(f"🔍 Gambar Besar - {m['model']}"):
                    for g in [x.strip() for x in m["gambar_url"].split(",") if x.strip()]:
                        st.image(g, use_container_width=True)

            bids_public = supabase.table("bids").select("*").eq("motor_id", m["id"]).order("harga", desc=True).execute().data
            if bids_public:
                harga_mula_motor = m.get("harga_mula", m["harga_now"])
                naik = m["harga_now"] - harga_mula_motor
                st.markdown(f"""<div style="background:#2b0a0a; border:1px solid #ff3333; padding:8px; border-radius:8px; margin-top:6px; font-size:13px;"><span style="color:#ffcc00; font-weight:bold;">🔥 {len(bids_public)} ORANG DAH BID! NAIK RM {naik}</span> <span style="color:white;">dari RM {harga_mula_motor}</span></div>""", unsafe_allow_html=True)
                for b in bids_public[:3]:
                    nama_sorok = sorok_nama(b.get('bidder_nama',''))
                    phone_sorok = sorok_phone(b.get('bidder_phone',''))
                    is_verified_bidder = verified_map.get(b.get('bidder_phone'), False)
                    badge_bidder = " ✅ Verified" if is_verified_bidder else ""
                    if b == bids_public[0]:
                        st.caption(f"🥇 {nama_sorok}{badge_bidder} ({phone_sorok}) - RM {b['harga']} 🔥")
                    else:
                        st.caption(f"👤 {nama_sorok}{badge_bidder} ({phone_sorok}) - RM {b['harga']}")
            else:
                st.caption("👀 Belum ada bid lagi - Kau jadi PERTAMA!")
            st.divider()
            if m.get("gambar_url"):
                g1 = [g.strip() for g in m["gambar_url"].split(",") if g.strip()][0]
                st.link_button("📥 Download Gambar | 📸 Post Kat FB", g1, key=f"dl_{m['id']}", use_container_width=True)
            caption_fb = f"""MOTOR TENGAH BID! 🔥
Model: {m['model']} | Tahun: {m.get('tahun','-')} | Mileage: {m.get('mileage','-')} KM | Lokasi: {m.get('lokasi','Shah Alam, Selangor')}
Harga Sekarang: RM {m['harga_now']} | Bid Tamat: {m.get('end_time','-')}
Nak bid? https://bid-motor.streamlit.app/
"""
            st.code(caption_fb, language=None)

    st.markdown("""
    <div style="background:#111; border:1px solid #444; padding:12px; border-radius:10px; font-size:11px; color:#aaa; margin-top:20px; line-height:1.5;">
    <b style="color:white;">⚖️ PENAFIAN / DISCLAIMER - BACA DULU SEBELUM BID</b><br><br>
    1. BID MOTOR hanya platform untuk papar iklan & bid sahaja. Kami <b>BUKAN</b> penjual, pembeli, ejen atau orang tengah.<br>
    2. Semua urusan jual beli, pembayaran, tukar nama, check motor & serahan adalah <b>TERUS antara seller & bidder</b>. Sila check motor depan-depan sebelum bayar.<br>
    3. Kami tidak jamin keadaan motor, mileage, geran, roadtax atau apa-apa info dari seller. Bidder tanggung sendiri risiko.<br>
    4. Bayaran <b>RM10 SETAHUN</b> adalah yuran kos urus platform & pengesahan akaun sahaja. <b>Bukan deposit, bukan bayaran motor, dan tidak akan dikembalikan (non-refundable)</b> walau apa alasan.<br>
    5. BID MOTOR tidak bertanggungjawab atas sebarang kerugian, penipuan, pertelingkahan atau saman antara seller & bidder. Sebarang dispute, sila selesaikan sesama sendiri.<br>
    6. Dengan menekan BID, anda setuju dengan semua syarat di atas.
    </div>
    """, unsafe_allow_html=True)

# ================= PAGE 2: LISTING MY BID =================
elif menu == "Listing My Bid":
    st.title("Listing My Bid")
    st.write("Isi betul-betul. Kalau tipu pasal geran / mileage, admin akan ban.")
    st.caption("⚖️ Dengan letak iklan kat sini, seller setuju BID MOTOR hanya platform iklan sahaja. Seller bertanggungjawab penuh atas ketepatan info motor, urusan jual beli & tukar nama. BID MOTOR tidak terlibat dalam pembayaran & tidak bertanggungjawab atas sebarang dispute.")
    kategori = st.selectbox("Kategori Bid", ["Motor", "Helmet", "Riding Jacket", "Shoes", "Gloves", "Riding Pants", "Lain-lain Accessories"], key="kategori_listing")
    with st.form("jual_motor"):
        if kategori == "Motor":
            model_pilihan = st.selectbox("Model", ["Yamaha Y15ZR", "Yamaha NVX 155", "Honda RSX 150", "Honda Vario 160", "Yamaha LC135", "Lain-lain"])
            model = st.text_input("Taip Model Motor") if model_pilihan == "Lain-lain" else model_pilihan
            tahun = st.number_input("Tahun Motor", 1980, 2026, 2021)
            plat = st.text_input("No Plat", placeholder="BXX 1234").upper()
            mileage = st.number_input("Mileage (KM)", 0, 200000, 15000)
            roadtax = st.selectbox("Roadtax", ["Hidup", "Mati"])
            geran = st.selectbox("Geran", ["Ada, Nama Sendiri", "Ada, Boleh Tukar Nama", "Tiada Geran"])
            penerangan_placeholder = "Contoh: Motor jaga elok, servis on time, tayar baru, tak pernah accident..."
            label_gambar = "Upload Gambar Motor (Max 3 keping - Depan, Tepi, Belakang)"
            label_upload = "Pilih 3 Gambar Motor"
            tips_gambar = "Tips: Gambar 1 = Depan, Gambar 2 = Tepi, Gambar 3 = Belakang / Meter"
        else:
            model = st.text_input("Model / Nama Barang", placeholder="Contoh: AGV K1, Alpinestars, Shoei Z8...")
            tahun = 0
            plat = "-"
            mileage = 0
            roadtax = "-"
            geran = "-"
            penerangan_placeholder = f"Contoh: {kategori} jaga elok, baru pakai 2 kali, saiz L, tak pernah jatuh, semua lengkap..."
            label_gambar = f"Upload Gambar {kategori} (Max 3 keping)"
            label_upload = f"Pilih 3 Gambar {kategori}"
            tips_gambar = "Tips: Gambar 1 = Depan, Gambar 2 = Tepi, Gambar 3 = Detail / Label Saiz"
        lokasi = st.text_input("Lokasi", placeholder="Shah Alam, Selangor")
        harga_mula = st.number_input("Harga Mula Bid / Tapak (RM)", 100, 50000, 3500)
        bid_step = st.number_input("Kenaikan Setiap Bid (RM)", 10, 5000, 100, step=10, help="Contoh: 50 = naik RM50 setiap bid. 500 = naik RM500 setiap bid.")
        st.caption(f"Tapak RM {harga_mula} | Bid pertama akan jadi RM {harga_mula + bid_step} | Lepas tu naik RM {bid_step} setiap kali.")
        penerangan = st.text_area("Penerangan", placeholder=penerangan_placeholder)
        st.write(label_gambar)
        gambar_files = st.file_uploader(label_upload, type=["jpg", "jpeg", "png"], accept_multiple_files=True)
        st.caption(tips_gambar)
        hari = st.slider("Berapa hari nak buka bid?", 1, 7, 3)
        btn_label = "LETAK MOTOR UNTUK BID" if kategori == "Motor" else "LETAK UNTUK BID"
        submit = st.form_submit_button(btn_label, use_container_width=True)
        if submit:
            if kategori == "Motor":
                if not model or not plat or not lokasi:
                    st.error("Isi Model, No Plat dan Lokasi dulu.")
                    st.stop()
            else:
                if not model or not lokasi:
                    st.error("Isi Model dan Lokasi dulu.")
                    st.stop()
            if not gambar_files:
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
                        "gambar_url": gambar_url_gabung, "status": "live", "end_time": end.isoformat(),
                        "kategori": kategori, "bid_step": bid_step
                    }).execute()
                st.success("Motor kau dah naik! Orang dah boleh bid sekarang.")
                st.balloons()

# ================= PAGE: MOHON VERIFIED =================
elif menu == "✅ Mohon Verified":
    st.title("✅ Mohon Verified Bidder")
    try:
        user_now = supabase.table("users").select("*").eq("phone", st.session_state.phone).execute().data[0]
        dah_verified = bool(user_now.get("is_verified", False))
    except:
        dah_verified = False

    if dah_verified:
        st.success("✅ Akaun kau DAH VERIFIED dah bro! Badge ✅ dah keluar kat nama kau masa bid.")
        st.info("Tak payah mohon lagi. Bid je macam biasa, orang akan nampak kau trusted.")
    else:
        st.info("🔒 NAK BID KENA VERIFIED DULU!")
        st.write("Untuk elak JOYBIDDER - bid lepas tu hilang, seller rugi masa, orang lain pun rugi peluang.")
        st.write("✅ **Cara Verified:** Mohon kat sini, admin akan check, lepas tu bayar **RM10 SETAHUN je** untuk kos urus platform.")
        st.write("💰 RM10 setahun je, bukan setiap bid. Lepas verified, kau boleh bid semua motor setahun.")
        st.markdown("""
        <div style="background:#111; border:1px solid #444; padding:10px; border-radius:8px; font-size:11px; color:#aaa; line-height:1.5;">
        <b style="color:white;">⚖️ Terma RM10 Verified:</b><br>
        - RM10 adalah yuran kos urus platform & pengesahan akaun untuk 1 tahun sahaja.<br>
        - Bukan deposit, bukan bayaran motor.<br>
        - Tidak akan dikembalikan (non-refundable) walau kau tak menang bid, tak jadi beli, atau kena ban sebab langgar rules.<br>
        - Verified tidak bermaksud BID MOTOR jamin kau akan menang bid atau jamin seller akan jual kat kau. Urusan jual beli tetap antara kau & seller.<br>
        - Dengan mohon verified, kau setuju dengan semua terma di atas.
        </div>
        """, unsafe_allow_html=True)
        st.write(f"**Nama:** {st.session_state.nama}")
        st.write(f"**No Phone:** {st.session_state.phone}")
        st.caption("Bila kau tekan bawah ni, admin akan dapat mesej terus kat Inbox Admin.")
        alasan = st.text_area("Kenapa nak Verified? (Optional)", placeholder="Contoh: Saya selalu bid dan bayar on time, nak jual / beli selalu kat sini...")
        if st.button("✅ HANTAR PERMOHONAN VERIFIED KAT ADMIN", use_container_width=True, type="primary"):
            mesej_mohon = f"[MOHON VERIFIED] {st.session_state.nama} ({st.session_state.phone}) nak mohon Verified Bidder."
            if alasan.strip():
                mesej_mohon += f" Alasan: {alasan.strip()}"
            supabase.table("admin_messages").insert({
                "sender_phone": st.session_state.phone,
                "sender_nama": st.session_state.nama,
                "mesej": mesej_mohon
            }).execute()
            st.success("Permohonan dah hantar! Tunggu admin approve. Nanti badge ✅ akan keluar kat nama kau.")
            st.balloons()

# ================= PAGE 3: ADMIN =================
elif menu == "Admin Panel":
    st.title("Admin Panel")
    motors = supabase.table("motors").select("*").order("created_at", desc=True).execute().data
    users = supabase.table("users").select("*").execute().data
    st.metric("Jumlah Motor Pernah Diletak", len(motors))
    st.metric("Anggaran Komisyen (RM100 x motor)", f"RM {len(motors) * 100}")
    tab1, tab2, tab3 = st.tabs(["Urus Iklan", "Urus User / Ban", "📩 Inbox Admin"])
    with tab1:
        st.subheader("Senarai Semua Iklan")
        if not motors:
            st.info("Takde iklan lagi.")
        for m in motors:
            with st.container(border=True):
                st.write(f"**{m['model']} - {m['plat']}** | Seller: {m.get('seller_nama')} ({m.get('seller_phone')}) | Status: {m.get('status')} | Harga: RM {m.get('harga_now')} | Tapak: RM {m.get('harga_mula')} | Step: RM {m.get('bid_step', 100)} | Kategori: {m.get('kategori','Motor')}")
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
                is_verified_now = bool(u.get("is_verified", False))
                tick_verified = st.checkbox("✅ Verified", value=is_verified_now, key=f"verified_{u.get('phone')}")
                if tick_verified != is_verified_now:
                    supabase.table("users").update({"is_verified": tick_verified}).eq("phone", u.get("phone")).execute()
                    st.success(f"{'Dah Verified ✅' if tick_verified else 'Verified dibuang'} - {u.get('nama')}")
                    st.rerun()
    with tab3:
        st.subheader("📩 Mesej Dari User")
        try:
            msgs = supabase.table("admin_messages").select("*").order("created_at", desc=True).execute().data
        except:
            msgs = []
            st.error("Table admin_messages belum wujud lagi. Run SQL kat Supabase dulu.")
        if not msgs:
            st.info("Belum ada mesej lagi.")
        for msg in msgs:
            with st.container(border=True):
                st.write(f"**{msg.get('sender_nama')} ({msg.get('sender_phone')})** - {str(msg.get('created_at',''))[:16]}")
                st.write(msg.get('mesej'))
                c1, c2 = st.columns(2)
                with c1:
                    wa_user = normalize_phone(msg.get('sender_phone'))
                    if wa_user.startswith("0"):
                        wa_user = "60" + wa_user[1:]
                    st.link_button("📲 Reply WhatsApp User", f"https://wa.me/{wa_user}", use_container_width=True)
                with c2:
                    if st.button("Padam Mesej", key=f"del_msg_{msg['id']}", use_container_width=True):
                        supabase.table("admin_messages").delete().eq("id", msg["id"]).execute()
                        st.rerun()
