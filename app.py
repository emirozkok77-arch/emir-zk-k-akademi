import streamlit as st
import pandas as pd
import os
import hashlib
from datetime import datetime, date, timedelta
import time
import google.generativeai as genai
from PIL import Image

# --- 🔑 API ANAHTARI ---
API_KEY = "AIzaSyAQe0SZ3XWMfG49viUWRfHShx2M3DrhW_c"

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Emir Özkök Akademi", layout="wide", page_icon="🎓")

# --- 🔥 TITAN CSS (DEVASA & KARE) ---
st.markdown("""
<style>
    /* 1. ARKA PLAN (SABİT) */
    [data-testid="stAppViewContainer"] {
        background-image: linear-gradient(rgba(0,0,0,0.8), rgba(0,0,0,0.8)), url("https://images.unsplash.com/photo-1541339907198-e08756dedf3f?q=80&w=1920");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    [data-testid="stHeader"] { background-color: rgba(0,0,0,0); }

    /* 2. BUTONLAR (STEROID BASILMIŞ HALİ) */
    div.stButton > button {
        width: 100% !important;
        height: 300px !important; /* BURASI DEĞİŞTİ: ZORUNLU DEV YÜKSEKLİK */
        border: 3px solid rgba(255,255,255,0.3) !important;
        border-radius: 30px !important;
        
        /* Yazı Ayarları */
        font-size: 35px !important; /* KOCAMAN YAZI */
        font-weight: 900 !important;
        letter-spacing: 2px;
        text-transform: uppercase;
        text-shadow: 0 5px 15px black;
        color: white !important;
        
        /* Hizalama */
        display: flex;
        flex-direction: column;
        justify-content: flex-end; /* Yazıyı en alta it */
        align-items: center;
        padding-bottom: 30px;
        
        /* Görsel Efektleri */
        box-shadow: 0 20px 50px rgba(0,0,0,0.8);
        transition: all 0.2s ease-in-out;
        
        /* Resim Ayarları */
        background-size: cover !important;
        background-position: center !important;
        background-color: rgba(0,0,0,0.5) !important;
        background-blend-mode: multiply;
    }

    /* HOVER (ÜZERİNE GELİNCE) */
    div.stButton > button:hover {
        transform: scale(1.02); /* Hafif büyüsün */
        border-color: #00E5FF !important; /* Neon Mavi Çerçeve */
        color: #00E5FF !important;
        background-blend-mode: normal; /* Resmi parlat */
        box-shadow: 0 0 50px #00E5FF;
    }

    /* 3. METİNLER */
    h1 { font-size: 80px !important; text-shadow: 0 0 30px black; color: white !important;}
    h3 { font-size: 30px !important; color: #ddd !important; }
    div[data-testid="stMetricValue"] {
        color: #00E5FF !important;
        font-size: 60px !important;
        text-shadow: 0 0 20px #00E5FF;
    }

    /* 4. GİRİŞ KUTULARI */
    .stTextInput > div > div > input {
        height: 60px !important;
        font-size: 20px !important;
        background-color: rgba(0,0,0,0.7) !important;
        color: white !important;
        border: 2px solid #555 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- YAPAY ZEKA ---
try:
    genai.configure(api_key=API_KEY)
    model_text = genai.GenerativeModel('gemini-pro')
    model_vision = genai.GenerativeModel('gemini-1.5-flash')
    ai_active = True
except: ai_active = False

# --- DOSYALAR ---
USER_DATA = "users.csv"; WORK_DATA = "calisma_verileri.csv"
VIDEO_DATA = "videolar.csv"; VIDEO_FOLDER = "ozel_videolar"
FLASHCARD_DATA = "kartlar.csv"; QUESTION_FOLDER = "ogrenci_sorulari"
ADMIN_USER = "emirozkokk"

def make_hashes(p): return hashlib.sha256(str.encode(p)).hexdigest()
def init_files():
    if not os.path.exists(VIDEO_FOLDER): os.makedirs(VIDEO_FOLDER)
    if not os.path.exists(QUESTION_FOLDER): os.makedirs(QUESTION_FOLDER)
    if not os.path.exists(USER_DATA): pd.DataFrame(columns=["username", "password", "ad", "soyad", "telefon", "email", "sehir", "okul", "hedef", "gizlilik", "warnings"]).to_csv(USER_DATA, index=False)
    if not os.path.exists(WORK_DATA): pd.DataFrame(columns=["username", "Tarih", "Ders", "Soru", "Süre"]).to_csv(WORK_DATA, index=False)
    if not os.path.exists(VIDEO_DATA): pd.DataFrame(columns=["baslik", "dosya_yolu", "tarih"]).to_csv(VIDEO_DATA, index=False)
    if not os.path.exists(FLASHCARD_DATA): pd.DataFrame(columns=["username", "soru", "cevap", "bilindimi"]).to_csv(FLASHCARD_DATA, index=False)
init_files()
def get_countdown():
    t = date.today(); y1 = date(2026, 6, 14); y2 = date(2027, 6, 13)
    return (y1-t).days, (y2-t).days
def check_content_safety(text, image=None): return True, "Güvenli"
def add_warning(u): return 0

# --- SAYFA YÖNETİMİ ---
if 'page' not in st.session_state: st.session_state.page = 'login'
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
def go_home(): st.session_state.page = 'dashboard'

# --- 1. GİRİŞ ---
if not st.session_state.logged_in:
    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        st.markdown("<br><br><br><h1 style='text-align: center;'>EMİR ÖZKÖK<br>AKADEMİ</h1>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["GİRİŞ", "KAYIT"])
        with tab1:
            u = st.text_input("Kullanıcı Adı", key="l_u"); p = st.text_input("Şifre", type='password', key="l_p")
            if st.button("SİSTEME GİRİŞ YAP", type="primary"):
                ud = pd.read_csv(USER_DATA); hp = make_hashes(p); user = ud[(ud['username']==u) & (ud['password']==hp)]
                if not user.empty:
                    st.session_state.logged_in=True; st.session_state.username=u
                    st.session_state.realname = f"{user.iloc[0]['ad']} {user.iloc[0]['soyad']}" if 'ad' in user.columns else u
                    st.session_state.target = user.iloc[0]['hedef'] if 'hedef' in user.columns else "YOK"
                    st.session_state.page='dashboard'; st.rerun()
                else: st.error("Hatalı!")
        with tab2:
            st.info("Kayıt Formu")
            k_a=st.text_input("Ad",key="r_a"); k_u=st.text_input("K.Adı",key="r_u"); k_p=st.text_input("Şifre",key="r_p")
            if st.button("KAYDI TAMAMLA"): 
                ud=pd.read_csv(USER_DATA)
                if k_u not in ud['username'].values: pd.concat([ud,pd.DataFrame([[k_u,make_hashes(k_p),k_a,"","","","","","",True,0]],columns=ud.columns)],ignore_index=True).to_csv(USER_DATA,index=False); st.success("OK")

# --- 2. DASHBOARD ---
elif st.session_state.page == 'dashboard':
    real_name = st.session_state.get('realname', st.session_state.username)
    target = st.session_state.get('target', 'BELİRLENMEDİ')

    c1, c2 = st.columns([6, 1])
    c1.markdown(f"<h1>👋 {real_name}</h1>", unsafe_allow_html=True)
    c1.markdown(f"<h3>🎯 HEDEF: <span style='color:#00E5FF; text-decoration: underline;'>{target}</span></h3>", unsafe_allow_html=True)
    if c2.button("ÇIKIŞ"): st.session_state.logged_in=False; st.rerun()
    st.divider()

    d1, d2 = get_countdown()
    m1, m2 = st.columns(2)
    m1.metric("YKS 2026", f"{d1}", "Gün"); m2.metric("YKS 2027", f"{d2}", "Gün")
    st.markdown("<br><br>", unsafe_allow_html=True)

    # 🔥🔥 DEVASA BUTON IZGARASI (3'erli Sütun = Daha Büyük Butonlar) 🔥🔥
    
    # 1. SATIR
    col1, col2, col3 = st.columns(3)
    with col1:
        # KRONOMETRE
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(1) div.stButton button {background-image: url('https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?q=80&w=1000') !important;}</style>""", unsafe_allow_html=True)
        if st.button("⏱️\nODAKLAN"): st.session_state.page='kronometre'; st.rerun()
        
    with col2:
        # KAYIT
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(2) div.stButton button {background-image: url('https://images.unsplash.com/photo-1506784983877-45594efa4cbe?q=80&w=1000') !important;}</style>""", unsafe_allow_html=True)
        if st.button("📝\nKAYIT GİR"): st.session_state.page='kayit'; st.rerun()

    with col3:
        # AI KOÇ
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(3) div.stButton button {background-image: url('https://images.unsplash.com/photo-1531746790731-6c087fecd65a?q=80&w=1000') !important;}</style>""", unsafe_allow_html=True)
        if st.button("🤖\nAI KOÇ"): st.session_state.page='ai'; st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 2. SATIR
    col4, col5, col6 = st.columns(3)
    with col4:
        # SORU AT (Resmi nth-of-type ile değil inline style ile basıyoruz çünkü sıra karışabilir)
        # Ama Streamlit inline style kabul etmez, o yüzden CSS trick devam.
        # Burada trick: Her sütunun içindeki butonu hedefliyoruz.
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(1) div.stButton button {background-image: url('https://images.unsplash.com/photo-1632571401005-458e9d244591?q=80&w=1000');}</style>""", unsafe_allow_html=True)
        if st.button("📸\nSORU AT"): st.session_state.page='soru_sor'; st.rerun()
    
    with col5:
        # DERSLER
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(2) div.stButton button {background-image: url('https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?q=80&w=1000');}</style>""", unsafe_allow_html=True)
        if st.button("📺\nDERSLER"): st.session_state.page='tv'; st.rerun()
        
    with col6:
        # LİDERLİK
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(3) div.stButton button {background-image: url('https://images.unsplash.com/photo-1461896836934-ffe607ba8211?q=80&w=1000');}</style>""", unsafe_allow_html=True)
        if st.button("🏆\nSIRALAMA"): st.session_state.page='liderlik'; st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. SATIR (TEK KART)
    c7, c8, c9 = st.columns(3)
    with c8: # Ortaya koyalım
        # KARTLAR
        st.markdown("""<style>div[data-testid="column"]:nth-of-type(2) div.stButton button {background-image: url('https://images.unsplash.com/photo-1596495577886-d920f1fb7238?q=80&w=1000');}</style>""", unsafe_allow_html=True)
        if st.button("🧠\nKARTLAR"): st.session_state.page='kartlar'; st.rerun()

# --- 3. ALT SAYFALAR ---
elif st.session_state.page == 'kronometre':
    st.button("← GERİ", on_click=go_home); st.header("ODAKLANMA")
    c1,c2=st.columns(2)
    if 'cs' not in st.session_state: st.session_state.cs=None
    if c1.button("BAŞLAT", type="primary"): st.session_state.cs=time.time()
    if c1.button("DURDUR"): st.session_state.cs=None
    if st.session_state.cs:
        while True: m,s=divmod(int(time.time()-st.session_state.cs),60); c2.markdown(f"<h1 style='font-size:100px;'>{m:02d}:{s:02d}</h1>",unsafe_allow_html=True); time.sleep(1)

elif st.session_state.page == 'kayit':
    st.button("← GERİ", on_click=go_home); st.header("VERİ GİRİŞİ")
    with st.form("k"):
        d=st.selectbox("Ders",["Mat","Fiz","Kim","Bio","Tr"]); s=st.number_input("Soru",0); t=st.date_input("Tarih"); su=st.number_input("Süre",0)
        if st.form_submit_button("KAYDET"): pd.concat([pd.read_csv(WORK_DATA),pd.DataFrame([[st.session_state.username,t,d,s,su]],columns=["username","Tarih","Ders","Soru","Süre"])],ignore_index=True).to_csv(WORK_DATA,index=False); st.success("OK")

elif st.session_state.page == 'ai':
    st.button("← GERİ", on_click=go_home); st.header("AI KOÇ")
    if "messages" not in st.session_state: st.session_state.messages=[]
    for m in st.session_state.messages: st.chat_message(m["role"]).write(m["content"])
    if p:=st.chat_input("Sor..."):
        st.session_state.messages.append({"role":"user","content":p}); st.chat_message("user").write(p)
        if ai_active: r=model_text.generate_content(f"Sen Emir Akademi koçusun. {p}").text; st.chat_message("assistant").write(r); st.session_state.messages.append({"role":"assistant","content":r})

elif st.session_state.page == 'soru_sor':
    st.button("← GERİ", on_click=go_home); st.header("SORU GÖNDER")
    with st.form("s"):
        f=st.file_uploader("Fotoğraf", type=["jpg","png"])
        if st.form_submit_button("GÖNDER"): 
             img=Image.open(f); img.save(os.path.join(QUESTION_FOLDER, f"{st.session_state.username}_{int(time.time())}.png")); st.success("İletildi.")

elif st.session_state.page == 'tv':
    st.button("← GERİ", on_click=go_home); st.header("ÖZEL DERSLER")
    if st.session_state.username==ADMIN_USER:
        t=st.text_input("Başlık"); f=st.file_uploader("Video",type=["mp4"])
        if st.button("YAYINLA") and f: p=os.path.join(VIDEO_FOLDER,f.name); open(p,"wb").write(f.getbuffer()); pd.concat([pd.read_csv(VIDEO_DATA),pd.DataFrame([[t,p,str(date.today())]],columns=["baslik","dosya_yolu","tarih"])],ignore_index=True).to_csv(VIDEO_DATA,index=False); st.success("OK")
    v=pd.read_csv(VIDEO_DATA)
    for i,r in v.iloc[::-1].iterrows(): 
        if os.path.exists(r['dosya_yolu']): st.write(f"**{r['baslik']}**"); st.video(r['dosya_yolu'])

elif st.session_state.page == 'liderlik':
    st.button("← GERİ", on_click=go_home); st.header("SIRALAMA")
    df=pd.read_csv(WORK_DATA); u=pd.read_csv(USER_DATA); d=df[df['Tarih']==str(date.today())]
    if not d.empty:
        l=d.groupby("username")[["Soru","Süre"]].sum().reset_index().sort_values(by="Soru",ascending=False).merge(u[['username','gizlilik']],on='username',how='left')
        if st.session_state.username!=ADMIN_USER: l['username']=l.apply(lambda x:x['username'] if str(x['gizlilik'])=='True' else 'GİZLİ',axis=1)
        st.table(l)

elif st.session_state.page == 'kartlar':
    st.button("← GERİ", on_click=go_home); st.header("KARTLAR")
    t1,t2=st.tabs(["EKLE","ÇALIŞ"])
    with t1:
        q=st.text_input("Soru"); a=st.text_area("Cevap")
        if st.button("EKLE"): pd.concat([pd.read_csv(FLASHCARD_DATA),pd.DataFrame([[st.session_state.username,q,a,0]],columns=["username","soru","cevap","bilindimi"])],ignore_index=True).to_csv(FLASHCARD_DATA,index=False); st.success("OK")
    with t2:
        df=pd.read_csv(FLASHCARD_DATA); m=df[df['username']==st.session_state.username]
        if not m.empty:
            if 'curr_c' not in st.session_state: st.session_state.curr_c=m.sample(1).iloc[0]
            if 'flip' not in st.session_state: st.session_state.flip=False
            txt=st.session_state.curr_c['cevap'] if st.session_state.flip else st.session_state.curr_c['soru']
            st.markdown(f"<div style='border:1px solid #333; padding:50px; text-align:center; background:rgba(0,0,0,0.5);'><h2>{txt}</h2></div>", unsafe_allow_html=True)
            if st.button("ÇEVİR"): st.session_state.flip = not st.session_state.flip; st.rerun()
            if st.button("SONRAKİ"): st.session_state.curr_c=m.sample(1).iloc[0]; st.session_state.flip=False; st.rerun()