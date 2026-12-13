"""
ADIM 5: Hibrit arama (anlam araması + kelime araması)

Anlam araması (embedding) farklı kelimelerle sorulan soruları iyi yakalar,
ama "try catch" gibi kısa teknik terimlerde zayıf kalabilir.
Kelime araması (BM25) ise tam kelime eşleşmesinde çok güçlüdür.
Bu adımda ikisini birlikte çalıştırıp sonuçlarını birleştiriyoruz.

Kullanım:
  python adim5_hibrit.py "try catch nedir"
"""

import json
import math
import re
import sys
from collections import Counter

import numpy as np

from adim2_arama import PARCA_DOSYASI, VEKTOR_DOSYASI, kosinus_benzerligi, vektore_cevir

KOK_UZUNLUGU = 5  # Türkçe için basit kök bulma: kelimenin ilk 5 harfi
RRF_K = 60        # Birleştirme formülündeki sabit (literatürde standart değer)

# Soru kalıplarında geçen ama konu hakkında bilgi taşımayan kelimeler ("stop words")
ETKISIZ_KELIMELER = {
    "ne", "nedir", "neden", "nasıl", "nerede", "hangi", "kaç", "mi", "mı", "mu", "mü",
    "ve", "ile", "veya", "bir", "bu", "şu", "da", "de", "ki", "için", "gibi", "olan",
    "işe", "yarar", "yapılır", "kullanılır", "arasındaki", "fark", "farkı", "nelerdir",
}


def kelimelere_ayir(metin: str) -> list[str]:
    """
    Metni küçük harfli kelimelere ve köklerine böler.

    Türkçe'de "gösterici", "göstericiler", "göstericinin" aynı kelimedir.
    Hepsinin ilk 5 harfi "göste" olduğu için kök üzerinden eşleşirler.
    Ama "streamreader" ve "streamwriter" ikisi de "strea" olur; aradaki farkı
    kaybetmemek için uzun kelimelerin tam halini de ayrıca ekliyoruz.
    """
    # Python'un lower() fonksiyonu Türkçe I/İ harflerini yanlış çevirir, önce elle düzeltiyoruz
    metin = metin.replace("I", "ı").replace("İ", "i").lower()
    sonuc = []
    for k in re.findall(r"\w+", metin):
        if len(k) < 2 or k in ETKISIZ_KELIMELER:
            continue
        sonuc.append(k[:KOK_UZUNLUGU])
        if len(k) > KOK_UZUNLUGU:
            sonuc.append(k)
    return sonuc


class BM25:
    """
    Klasik kelime arama algoritması. Bir parçanın puanı şunlara bağlıdır:
      - Sorudaki kelime parçada kaç kez geçiyor (çok geçerse puan artar, ama bir yere kadar)
      - Kelime ne kadar nadir (her parçada geçen "ve" gibi kelimeler neredeyse puan getirmez)
      - Parça ne kadar uzun (uzun parçalar sırf uzun oldukları için avantaj kazanmasın)
    """

    def __init__(self, metinler: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.belgeler = [kelimelere_ayir(m) for m in metinler]
        self.frekanslar = [Counter(belge) for belge in self.belgeler]
        self.ort_uzunluk = sum(len(b) for b in self.belgeler) / len(self.belgeler)

        # Her kelime kaç farklı parçada geçiyor?
        kac_parcada = Counter()
        for belge in self.belgeler:
            kac_parcada.update(set(belge))

        # IDF: nadir kelime = yüksek değer, yaygın kelime = düşük değer
        n = len(self.belgeler)
        self.idf = {k: math.log(1 + (n - say + 0.5) / (say + 0.5)) for k, say in kac_parcada.items()}

    def skorla(self, soru: str) -> np.ndarray:
        soru_kelimeleri = kelimelere_ayir(soru)
        skorlar = np.zeros(len(self.belgeler))
        for i, (frekans, belge) in enumerate(zip(self.frekanslar, self.belgeler)):
            uzunluk_cezasi = 1 - self.b + self.b * len(belge) / self.ort_uzunluk
            for kelime in soru_kelimeleri:
                f = frekans.get(kelime, 0)
                if f:
                    skorlar[i] += self.idf[kelime] * f * (self.k1 + 1) / (f + self.k1 * uzunluk_cezasi)
        return skorlar


def hibrit_ara(soru: str, k: int = 3) -> list[dict]:
    """
    Anlam ve kelime aramasını ayrı ayrı yapar, sonuçları RRF ile birleştirir.

    RRF (Reciprocal Rank Fusion): İki aramanın puanları farklı ölçeklerde olduğu için
    (biri 0-1 arası, diğeri 0-20 arası) puanları değil SIRALARI birleştiririz.
    Bir parça hangi listede kaçıncıysa 1/(60 + sıra) puan alır; iki listedeki puanlar toplanır.
    İki listede de üst sıralarda olan parça kazanır.
    """
    parcalar = json.loads(PARCA_DOSYASI.read_text(encoding="utf-8"))
    vektorler = np.load(VEKTOR_DOSYASI)

    anlam_skor = kosinus_benzerligi(vektorler, vektore_cevir([soru])[0])
    kelime_skor = BM25([p["metin"] for p in parcalar]).skorla(soru)

    rrf = np.zeros(len(parcalar))
    for sira, i in enumerate(np.argsort(-anlam_skor)):
        rrf[i] += 1 / (RRF_K + sira + 1)
    for sira, i in enumerate(np.argsort(-kelime_skor)):
        if kelime_skor[i] > 0:  # hiç kelime eşleşmeyen parçalar kelime listesinden puan almaz
            rrf[i] += 1 / (RRF_K + sira + 1)

    en_iyiler = np.argsort(-rrf)[:k]
    return [
        {**parcalar[i], "skor": float(anlam_skor[i]), "bm25": float(kelime_skor[i]), "rrf": float(rrf[i])}
        for i in en_iyiler
    ]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Kullanım: python adim5_hibrit.py "sorun"')
        sys.exit(1)

    soru = " ".join(sys.argv[1:])
    parcalar = json.loads(PARCA_DOSYASI.read_text(encoding="utf-8"))
    vektorler = np.load(VEKTOR_DOSYASI)
    anlam = kosinus_benzerligi(vektorler, vektore_cevir([soru])[0])
    kelime = BM25([p["metin"] for p in parcalar]).skorla(soru)

    print(f"Soru: {soru}")
    print(f"Soru kelimeleri (kök): {kelimelere_ayir(soru)}\n")

    print("SADECE ANLAM ARAMASI:")
    for i in np.argsort(-anlam)[:3]:
        print(f"  sayfa {parcalar[i]['sayfa']:>3}  anlam {anlam[i]:.2f}  | {parcalar[i]['metin'][:60]}")

    print("\nSADECE KELİME ARAMASI (BM25):")
    for i in np.argsort(-kelime)[:3]:
        print(f"  sayfa {parcalar[i]['sayfa']:>3}  bm25 {kelime[i]:5.2f}  | {parcalar[i]['metin'][:60]}")

    print("\nHİBRİT (ikisinin birleşimi):")
    for p in hibrit_ara(soru):
        print(f"  sayfa {p['sayfa']:>3}  anlam {p['skor']:.2f}  bm25 {p['bm25']:5.2f}  | {p['metin'][:60]}")