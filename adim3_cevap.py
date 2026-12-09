"""
ADIM 3: Cevap üretme (RAG'ın "G" kısmı)

Bu adımda:
  1. Adım 2'deki arama ile soruya en yakın parçaları buluyoruz
  2. Parçaları numaralandırıp soruyla birlikte qwen2.5'e veriyoruz
  3. Model sadece bu parçalara dayanarak, kaynak numarası vererek cevap yazıyor

Kullanım:
  python adim3_cevap.py "unsafe kod nedir"
  python adim3_cevap.py              (soru-cevap modu, çıkmak için 'q')
"""

import sys

import ollama

from adim2_arama import ara

SOHBET_MODELI = "qwen2.5:7b"
PARCA_SAYISI = 3
BENZERLIK_ESIGI = 0.56   # bunun altındaki parçalar alakasız sayılır

SISTEM_TALIMATI = """Sen bir ders asistanısın. Sadece sana verilen KAYNAKLAR'a dayanarak Türkçe cevap ver.
Kurallar:
- Kaynaklardan bazıları soruyla ilgisiz olabilir; onları görmezden gel.
- Kullandığın her bilginin sonuna kaynak numarasını köşeli parantezle yaz, örneğin [1] veya [2].
- Kaynaklarda cevap yoksa, uydurma; "Bu soru notlarda geçmiyor." de.
- Kısa ve net cevap ver."""


def istem_olustur(soru: str, parcalar: list[dict]) -> str:
    """Parçaları numaralandırıp soruyla birlikte modele gidecek metni hazırlar."""
    kaynaklar = "\n\n".join(
        f"[{i}] ({p['dosya']}, sayfa {p['sayfa']})\n{p['metin']}"
        for i, p in enumerate(parcalar, start=1)
    )
    return f"KAYNAKLAR:\n{kaynaklar}\n\nSORU: {soru}"


def cevapla(soru: str) -> None:
    parcalar = [p for p in ara(soru, k=PARCA_SAYISI) if p["skor"] >= BENZERLIK_ESIGI]

    if not parcalar:
        print("\nCEVAP:\nBu soru notlarda geçmiyor.")
        return
    parcalar = ara(soru, k=PARCA_SAYISI)

    akis = ollama.chat(
        model=SOHBET_MODELI,
        messages=[
            {"role": "system", "content": SISTEM_TALIMATI},
            {"role": "user", "content": istem_olustur(soru, parcalar)},
        ],
        stream=True,  # cevabı kelime kelime yazdır, hepsinin bitmesini bekleme
    )

    print("\nCEVAP:")
    for parca in akis:
        print(parca["message"]["content"], end="", flush=True)

    print("\n\nKAYNAKLAR:")
    for i, p in enumerate(parcalar, start=1):
        print(f"  [{i}] {p['dosya']}, sayfa {p['sayfa']} (benzerlik {p['skor']:.2f})")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cevapla(" ".join(sys.argv[1:]))
    else:
        print("Ders asistanı hazır. Çıkmak için 'q' yaz.")
        while True:
            soru = input("\nSoru: ").strip()
            if soru.lower() == "q":
                break
            if soru:
                cevapla(soru)