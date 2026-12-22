"""
ADIM 8: Doküman özeti (map-reduce)

Sorun: RAG soru cevaplamak için yapıldı; sadece soruya en yakın birkaç parçaya bakıyor.
"Özet çıkar" dediğimizde 93 sayfanın değil, rastgele 3 parçanın özetini çıkarıyordu.

Çözüm (map-reduce):
  1. MAP:    PDF'i birkaç sayfalık bölümlere ayır, her bölümü ayrı ayrı özetlet
  2. REDUCE: Bölüm özetlerini birleştirip tek bir ders özeti yazdır
  3. Sonucu diske kaydet; aynı PDF için bir daha model çalıştırma

Kullanım:
  python adim8_ozet.py "pdfler/notlar.pdf"              (kısa özet)
  python adim8_ozet.py "pdfler/notlar.pdf" --detayli    (bölüm bölüm detaylı özet)
"""

import sys
from pathlib import Path
from typing import Callable

import ollama

from adim1_parcalama import pdf_oku
from adim2_arama import VERI_KLASORU
from adim3_cevap import SOHBET_MODELI

OZET_KLASORU = VERI_KLASORU / "ozetler"
BOLUM_BOYU = 3500      # bir bölümdeki en fazla karakter (birkaç slayt)
# Modelin tek seferde okuyabileceği token sayısı. Soru-cevaptaki ayarla AYNI olmalı:
# farklı olursa Ollama modeli kapatıp baştan yükler, ayrıca uzun bağlam ekran kartına
# daha az sığar ve her şey yavaşlar. 3500 karakter ≈ 1200 token; özetle birlikte rahat sığar.
BAGLAM_UZUNLUGU = 4096

BOLUM_TALIMATI = """Sana bir ders notunun bir bölümü verilecek (sayfa aralığı belirtilmiş).
Bu bölümde anlatılan konuları 3-6 madde halinde Türkçe özetle.
Her madde kısa olsun: konunun adı ve ne işe yaradığı.
Sadece metinde olanları yaz, kendi bilgini ekleme. Kod örneklerini tekrar yazma."""

BIRLESTIRME_TALIMATI = """Sana bir ders notunun bölüm bölüm çıkarılmış özetleri verilecek.
Bunlardan dersin genel özetini çıkar:
- En başa dersin konusunu anlatan 1-2 cümle yaz.
- Sonra her ana konu için bir başlık (### ile) ve altına 1-3 cümlelik açıklama yaz.
- Başlıkların yanına parantez içinde sayfa aralığını ekle, örneğin (s. 2-13).
- Aynı konu birden fazla bölümde geçiyorsa tek başlıkta birleştir.
Sadece özetlerde olanları yaz, kendi bilgini ekleme. Türkçe yaz."""

# ---- Detaylı özet ----
# Kısa özette bölüm özetleri birleştirilirken konu başına 1-3 cümleye iniliyor ve detaylar kayboluyor.
# Detaylı özette bölüm özetleri olduğu gibi korunuyor; birleştirme adımı sadece kısa bir genel bakış yazıyor.

DETAYLI_BOLUM_TALIMATI = """Sana bir ders notunun bir bölümü verilecek (sayfa aralığı belirtilmiş).
Bu bölümü bir öğrencinin sınava çalışırken okuyacağı şekilde detaylı özetle:
- Her konu için ### ile bir başlık yaz.
- Altına konunun ne olduğunu ve ne işe yaradığını 2-4 cümleyle açıkla.
- Önemli komutları, metotları, anahtar kelimeleri ve kuralları madde madde listele.
- Kod örneği varsa kodu tekrar yazma; örneğin neyi gösterdiğini bir cümleyle anlat.
Sadece metinde olanları yaz, kendi bilgini ekleme. Türkçe yaz."""

GENEL_BAKIS_TALIMATI = """Sana bir ders notunun bölümlerinde işlenen konuların başlıkları verilecek.
Dersin genel bir tanıtımını yaz: 3-5 cümleyle bu derste hangi ana konuların işlendiğini anlat.
Başlık kullanma, madde kullanma. Sadece özetlerde olanları yaz. Türkçe yaz."""


def ozet_dosyasi(dosya_adi: str, detayli: bool = False) -> Path:
    ek = "_detayli" if detayli else ""
    return OZET_KLASORU / f"{Path(dosya_adi).stem}{ek}.md"


def ozetleri_sil(dosya_adi: str) -> None:
    """PDF değiştiğinde ya da kaldırıldığında iki özet türünü de siler."""
    for detayli in (False, True):
        ozet_dosyasi(dosya_adi, detayli).unlink(missing_ok=True)


def bolumlere_ayir(sayfalar: list[dict]) -> list[dict]:
    """Ardışık sayfaları, toplam uzunluğu BOLUM_BOYU'nu geçmeyecek şekilde gruplar."""
    bolumler, mevcut = [], []
    for sayfa in sayfalar:
        uzunluk = sum(len(s["metin"]) for s in mevcut)
        if mevcut and uzunluk + len(sayfa["metin"]) > BOLUM_BOYU:
            bolumler.append(mevcut)
            mevcut = []
        mevcut.append(sayfa)
    if mevcut:
        bolumler.append(mevcut)

    return [
        {
            "ilk": b[0]["sayfa"],
            "son": b[-1]["sayfa"],
            "metin": "\n\n".join(f"[Sayfa {s['sayfa']}] {s['metin']}" for s in b)[:BOLUM_BOYU + 500],
        }
        for b in bolumler
    ]


def modele_sor(talimat: str, metin: str) -> str:
    cevap = ollama.chat(
        model=SOHBET_MODELI,
        messages=[{"role": "system", "content": talimat}, {"role": "user", "content": metin}],
        options={"temperature": 0, "num_ctx": BAGLAM_UZUNLUGU},
    )
    return cevap["message"]["content"].strip()


def ozet_cikar(pdf_yolu: str, ilerleme: Callable[[int, int, str], None] | None = None,
               detayli: bool = False) -> str:
    """
    PDF'in özetini döner. Daha önce çıkarıldıysa diskten okur.
    detayli=True: bölüm bölüm uzun özet + kısa genel bakış.
    ilerleme(adim, toplam, mesaj): arayüzde ilerleme çubuğu göstermek için (isteğe bağlı).
    """
    hedef = ozet_dosyasi(pdf_yolu, detayli)
    if hedef.exists():
        return hedef.read_text(encoding="utf-8")

    bolumler = bolumlere_ayir(pdf_oku(pdf_yolu))
    toplam = len(bolumler) + 1  # +1 birleştirme adımı için
    talimat = DETAYLI_BOLUM_TALIMATI if detayli else BOLUM_TALIMATI

    # MAP: her bölümü ayrı özetle
    bolum_ozetleri = []
    for i, b in enumerate(bolumler, start=1):
        if ilerleme:
            ilerleme(i, toplam, f"Bölüm {i}/{len(bolumler)} özetleniyor (s. {b['ilk']}-{b['son']})")
        ozet = modele_sor(talimat, f"Sayfa {b['ilk']}-{b['son']}:\n\n{b['metin']}")
        bolum_ozetleri.append({"ilk": b["ilk"], "son": b["son"], "ozet": ozet})

    hepsi = "\n\n".join(f"Sayfa {o['ilk']}-{o['son']}:\n{o['ozet']}" for o in bolum_ozetleri)

    # REDUCE
    if ilerleme:
        ilerleme(toplam, toplam, "Bölüm özetleri birleştiriliyor")
    if detayli:
        # Bölüm özetlerini kısaltmadan koru, en başa sadece genel bir giriş ekle
        # Genel bakış için bölüm özetlerinin tamamı bağlama sığmayabilir; sadece başlıkları veriyoruz
        basliklar = "\n".join(
            f"Sayfa {o['ilk']}-{o['son']}: "
            + ", ".join(satir.lstrip("# ").strip() for satir in o["ozet"].splitlines() if satir.startswith("#"))
            for o in bolum_ozetleri
        )
        giris = modele_sor(GENEL_BAKIS_TALIMATI, basliklar)
        bolumler_md = "\n\n".join(
            f"## Sayfa {o['ilk']}-{o['son']}\n\n{o['ozet']}" for o in bolum_ozetleri
        )
        sonuc = f"{giris}\n\n{bolumler_md}"
    else:
        sonuc = modele_sor(BIRLESTIRME_TALIMATI, hepsi)

    OZET_KLASORU.mkdir(parents=True, exist_ok=True)
    hedef.write_text(sonuc, encoding="utf-8")
    return sonuc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Kullanım: python adim8_ozet.py "pdfler/notlar.pdf" [--detayli]')
        sys.exit(1)

    def yazdir(adim: int, toplam: int, mesaj: str) -> None:
        print(f"[{adim}/{toplam}] {mesaj}")

    print(ozet_cikar(sys.argv[1], ilerleme=yazdir, detayli="--detayli" in sys.argv))