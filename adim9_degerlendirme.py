"""
ADIM 9: Değerlendirme

Bu hafta sistemi birçok kez değiştirdik: anlam araması → hibrit → model kontrolü → sorgu genişletme.
Her değişikliğin gerçekten işe yarayıp yaramadığını birkaç örnek soruya bakarak değil,
bir test setiyle SAYILARLA ölçüyoruz.

Test seti (test_seti.json) üç tür soru içerir:
  dogrudan : notlardaki kelimelerle sorulan sorular ("StreamReader sınıfı nedir")
  farkli   : aynı şeyi farklı kelimelerle soran sorular ("bellek adresini tutan değişken")
  yok      : cevabı notlarda olmayan sorular (Python, SQL, kandırıcı sorular)

Ölçtüklerimiz:
  Bulma  : Arama, doğru sayfalardan en az birini ilk k parçanın içine getirdi mi?
  Seçim  : Model, doğru sayfalardan en az birini seçti mi? (kullanıcı doğru cevabı alır mı?)
  Ret    : Notlarda olmayan sorularda model hiçbir parçayı seçmedi mi? ("notlarda yok" dedi mi?)

Kullanım:
  python adim9_degerlendirme.py                 (üç ayarın hepsi, uzun sürer)
  python adim9_degerlendirme.py --ayar hibrit   (tek ayar)
"""

import argparse
import json
import time
from pathlib import Path

from adim2_arama import ara
from adim5_hibrit import hibrit_ara
from adim6_kontrol import ilgili_parcalari_sec
from adim7_genisletme import genisletilmis_ara

K = 5
TEST_DOSYASI = Path("test_seti.json")
SONUC_DOSYASI = Path("degerlendirme_sonuclari.md")

# Her ayar: soru alıp parça listesi döndüren bir fonksiyon
AYARLAR = {
    "anlam": lambda soru: ara(soru, k=K),
    "hibrit": lambda soru: hibrit_ara(soru, k=K),
    "genisletme": lambda soru: genisletilmis_ara(soru, k=K)[0],
}
AYAR_ADLARI = {
    "anlam": "Sadece anlam araması",
    "hibrit": "Hibrit (anlam + BM25)",
    "genisletme": "Hibrit + sorgu genişletme",
}


def dogru_mu(parca: dict, test: dict) -> bool:
    """Parça, sorunun cevabının olduğu dosya ve sayfalardan birinden mi geliyor?"""
    return test["dosya"] in parca["dosya"] and parca["sayfa"] in test["sayfalar"]


def kisa_ad(parca: dict) -> str:
    """'10.hafta YMH 219 ....pdf', sayfa 4  ->  '10.hafta s.4'"""
    return f"{parca['dosya'].split()[0]} s.{parca['sayfa']}"


def soruyu_degerlendir(test: dict, arama) -> dict:
    parcalar = arama(test["soru"])
    secilenler, _ = ilgili_parcalari_sec(test["soru"], parcalar)
    bulunan = [kisa_ad(p) for p in parcalar]
    secilen = [kisa_ad(p) for p in secilenler]

    if test["tur"] == "yok":
        return {"basarili": not secilenler, "bulma": None, "bulunan": bulunan, "secilen": secilen}
    return {
        "bulma": any(dogru_mu(p, test) for p in parcalar),
        "basarili": any(dogru_mu(p, test) for p in secilenler),
        "bulunan": bulunan,
        "secilen": secilen,
    }


def yuzde(liste: list[bool]) -> str:
    return f"%{100 * sum(liste) / len(liste):.0f} ({sum(liste)}/{len(liste)})" if liste else "-"


def ayari_calistir(ad: str, testler: list[dict]) -> tuple[dict, list[str]]:
    print(f"\n=== {AYAR_ADLARI[ad]} ===")
    sonuclar, satirlar = [], []
    baslangic = time.time()
    for i, test in enumerate(testler, start=1):
        s = soruyu_degerlendir(test, AYARLAR[ad])
        sonuclar.append((test, s))
        isaret = "✓" if s["basarili"] else "✗"
        print(f"  [{i:>2}/{len(testler)}] {isaret} {test['soru'][:45]:<45} seçilen: {s['secilen'] or 'YOK'}")
        beklenen = f"{test['dosya']} s.{test['sayfalar']}" if test["tur"] != "yok" else "notlarda yok"
        satirlar.append(f"| {isaret} | {test['tur']} | {test['soru']} | {beklenen} | {', '.join(s['bulunan'])} | {', '.join(s['secilen']) or 'YOK'} |")
    sure = time.time() - baslangic

    cevaplanabilir = [s for t, s in sonuclar if t["tur"] != "yok"]
    ozet = {
        "Bulma": yuzde([s["bulma"] for s in cevaplanabilir]),
        "Seçim (doğrudan)": yuzde([s["basarili"] for t, s in sonuclar if t["tur"] == "dogrudan"]),
        "Seçim (farklı kelimeler)": yuzde([s["basarili"] for t, s in sonuclar if t["tur"] == "farkli"]),
        "Ret (notlarda yok)": yuzde([s["basarili"] for t, s in sonuclar if t["tur"] == "yok"]),
        "Genel başarı": yuzde([s["basarili"] for _, s in sonuclar]),
        "Soru başına süre": f"{sure / len(testler):.1f} sn",
    }
    return ozet, satirlar


if __name__ == "__main__":
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--ayar", choices=list(AYARLAR), help="Sadece bu ayarı çalıştır")
    secenekler = ayristirici.parse_args()
    secilen_ayarlar = [secenekler.ayar] if secenekler.ayar else list(AYARLAR)

    testler = json.loads(TEST_DOSYASI.read_text(encoding="utf-8"))
    print(f"{len(testler)} soru, {len(secilen_ayarlar)} ayar")

    ozetler, detaylar = {}, {}
    for ad in secilen_ayarlar:
        ozetler[ad], detaylar[ad] = ayari_calistir(ad, testler)

    # Karşılaştırma tablosu
    olcutler = list(next(iter(ozetler.values())))
    tablo = ["| Ayar | " + " | ".join(olcutler) + " |", "|" + "---|" * (len(olcutler) + 1)]
    for ad, ozet in ozetler.items():
        tablo.append(f"| {AYAR_ADLARI[ad]} | " + " | ".join(ozet.values()) + " |")

    print("\n" + "\n".join(tablo))

    rapor = ["# Değerlendirme sonuçları", "", f"{len(testler)} soru, ilk {K} parça.", "", *tablo, ""]
    for ad, satirlar in detaylar.items():
        rapor += [f"## {AYAR_ADLARI[ad]}", "", "| | Tür | Soru | Beklenen | Bulunan | Seçilen |", "|---|---|---|---|---|---|", *satirlar, ""]
    SONUC_DOSYASI.write_text("\n".join(rapor), encoding="utf-8")
    print(f"\nAyrıntılı sonuçlar: {SONUC_DOSYASI}")