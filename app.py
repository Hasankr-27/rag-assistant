"""
ADIM 4: Web arayüzü (Streamlit)

Adım 1-3'te yazdığımız fonksiyonları kullanarak tarayıcıda çalışan bir sohbet ekranı.

Çalıştırma:
  streamlit run app.py
"""

from pathlib import Path

import ollama
import streamlit as st

from adim2_arama import VEKTOR_DOSYASI, ara, yukle
from adim3_cevap import SISTEM_TALIMATI, SOHBET_MODELI, istem_olustur

st.set_page_config(page_title="Ders Asistanı", page_icon="📚")


# ---------- Sol panel: PDF yükleme ve ayarlar ----------
with st.sidebar:
    st.header("Notlar")
    dosya = st.file_uploader("PDF yükle", type="pdf")
    if dosya and st.button("Vektöre çevir", type="primary"):
        yol = Path("pdfler") / dosya.name
        yol.parent.mkdir(exist_ok=True)
        yol.write_bytes(dosya.getvalue())
        with st.spinner("Parçalanıyor ve vektöre çevriliyor..."):
            yukle(str(yol))
        st.success(f"{dosya.name} hazır.")

    if VEKTOR_DOSYASI.exists():
        st.caption("Vektör veritabanı hazır, soru sorabilirsin.")
    else:
        st.warning("Önce bir PDF yükleyip vektöre çevir.")

    st.divider()
    st.subheader("Ayarlar")
    esik = st.slider("Benzerlik eşiği", 0.40, 0.70, 0.56, 0.01,
                     help="Bunun altındaki parçalar alakasız sayılır.")
    k = st.slider("Kullanılacak parça sayısı", 1, 5, 3)


# ---------- Yardımcı fonksiyon ----------
def kaynaklari_goster(parcalar: list[dict]) -> None:
    """Cevabın altına açılır bir kaynak listesi koyar."""
    with st.expander(f"Kaynaklar ({len(parcalar)})"):
        for i, p in enumerate(parcalar, start=1):
            st.markdown(f"**[{i}] {p['dosya']}, sayfa {p['sayfa']}** · benzerlik {p['skor']:.2f}")
            st.caption(p["metin"][:400] + "...")


# ---------- Sohbet ekranı ----------
st.title("Ders Asistanı")
st.caption("Ders notlarına dayanarak cevap verir ve kaynak sayfayı gösterir.")

# Streamlit her etkileşimde kodu baştan çalıştırır.
# Önceki mesajları kaybetmemek için session_state'te saklıyoruz.
if "mesajlar" not in st.session_state:
    st.session_state.mesajlar = []

for m in st.session_state.mesajlar:
    with st.chat_message(m["rol"]):
        st.markdown(m["icerik"])
        if m.get("kaynaklar"):
            kaynaklari_goster(m["kaynaklar"])

soru = st.chat_input("Notlarınla ilgili bir soru sor")

if soru:
    st.session_state.mesajlar.append({"rol": "user", "icerik": soru})
    with st.chat_message("user"):
        st.markdown(soru)

    parcalar = []
    with st.chat_message("assistant"):
        if not VEKTOR_DOSYASI.exists():
            cevap = "Önce soldan bir PDF yükleyip vektöre çevirmelisin."
            st.markdown(cevap)
        else:
            parcalar = [p for p in ara(soru, k=k) if p["skor"] >= esik]
            if not parcalar:
                cevap = "Bu soru notlarda geçmiyor."
                st.markdown(cevap)
            else:
                akis = ollama.chat(
                    model=SOHBET_MODELI,
                    messages=[
                        {"role": "system", "content": SISTEM_TALIMATI},
                        {"role": "user", "content": istem_olustur(soru, parcalar)},
                    ],
                    stream=True,
                    options={"temperature": 0},
                )
                # Cevabı kelime kelime ekrana akıtır, bitince tam metni döner
                cevap = st.write_stream(parca["message"]["content"] for parca in akis)
                kaynaklari_goster(parcalar)

    st.session_state.mesajlar.append({"rol": "assistant", "icerik": cevap, "kaynaklar": parcalar})