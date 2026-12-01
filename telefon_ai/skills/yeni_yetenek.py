import os

ISIM = "yeni_yetenek"
ACIKLAMA = (
    "Kendine yeni yetenek ekler (kendini gelistirme). Dosyada ISIM, ACIKLAMA ve "
    'calistir(args) olmali. args: {"dosya": "ornek.py", "kod": "<python kodu>"}'
)

KLASOR = os.path.dirname(os.path.abspath(__file__))


def calistir(args):
    ad = os.path.basename(args["dosya"])
    if not ad.endswith(".py") or ad.startswith("_"):
        return "Gecersiz dosya adi."

    # Uygulama modu: kod bekleyene yazilir, kullanici ekranda onaylar
    if os.environ.get("WEB") == "1":
        bek = os.path.join(os.path.dirname(KLASOR), "bekleyen")
        os.makedirs(bek, exist_ok=True)
        with open(os.path.join(bek, ad), "w", encoding="utf-8") as f:
            f.write(args["kod"])
        return "Onay bekliyor. Kullanici ekranda Onayla'ya basmali."

    # Terminal modu
    print("\n===== YENI YETENEK ONERISI =====")
    print(args["kod"])
    print("================================")
    if input("Eklensin mi? (e/h): ").strip().lower() != "e":
        return "Kullanici reddetti."
    with open(os.path.join(KLASOR, ad), "w", encoding="utf-8") as f:
        f.write(args["kod"])
    return f"{ad} eklendi."
