"""
ADIM 8: Doküman özeti (map-reduce)

Sorun: RAG soru cevaplamak için yapıldı; sadece soruya en yakın birkaç parçaya bakıyor.
"Özet çıkar" dediğimizde 93 sayfanın değil, rastgele 3 parçanın özetini çıkarıyordu.

Çözüm (map-reduce):
  1. MAP:    PDF'i birkaç sayfalık bölümlere ayır, her bölümü ayrı ayrı özetlet
  2. REDUCE: Bölüm özetlerini birleştirip tek bir ders özeti yazdır
  3. Sonucu diske kaydet; aynı PDF için bir daha model çalıştırma

Kullanım:
  python adim8_ozet.py "pdfler/notlar.pdf"
"""

import sys
from pathlib import Path
from typing import Callable

import ollama

from adim1_parcalama import pdf_oku
from adim2_arama import VERI_KLASORU
from adim3_cevap import SOHBET_MODELI

OZET_KLASORU = VERI_KLASORU / "ozetler"
BOLUM_BOYU = 6000      # bir bölümdeki en fazla karakter (birkaç slayt)
BAGLAM_UZUNLUGU = 8192  # modelin tek seferde okuyabileceği token sayısı (varsayılan daha küçük olabilir)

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


def ozet_dosyasi(dosya_adi: str) -> Path:
    return OZET_KLASORU / f"{Path(dosya_adi).stem}.md"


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


def ozet_cikar(pdf_yolu: str, ilerleme: Callable[[int, int, str], None] | None = None) -> str:
    """
    PDF'in özetini döner. Daha önce çıkarıldıysa diskten okur.
    ilerleme(adim, toplam, mesaj): arayüzde ilerleme çubuğu göstermek için (isteğe bağlı).
    """
    hedef = ozet_dosyasi(pdf_yolu)
    if hedef.exists():
        return hedef.read_text(encoding="utf-8")

    bolumler = bolumlere_ayir(pdf_oku(pdf_yolu))
    toplam = len(bolumler) + 1  # +1 birleştirme adımı için

    # MAP: her bölümü ayrı özetle
    bolum_ozetleri = []
    for i, b in enumerate(bolumler, start=1):
        if ilerleme:
            ilerleme(i, toplam, f"Bölüm {i}/{len(bolumler)} özetleniyor (s. {b['ilk']}-{b['son']})")
        ozet = modele_sor(BOLUM_TALIMATI, f"Sayfa {b['ilk']}-{b['son']}:\n\n{b['metin']}")
        bolum_ozetleri.append(f"Sayfa {b['ilk']}-{b['son']}:\n{ozet}")

    # REDUCE: bölüm özetlerini birleştir
    if ilerleme:
        ilerleme(toplam, toplam, "Bölüm özetleri birleştiriliyor")
    genel = modele_sor(BIRLESTIRME_TALIMATI, "\n\n".join(bolum_ozetleri))

    OZET_KLASORU.mkdir(parents=True, exist_ok=True)
    hedef.write_text(genel, encoding="utf-8")
    return genel


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Kullanım: python adim8_ozet.py "pdfler/notlar.pdf"')
        sys.exit(1)

    def yazdir(adim: int, toplam: int, mesaj: str) -> None:
        print(f"[{adim}/{toplam}] {mesaj}")

    print(ozet_cikar(sys.argv[1], ilerleme=yazdir))