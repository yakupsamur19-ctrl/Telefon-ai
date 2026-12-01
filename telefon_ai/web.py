"""Uygulamanin konustugu yerel sunucu (sadece bu telefondan erisilir)."""
import hmac, json, os, secrets, shutil, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ["WEB"] = "1"
import main

PORT = 8000
BEKLEYEN = os.path.join(main.KLASOR, "bekleyen")
os.makedirs(BEKLEYEN, exist_ok=True)

# Baglanti kodu: uygulama bu kodu bilmeden istek yapamaz
KOD_DOSYASI = os.path.join(main.KLASOR, "anahtar.txt")
if os.path.exists(KOD_DOSYASI):
    ANAHTAR = open(KOD_DOSYASI).read().strip()
else:
    ANAHTAR = secrets.token_hex(3)
    with open(KOD_DOSYASI, "w") as f:
        f.write(ANAHTAR)

GECMIS = []
KILIT = threading.Lock()


def bekleyenleri_oku():
    sonuc = []
    for ad in sorted(os.listdir(BEKLEYEN)):
        if ad.endswith(".py"):
            with open(os.path.join(BEKLEYEN, ad), encoding="utf-8") as f:
                sonuc.append({"dosya": ad, "kod": f.read()})
    return sonuc


def guvenli_ad(ad):
    ad = os.path.basename(str(ad))
    if not ad.endswith(".py") or ad.startswith("_"):
        return None
    return ad


class Isleyici(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, veri, kod=200):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        if self.path == "/ping":
            self._json({"ok": True})
        else:
            self._json({"hata": "yok"}, 404)

    def do_POST(self):
        if not hmac.compare_digest(self.headers.get("X-Anahtar", ""), ANAHTAR):
            self._json({"hata": "kod yanlis"}, 403)
            return
        n = int(self.headers.get("Content-Length", 0))
        try:
            veri = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            veri = {}

        if self.path == "/sor":
            with KILIT:
                try:
                    cevap, adimlar = main.istek_isle(str(veri.get("mesaj", "")), GECMIS)
                except Exception as e:
                    cevap, adimlar = f"Model sunucusuna ulasilamadi ({e}). Termux'ta llama-server calisiyor mu?", []
            self._json({"cevap": cevap, "adimlar": adimlar, "bekleyen": bekleyenleri_oku()})
        elif self.path in ("/onayla", "/reddet"):
            ad = guvenli_ad(veri.get("dosya", ""))
            kaynak = os.path.join(BEKLEYEN, ad) if ad else None
            if kaynak and os.path.exists(kaynak):
                if self.path == "/onayla":
                    shutil.move(kaynak, os.path.join(main.SKILLS_DIR, ad))
                else:
                    os.remove(kaynak)
            self._json({"ok": True})
        elif self.path == "/yeni":
            GECMIS.clear()
            self._json({"ok": True})
        else:
            self._json({"hata": "yok"}, 404)


if __name__ == "__main__":
    print("=" * 36)
    print(f"  Uygulamaya girilecek kod: {ANAHTAR}")
    print("=" * 36)
    ThreadingHTTPServer(("127.0.0.1", PORT), Isleyici).serve_forever()
