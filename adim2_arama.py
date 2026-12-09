"""
ADIM 2: Embedding ve anlamsal arama

Bu adımda:
  1. Adım 1'deki parçaları bge-m3 ile vektörlere çeviriyoruz
  2. Vektörleri ve parçaları "veri" klasörüne kaydediyoruz
  3. Bir soruyu da vektöre çevirip ona anlamca en yakın parçaları buluyoruz

Kullanım:
  python adim2_arama.py yukle pdfler/notlar.pdf
  python adim2_arama.py ara "unsafe kod nedir"
"""

import json
import sys
from pathlib import Path

import numpy as np
import ollama

from adim1_parcalama import dokumani_hazirla

EMBED_MODEL = "bge-m3"
VERI_KLASORU = Path("veri")
VEKTOR_DOSYASI = VERI_KLASORU / "vektorler.npy"
PARCA_DOSYASI = VERI_KLASORU / "parcalar.json"
GRUP_BOYU = 16  # Ollama'ya tek seferde gönderilen parça sayısı


def vektore_cevir(metinler: list[str]) -> np.ndarray:
    """Metin listesini bge-m3 ile vektörlere çevirir. Her metin -> 1024 sayı."""
    cevap = ollama.embed(model=EMBED_MODEL, input=metinler)
    return np.array(cevap["embeddings"], dtype=np.float32)


def yukle(pdf_yolu: str) -> None:
    """PDF'i parçalar, parçaları vektöre çevirir ve diske kaydeder."""
    parcalar = dokumani_hazirla(pdf_yolu)
    print(f"{len(parcalar)} parça bulundu, vektöre çevriliyor...")

    gruplar = []
    for i in range(0, len(parcalar), GRUP_BOYU):
        grup = parcalar[i:i + GRUP_BOYU]
        gruplar.append(vektore_cevir([p["metin"] for p in grup]))
        print(f"  {min(i + GRUP_BOYU, len(parcalar))}/{len(parcalar)}")

    vektorler = np.vstack(gruplar)  # tüm grupları tek bir tabloda birleştir

    VERI_KLASORU.mkdir(exist_ok=True)
    np.save(VEKTOR_DOSYASI, vektorler)
    PARCA_DOSYASI.write_text(
        json.dumps(parcalar, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nKaydedildi. Vektör tablosunun şekli: {vektorler.shape}")
    print("(satır = parça sayısı, sütun = her vektördeki sayı adedi)")


def kosinus_benzerligi(vektorler: np.ndarray, soru: np.ndarray) -> np.ndarray:
    """
    Sorunun her parçaya ne kadar benzediğini ölçer.
    1'e yakın = anlamca çok benzer, 0'a yakın = alakasız.
    İki vektör arasındaki açının kosinüsüdür: aynı yönü gösteriyorlarsa açı küçük, kosinüs büyük.
    """
    carpim = vektorler @ soru  # her parça için nokta çarpımı
    uzunluklar = np.linalg.norm(vektorler, axis=1) * np.linalg.norm(soru)
    return carpim / uzunluklar


def ara(soru: str, k: int = 3) -> list[dict]:
    """Soruya anlamca en yakın k parçayı, benzerlik skoruyla birlikte döner."""
    if not VEKTOR_DOSYASI.exists():
        print("Önce 'yukle' komutunu çalıştırmalısın.")
        sys.exit(1)

    vektorler = np.load(VEKTOR_DOSYASI)
    parcalar = json.loads(PARCA_DOSYASI.read_text(encoding="utf-8"))

    soru_vektoru = vektore_cevir([soru])[0]
    skorlar = kosinus_benzerligi(vektorler, soru_vektoru)

    en_iyiler = np.argsort(skorlar)[::-1][:k]  # büyükten küçüğe sırala, ilk k tanesini al
    return [{**parcalar[i], "skor": float(skorlar[i])} for i in en_iyiler]


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("yukle", "ara"):
        print("Kullanım:")
        print('  python adim2_arama.py yukle pdfler/notlar.pdf')
        print('  python adim2_arama.py ara "sorun"')
        sys.exit(1)

    if sys.argv[1] == "yukle":
        yukle(sys.argv[2])
    else:
        for sonuc in ara(sys.argv[2]):
            print(f"--- skor {sonuc['skor']:.3f} | {sonuc['dosya']} sayfa {sonuc['sayfa']} ---")
            print(sonuc["metin"][:300], "...\n")