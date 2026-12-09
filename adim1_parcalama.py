"""
ADIM 1: PDF okuma ve parçalama (chunking)

Bu adımda henüz yapay zeka yok. Sadece:
  1. PDF'i sayfa sayfa okuyoruz
  2. Her sayfayı küçük parçalara bölüyoruz
  3. Her parçanın hangi dosya ve sayfadan geldiğini kaydediyoruz

Kullanım:
  python adim1_parcalama.py notlar.pdf
"""

import sys
from pathlib import Path

from pypdf import PdfReader

PARCA_BOYU = 800   # bir parçadaki yaklaşık karakter sayısı
ORTAKLIK = 150     # ardışık parçaların birbiriyle örtüşen kısmı


def pdf_oku(dosya_yolu: str) -> list[dict]:
    """PDF'i sayfa sayfa okur. Her sayfa için {sayfa, metin} döner."""
    okuyucu = PdfReader(dosya_yolu)
    sayfalar = []
    for i, sayfa in enumerate(okuyucu.pages, start=1):
        metin = sayfa.extract_text() or ""
        metin = " ".join(metin.split())  # fazla boşluk ve satır sonlarını temizle
        if metin:
            sayfalar.append({"sayfa": i, "metin": metin})
    return sayfalar


def metni_parcala(metin: str) -> list[str]:
    """
    Metni PARCA_BOYU uzunluğunda, ORTAKLIK kadar örtüşen parçalara böler.

    Neden örtüşme? Bir cümle iki parçanın sınırına denk gelirse
    ortadan kesilip anlamını kaybetmesin diye.
    """
    parcalar = []
    baslangic = 0
    while baslangic < len(metin):
        bitis = baslangic + PARCA_BOYU

        # Kelimeyi ortadan kesmemek için en yakın boşluğa geri çekil
        if bitis < len(metin):
            bosluk = metin.rfind(" ", baslangic, bitis)
            if bosluk > baslangic:
                bitis = bosluk

        parcalar.append(metin[baslangic:bitis].strip())

        if bitis >= len(metin):
            break
        yeni = max(bitis - ORTAKLIK, baslangic + 1)
        # Yeni parça da kelimenin ortasından başlamasın: sonraki boşluğa ilerle
        bosluk = metin.find(" ", yeni, bitis)
        baslangic = bosluk + 1 if bosluk != -1 else yeni
    return parcalar


def dokumani_hazirla(dosya_yolu: str) -> list[dict]:
    """PDF'i okuyup kaynak bilgisiyle birlikte parçalar listesi döner."""
    dosya_adi = Path(dosya_yolu).name
    sonuc = []
    for sayfa in pdf_oku(dosya_yolu):
        for j, parca in enumerate(metni_parcala(sayfa["metin"])):
            if len(parca) < 50:   # çok kısa parçaları atla
                continue
            sonuc.append({
                "id": f"{dosya_adi}-s{sayfa['sayfa']}-p{j}",
                "metin": parca,
                "dosya": dosya_adi,
                "sayfa": sayfa["sayfa"],
            })
    return sonuc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python adim1_parcalama.py dosya.pdf")
        sys.exit(1)

    parcalar = dokumani_hazirla(sys.argv[1])

    print(f"Toplam parça sayısı: {len(parcalar)}")
    if parcalar:
        ort = sum(len(p["metin"]) for p in parcalar) / len(parcalar)
        print(f"Ortalama parça uzunluğu: {ort:.0f} karakter\n")
        for p in parcalar[:2]:
            print(f"--- {p['id']} (sayfa {p['sayfa']}) ---")
            print(p["metin"][:300], "...\n")