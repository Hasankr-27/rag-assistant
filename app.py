"""
Web arayüzü (Streamlit)

Arama: hibrit (anlam + kelime, adım 5)
Kontrol: model kaynakların yeterli olup olmadığına EVET/HAYIR ile karar verir (adım 6)
Cevap: qwen2.5 kaynaklara dayanarak, kaynak numarası vererek yazar (adım 3)

Çalıştırma:
  python -m streamlit run app.py
"""

from pathlib import Path

import ollama
import streamlit as st

from adim2_arama import VEKTOR_DOSYASI, dosyayi_cikar, kayitli_dosyalar, yukle
from adim3_cevap import DETAYLI_TALIMAT, SISTEM_TALIMATI, SOHBET_MODELI, istem_olustur
from adim5_hibrit import hibrit_ara
from adim6_kontrol import ilgili_parcalari_sec, komsulari_ekle
from adim7_genisletme import genisletilmis_ara
from adim8_ozet import ozet_cikar, ozet_dosyasi, ozetleri_sil

st.set_page_config(page_title="Ders Asistanı", page_icon="📚")

AVATARLAR = {"user": "🧑", "assistant": "🤖"}

# Streamlit her etkileşimde kodu baştan çalıştırır.
# Önceki mesajları kaybetmemek için session_state'te saklıyoruz.
if "mesajlar" not in st.session_state:
    st.session_state.mesajlar = []


# ---------- Sol panel: PDF yükleme ve ayarlar ----------
with st.sidebar:
    st.header("Notlar")
    dosyalar = st.file_uploader("PDF yükle", type="pdf", accept_multiple_files=True)
    if dosyalar and st.button(f"Vektöre çevir ({len(dosyalar)} dosya)", type="primary"):
        ilerleme = st.progress(0.0)
        for i, dosya in enumerate(dosyalar):
            ilerleme.progress(i / len(dosyalar), text=f"{dosya.name} işleniyor...")
            yol = Path("pdfler") / dosya.name
            yol.parent.mkdir(exist_ok=True)
            yol.write_bytes(dosya.getvalue())
            yukle(str(yol))
            ozetleri_sil(dosya.name)  # PDF değiştiyse eski özetler geçersiz
        ilerleme.progress(1.0, text="Tamamlandı.")

    st.subheader("Yüklü notlar")
    yuklu = kayitli_dosyalar()
    if not yuklu:
        st.warning("Henüz not yok. Yukarıdan PDF yükleyip vektöre çevir.")
    for ad, parca_sayisi in yuklu.items():
        sol, sag = st.columns([5, 1])
        sol.caption(f"**{ad}** · {parca_sayisi} parça")
        if sag.button("✕", key=f"sil_{ad}", help="Bu notu veritabanından çıkar"):
            dosyayi_cikar(ad)
            ozetleri_sil(ad)
            st.rerun()

    if yuklu:
        st.subheader("Özet")
        secilen = st.selectbox("Hangi notun özeti?", list(yuklu), label_visibility="collapsed")
        ozet_turu = st.radio("Özet türü", ["Kısa", "Detaylı"], horizontal=True,
                             help="Detaylı: kısa bir genel bakış ve altında bölüm bölüm, sayfa aralıklarıyla uzun özet.")
        detayli_ozet = ozet_turu == "Detaylı"
        hazir = ozet_dosyasi(secilen, detayli_ozet).exists()
        if st.button("Özeti göster" if hazir else "Özet çıkar"):
            pdf_yolu = Path("pdfler") / secilen
            if not pdf_yolu.exists():
                st.error(f"{pdf_yolu} bulunamadı. PDF'i tekrar yükle.")
            else:
                if hazir:
                    ozet = ozet_cikar(str(pdf_yolu), detayli=detayli_ozet)
                else:
                    cubuk = st.progress(0.0, text="Başlıyor...")
                    ozet = ozet_cikar(str(pdf_yolu), detayli=detayli_ozet,
                                      ilerleme=lambda a, t, m: cubuk.progress(a / t, text=m))
                st.session_state.mesajlar.append(
                    {"rol": "assistant", "icerik": f"**{secilen} · {ozet_turu.lower()} özet**\n\n{ozet}"}
                )
                st.rerun()
        if not hazir:
            st.caption("Bütün PDF okunduğu için birkaç dakika sürebilir. Bir kez çıkarılınca kaydedilir.")

    st.divider()
    st.subheader("Ayarlar")
    k = st.slider("Aranacak parça sayısı", 1, 8, 5,
                  help="Arama bu kadar parça getirir; kaynak kontrolü açıksa model bunlardan işe yarayanları seçer.")
    genislet = st.toggle("Soru genişletme", value=True,
                         help="Aramadan önce model, soruya ilgili teknik terimleri ekler. Farklı kelimelerle sorulan sorularda doğru sayfaları bulmaya yardım eder.")
    cevap_stili = st.radio("Cevap stili", ["Kısa", "Detaylı"], horizontal=True,
                           help="Detaylı: konu adım adım anlatılır, kod örnekleri açıklanır; seçilen sayfaların devamı da modele verilir.")
    kontrol = st.toggle("Kaynak kontrolü", value=True,
                        help="Cevap yazmadan önce model, bulunan parçalardan hangilerinin soruyla ilgili olduğunu seçer.")


# ---------- Yardımcı fonksiyon ----------
def kaynaklari_goster(parcalar: list[dict], baslik: str = "Kaynaklar") -> None:
    """Cevabın altına açılır bir kaynak listesi koyar."""
    with st.expander(f"{baslik} ({len(parcalar)})"):
        for i, p in enumerate(parcalar, start=1):
            st.markdown(
                f"**[{i}] {p['dosya']}, sayfa {p['sayfa']}** · "
                f"anlam {p['skor']:.2f} · kelime {p['bm25']:.1f}"
            )
            st.caption(p["metin"][:400] + "...")


# ---------- Sohbet ekranı ----------
st.title("Ders Asistanı")
st.caption("Ders notlarına dayanarak cevap verir ve kaynak sayfayı gösterir.")


for m in st.session_state.mesajlar:
    with st.chat_message(m["rol"], avatar=AVATARLAR[m["rol"]]):
        st.markdown(m["icerik"])
        if m.get("kaynaklar"):
            kaynaklari_goster(m["kaynaklar"], m.get("kaynak_basligi", "Kaynaklar"))
        if m.get("elenenler"):
            kaynaklari_goster(m["elenenler"], "Elenen parçalar")

soru = st.chat_input("Notlarınla ilgili bir soru sor")

if soru:
    st.session_state.mesajlar.append({"rol": "user", "icerik": soru})
    with st.chat_message("user", avatar=AVATARLAR["user"]):
        st.markdown(soru)

    parcalar, elenenler, kaynak_basligi = [], [], "Kaynaklar"
    with st.chat_message("assistant", avatar=AVATARLAR["assistant"]):
        if not VEKTOR_DOSYASI.exists():
            cevap = "Önce soldan bir PDF yükleyip vektöre çevirmelisin."
            st.markdown(cevap)
        else:
            if genislet:
                with st.spinner("Soru genişletiliyor..."):
                    parcalar, terimler = genisletilmis_ara(soru, k=k)
                st.caption(f"Aranan terimler: {terimler}")
            else:
                parcalar = hibrit_ara(soru, k=k)

            if kontrol:
                with st.spinner("Kaynaklar kontrol ediliyor..."):
                    parcalar, elenenler = ilgili_parcalari_sec(soru, parcalar)

            if not parcalar:
                cevap = "Bu soru notlarda geçmiyor."
                parcalar, elenenler = elenenler, []
                kaynak_basligi = "Bulunan ama alakasız görülen parçalar"
                st.markdown(cevap)
            else:
                detayli = cevap_stili == "Detaylı"
                if detayli:
                    parcalar = komsulari_ekle(parcalar)  # konunun devam eden slaytlarını da ver
                akis = ollama.chat(
                    model=SOHBET_MODELI,
                    messages=[
                        {"role": "system", "content": DETAYLI_TALIMAT if detayli else SISTEM_TALIMATI},
                        {"role": "user", "content": istem_olustur(soru, parcalar)},
                    ],
                    stream=True,
                    options={"temperature": 0},
                )
                # Cevabı kelime kelime ekrana akıtır, bitince tam metni döner
                cevap = st.write_stream(parca["message"]["content"] for parca in akis)
            kaynaklari_goster(parcalar, kaynak_basligi)
            if elenenler:
                kaynaklari_goster(elenenler, "Elenen parçalar")

    st.session_state.mesajlar.append(
        {"rol": "assistant", "icerik": cevap, "kaynaklar": parcalar,
         "kaynak_basligi": kaynak_basligi, "elenenler": elenenler}
    )