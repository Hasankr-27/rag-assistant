"""
ADIM 7: Sorgu genişletme (query expansion)

Gözlem: "program çökmesin diye kullanılan koda ne denir" sorusunda "hata", "istisna",
"try" gibi kelimeler geçmiyor. Bu yüzden arama, konuyu açıklayan sayfaları bulamıyor.
Model de kendisine verilen alakasız parçalara bakıp haklı olarak "YOK" diyor.

Çözüm: Aramadan ÖNCE modele "bu soru hangi teknik terimlerle ilgili?" diye soruyoruz
ve bu terimleri soruya ekleyip öyle arıyoruz.

Önemli: Modelin kendi bilgisini burada sadece DOĞRU SAYFALARI BULMAK için kullanıyoruz.
Cevap yine sadece notlardaki parçalara dayanarak yazılıyor (adım 3 ve 6 değişmedi).

Kullanım:
  python adim7_genisletme.py "program çökmesin diye kullanılan koda ne denir"
"""

import sys

import ollama

from adim3_cevap import SOHBET_MODELI
from adim5_hibrit import hibrit_ara
from adim6_kontrol import ilgili_parcalari_sec

GENISLETME_TALIMATI = """Kullanıcı, ders notlarında arama yapan bir sisteme soru soruyor.
Görevin: Bu sorunun konusunu anlatan bir ders notunda geçmesi muhtemel 3-6 teknik terim yaz.
Türkçe terimlerin yanına varsa İngilizce karşılıklarını da ekle.
Sadece terimleri virgülle ayırarak yaz. Açıklama yapma, soruyu cevaplama."""


def soruyu_genislet(soru: str) -> str:
    """Soruyla ilgili arama terimlerini döner, örneğin 'istisna yönetimi, exception, try catch'."""
    cevap = ollama.chat(
        model=SOHBET_MODELI,
        messages=[
            {"role": "system", "content": GENISLETME_TALIMATI},
            {"role": "user", "content": soru},
        ],
        options={"temperature": 0, "num_predict": 40},
    )
    return cevap["message"]["content"].strip()


def genisletilmis_ara(soru: str, k: int = 5) -> tuple[list[dict], str]:
    """Soruyu genişletip hibrit arama yapar. (parçalar, eklenen terimler) döner."""
    terimler = soruyu_genislet(soru)
    return hibrit_ara(f"{soru} {terimler}", k=k), terimler


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Kullanım: python adim7_genisletme.py "sorun"')
        sys.exit(1)

    soru = " ".join(sys.argv[1:])
    parcalar, terimler = genisletilmis_ara(soru)

    print(f"Soru: {soru}")
    print(f"Eklenen terimler: {terimler}\n")
    for i, p in enumerate(parcalar, start=1):
        print(f"  [{i}] {p['dosya'][:12]} s.{p['sayfa']:<3} anlam {p['skor']:.2f}  bm25 {p['bm25']:5.2f}  | {p['metin'][:50]}")

    ise_yarayan, _ = ilgili_parcalari_sec(soru, parcalar, goster=True)
    if ise_yarayan:
        secilenler = [p["dosya"][:12] + " s." + str(p["sayfa"]) for p in ise_yarayan]
        print(f"\nModelin seçtikleri: {secilenler}")
    else:
        print("\nModelin kararı: hiçbiri işe yaramıyor, notlarda yok")