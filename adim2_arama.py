"""
ADIM 2: Embedding ve anlamsal arama

Bu adımda:
  1. Adım 1'deki parçaları bge-m3 ile vektörlere çeviriyoruz
  2. Vektörleri ve parçaları "veri" klasörüne kaydediyoruz
  3. Bir soruyu da vektöre çevirip ona anlamca en yakın parçaları buluyoruz

Kullanım:
  python adim2_arama.py yukle pdfler/notlar.pdf   (eskilerin üstüne ekler)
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
    cevap = ollama.embed(
        model=EMBED_MODEL,
        input=metinler,
        options={"num_gpu": 0},  # ekran kartını qwen'e bırak, bge-m3 işlemcide çalışsın
    )
    return np.array(cevap["embeddings"], dtype=np.float32)


def kayitli_veriyi_oku() -> tuple[np.ndarray | None, list[dict]]:
    """Diskteki vektörleri ve parçaları okur. Henüz hiç kayıt yoksa (None, []) döner."""
    if not VEKTOR_DOSYASI.exists():
        return None, []
    return np.load(VEKTOR_DOSYASI), json.loads(PARCA_DOSYASI.read_text(encoding="utf-8"))


def kaydet(vektorler: np.ndarray | None, parcalar: list[dict]) -> None:
    """Vektörleri ve parçaları diske yazar. Hiç parça kalmadıysa dosyaları siler."""
    if not parcalar:
        VEKTOR_DOSYASI.unlink(missing_ok=True)
        PARCA_DOSYASI.unlink(missing_ok=True)
        return
    VERI_KLASORU.mkdir(exist_ok=True)
    np.save(VEKTOR_DOSYASI, vektorler)
    PARCA_DOSYASI.write_text(json.dumps(parcalar, ensure_ascii=False, indent=2), encoding="utf-8")


def dosyayi_cikar(dosya_adi: str) -> None:
    """Bir PDF'e ait bütün parçaları ve vektörleri veritabanından çıkarır."""
    vektorler, parcalar = kayitli_veriyi_oku()
    kalanlar = [i for i, p in enumerate(parcalar) if p["dosya"] != dosya_adi]
    kaydet(vektorler[kalanlar] if kalanlar else None, [parcalar[i] for i in kalanlar])


def kayitli_dosyalar() -> dict[str, int]:
    """Veritabanındaki her PDF'in adını ve kaç parçası olduğunu döner."""
    _, parcalar = kayitli_veriyi_oku()
    sayilar: dict[str, int] = {}
    for p in parcalar:
        sayilar[p["dosya"]] = sayilar.get(p["dosya"], 0) + 1
    return sayilar


def yukle(pdf_yolu: str) -> None:
    """
    PDF'i parçalar, vektöre çevirir ve veritabanına EKLER.
    Önceden yüklenmiş diğer PDF'ler korunur. Aynı isimli PDF zaten varsa
    eski hali çıkarılıp yenisi konur (aynı notları iki kez yüklemek tekrar oluşturmasın diye).
    """
    yeni_parcalar = dokumani_hazirla(pdf_yolu)
    print(f"{len(yeni_parcalar)} parça bulundu, vektöre çevriliyor...")

    gruplar = []
    for i in range(0, len(yeni_parcalar), GRUP_BOYU):
        grup = yeni_parcalar[i:i + GRUP_BOYU]
        gruplar.append(vektore_cevir([p["metin"] for p in grup]))
        print(f"  {min(i + GRUP_BOYU, len(yeni_parcalar))}/{len(yeni_parcalar)}")
    yeni_vektorler = np.vstack(gruplar)  # tüm grupları tek bir tabloda birleştir

    dosyayi_cikar(Path(pdf_yolu).name)  # aynı dosyanın eski hali varsa temizle
    eski_vektorler, eski_parcalar = kayitli_veriyi_oku()

    if eski_vektorler is None:
        vektorler, parcalar = yeni_vektorler, yeni_parcalar
    else:
        vektorler = np.vstack([eski_vektorler, yeni_vektorler])  # alt alta ekle
        parcalar = eski_parcalar + yeni_parcalar
    kaydet(vektorler, parcalar)

    print(f"\nKaydedildi. Vektör tablosunun şekli: {vektorler.shape}")
    print("(satır = toplam parça sayısı, sütun = her vektördeki sayı adedi)")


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