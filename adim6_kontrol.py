"""
ADIM 6: Kaynak kontrolü (sabit eşik yerine modele karar verdirmek)

Gözlem: Benzerlik skorları her PDF'te ve her soru tipinde farklı çıkıyor.
Sabit bir eşik (0.56 gibi) bir PDF'te doğru cevapları eler, diğerinde alakasızları içeri alır.

Çözüm: Arama her zaman en iyi parçaları getirsin. Cevap yazdırmadan önce modele
sadece tek bir soru soralım: "Bu kaynaklarda sorunun cevabı var mı? EVET / HAYIR"
Küçük modeller uzun cevap yazarken talimatı unutabiliyor, ama tek kelimelik
bir karar vermekte çok daha başarılılar.

Kullanım:
  python adim6_kontrol.py "try catch nedir"
"""

import re
import sys

import ollama

from adim3_cevap import SOHBET_MODELI, istem_olustur
from adim5_hibrit import hibrit_ara

KONTROL_TALIMATI = """Sana bir SORU ve bazı KAYNAKLAR verilecek.
Tek görevin şu: Kaynaklar bu soruyu cevaplamak için yeterli bilgi içeriyor mu?
Kendi bilgini kullanma, sadece kaynaklara bak.
Cevabın tek kelime olsun: EVET veya HAYIR."""


def kaynaklar_yeterli_mi(soru: str, parcalar: list[dict]) -> bool:
    cevap = ollama.chat(
        model=SOHBET_MODELI,
        messages=[
            {"role": "system", "content": KONTROL_TALIMATI},
            {"role": "user", "content": istem_olustur(soru, parcalar)},
        ],
        options={"temperature": 0, "num_predict": 5},  # en fazla birkaç kelime üretsin
    )
    return "EVET" in cevap["message"]["content"].upper()


# ---------------------------------------------------------------------------
# Gözlem 2: Birden fazla PDF yüklenince aramaya alakasız parçalar da karışıyor.
# "Kaynakların HEPSİ yeterli mi?" diye sorunca model, 5 kaynaktan 4'ü alakasız
# olduğu için HAYIR diyebiliyor; içlerinde doğru olan tek bir kaynak olsa bile.
#
# Çözüm: Modele "HANGİ kaynaklar işe yarıyor?" diye soruyoruz. Numaraları söylüyor,
# sadece o parçaları cevap yazdırmaya gönderiyoruz. Alakasızlar cevaptan önce elenmiş oluyor.
# ---------------------------------------------------------------------------

SECIM_TALIMATI = """Sana bir SORU ve numaralı KAYNAKLAR verilecek.
Görevin: Hangi kaynaklar bu soruyu cevaplamaya yardımcı olacak bilgi içeriyor?
Bir kaynağın konusu soruyla aynıysa (örneğin başlığı veya örneği sorunun konusunu anlatıyorsa) o kaynak yardımcıdır.
Kendi bilgini kullanma, sadece kaynaklara bak.
Cevap olarak SADECE yardımcı olan kaynakların numaralarını virgülle yaz, örneğin: 2,3
Hiçbiri yardımcı değilse sadece YOK yaz."""


def ilgili_parcalari_sec(soru: str, parcalar: list[dict], goster: bool = False) -> tuple[list[dict], list[dict]]:
    """Parçaları modele gösterir; (işe yarayanlar, elenenler) olarak ikiye ayırır.
    goster=True ise modelin ham cevabını ekrana yazar (hata ayıklamak için)."""
    cevap = ollama.chat(
        model=SOHBET_MODELI,
        messages=[
            {"role": "system", "content": SECIM_TALIMATI},
            {"role": "user", "content": istem_olustur(soru, parcalar)},
        ],
        options={"temperature": 0, "num_predict": 15},  # sadece birkaç numara yazsın
    )
    metin = cevap["message"]["content"]
    if goster:
        print(f"\nModelin ham cevabı: {metin!r}")
    # Cevaptaki sayıları bul, geçerli kaynak numarası olanları al ("2, 3" -> {2, 3})
    secilenler = {int(s) for s in re.findall(r"\d+", metin) if 1 <= int(s) <= len(parcalar)}
    ise_yarayan = [p for i, p in enumerate(parcalar, start=1) if i in secilenler]
    elenen = [p for i, p in enumerate(parcalar, start=1) if i not in secilenler]
    return ise_yarayan, elenen


def komsulari_ekle(secilenler: list[dict], en_fazla: int = 6) -> list[dict]:
    """
    Detaylı cevap için: seçilen her parçanın aynı sayfadaki diğer parçalarını ve
    bir sonraki sayfayı da ekler. Bir konunun anlatımı çoğu zaman birkaç slayta yayılır;
    model daha fazla malzemeyle daha kapsamlı anlatabilir.
    """
    from adim2_arama import kayitli_veriyi_oku  # sadece burada lazım

    _, tum_parcalar = kayitli_veriyi_oku()
    sonuc, gorulen = [], set()

    def ekle(p: dict) -> None:
        if p["id"] not in gorulen and len(sonuc) < en_fazla:
            gorulen.add(p["id"])
            sonuc.append(p)

    for s in secilenler:  # önce seçilenlerin kendisi (en önemli olanlar)
        ekle(s)
    for s in secilenler:  # sonra komşuları
        for p in tum_parcalar:
            if p["dosya"] == s["dosya"] and p["sayfa"] in (s["sayfa"], s["sayfa"] + 1):
                ekle({**p, "skor": s.get("skor", 0.0), "bm25": s.get("bm25", 0.0)})
    return sonuc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Kullanım: python adim6_kontrol.py "sorun"')
        sys.exit(1)

    soru = " ".join(sys.argv[1:])
    parcalar = hibrit_ara(soru, k=5)

    print(f"Soru: {soru}\n")
    for i, p in enumerate(parcalar, start=1):
        print(f"  [{i}] {p['dosya'][:12]} s.{p['sayfa']:<3} anlam {p['skor']:.2f}  bm25 {p['bm25']:5.2f}  | {p['metin'][:50]}")

    ise_yarayan, _ = ilgili_parcalari_sec(soru, parcalar, goster=True)
    if ise_yarayan:
        secilenler = [p["dosya"][:12] + " s." + str(p["sayfa"]) for p in ise_yarayan]
        print(f"\nModelin seçtikleri: {secilenler}")
    else:
        print("\nModelin kararı: hiçbiri işe yaramıyor, notlarda yok")