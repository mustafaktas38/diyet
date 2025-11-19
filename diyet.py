import streamlit as st
import google.generativeai as genai

# --- AYARLAR ---
# Google AI Studio'dan aldığın şifreyi buraya yapıştır
API_KEY = "AIzaSyBbbRw3PMyuHJP0jYQvDgBGQ2va8TpYmb8"  

# --- Model Ayarı (Doğrudan çalışan modeli seçtik) ---
MODEL_ISMI = "gemini-flash-latest" 

# --- Sayfa Ayarları ---
st.set_page_config(page_title="AI Diyetisyen", page_icon="🥗")
st.title("🥗 AI Destekli Diyetisyen")

# --- Yan Menü ---
st.sidebar.header("👤 Profil Bilgileri")
cinsiyet = st.sidebar.radio("Cinsiyet", ("Erkek", "Kadın"))
yas = st.sidebar.number_input("Yaş", 10, 100, 24)
boy = st.sidebar.number_input("Boy (cm)", 100, 250, 175)
kilo = st.sidebar.number_input("Kilo (kg)", 30, 200, 98)

aktivite_secenekleri = {
    "Hareketsiz (Masa başı)": 1.2,
    "Az Hareketli (Haftada 1-2 gün)": 1.375,
    "Orta Hareketli (Haftada 3-4 gün)": 1.55,
    "Çok Hareketli (Haftada 5+ gün)": 1.725,
    "Sporcu": 1.9
}
aktivite_adi = st.sidebar.selectbox("Aktivite Düzeyi", list(aktivite_secenekleri.keys()))
aktivite_katsayisi = aktivite_secenekleri[aktivite_adi]

st.sidebar.divider()
st.sidebar.info(f"⚡ Kullanılan Model:\n{MODEL_ISMI}")

# --- Ana Ekran ---
st.write("Vücut analizi yapar ve Yapay Zeka ile size özel menü hazırlar.")
st.divider()

if st.button("Programı Hazırla"):
    
    # 1. Matematiksel Hesaplamalar
    boy_m = boy / 100
    vki = kilo / (boy_m ** 2)
    
    if cinsiyet == "Erkek":
        bmr = (10 * kilo) + (6.25 * boy) - (5 * yas) + 5
    else:
        bmr = (10 * kilo) + (6.25 * boy) - (5 * yas) - 161
        
    tdee = bmr * aktivite_katsayisi
    
    # 2. Hedef ve Durum Analizi
    if vki < 18.5:
        durum = "Zayıf"
        hedef_kalori = tdee + 300
        amac = "Kilo Almak"
        renk = "blue"
    elif 18.5 <= vki < 25:
        durum = "İdeal"
        hedef_kalori = tdee
        amac = "Formu Korumak"
        renk = "green"
    else:
        durum = "Fazla Kilolu"
        hedef_kalori = tdee - 500
        amac = "Kilo Vermek"
        renk = "orange"

    # 3. Sonuç Gösterimi
    col1, col2 = st.columns(2)
    col1.metric("Vücut Kitle İndeksi (VKİ)", f"{vki:.2f}", durum)
    col2.metric("Hedef Günlük Kalori", f"{int(hedef_kalori)} kcal")
    
    st.divider()

    # 4. Yapay Zeka Entegrasyonu
    st.subheader("🤖 Yapay Zeka Şefin Önerisi")
    
    if not API_KEY or API_KEY == "BURAYA_YAPISTIR":
        st.error("⚠️ Lütfen kod dosyasının içine Google API Anahtarınızı yapıştırın!")
    else:
        try:
            # Bağlantıyı Kur
            genai.configure(api_key=API_KEY)
            model = genai.GenerativeModel(MODEL_ISMI)
            
            with st.spinner('Şef sizin için mutfakta... 🍳'):
                # Yapay Zekaya Giden Emir (Prompt)
                istem = f"""
                Sen profesyonel bir diyetisyensin.
                Danışan Profili:
                - Cinsiyet: {cinsiyet}, Yaş: {yas}, Boy: {boy}cm, Kilo: {kilo}kg
                - Durum: {durum} (VKİ: {vki:.1f})
                - Günlük Alman Gereken: {int(hedef_kalori)} kalori
                - Hedef: {amac}
                
                GÖREV:
                Bu kişiye uygun, tamamen Türk damak tadına hitap eden, malzemeleri markette kolay bulunan,
                1 GÜNLÜK örnek beslenme programı hazırla.
                
                Çıktı Formatı:
                - Sabah: [Yemekler]
                - Ara Öğün: [Seçenekler]
                - Öğle: [Yemekler]
                - Ara Öğün: [Seçenekler]
                - Akşam: [Yemekler]
                - 💡 Diyetisyen Notu: [Kısa bir tavsiye]
                """
                
                cevap = model.generate_content(istem)
                st.markdown(cevap.text)
                
        except Exception as e:
            st.error("Bir hata oluştu. Lütfen API anahtarını kontrol edin.")
            st.error(f"Hata detayı: {e}")