import json, os, re, sys, importlib.util, urllib.request

KLASOR = os.path.dirname(os.path.abspath(__file__))
SKILLS_DIR = os.path.join(KLASOR, "skills")
sys.path.insert(0, SKILLS_DIR)
LLM_URL = "http://127.0.0.1:8080/v1/chat/completions"  # llama.cpp sunucusu


def yetenekleri_yukle():
    y = {}
    for dosya in sorted(os.listdir(SKILLS_DIR)):
        if dosya.endswith(".py") and not dosya.startswith("_"):
            yol = os.path.join(SKILLS_DIR, dosya)
            spec = importlib.util.spec_from_file_location(dosya[:-3], yol)
            m = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(m)
                y[m.ISIM] = m
            except Exception as e:
                print(f"[uyari] {dosya} yuklenemedi: {e}")
    return y


def llm(mesajlar):
    veri = json.dumps({"messages": mesajlar, "temperature": 0.2}).encode()
    istek = urllib.request.Request(LLM_URL, veri, {"Content-Type": "application/json"})
    with urllib.request.urlopen(istek, timeout=600) as r:
        metin = json.loads(r.read())["choices"][0]["message"]["content"]
    # Qwen3 "dusunme" bolumunu at
    return re.sub(r"<think>.*?</think>", "", metin, flags=re.DOTALL).strip()


def json_ayikla(metin):
    a, b = metin.find("{"), metin.rfind("}")
    if a == -1 or b == -1:
        return {"cevap": metin}
    try:
        return json.loads(metin[a:b + 1])
    except Exception:
        return {"cevap": metin}


def sistem_mesaji(yetenekler):
    liste = "\n".join(f'- {m.ISIM}: {m.ACIKLAMA}' for m in yetenekler.values())
    return (
        "Sen telefonun sahibine yardim eden yerel bir asistansin. Turkce konus.\n"
        "Telefonu su yeteneklerle kontrol edebilirsin:\n" + liste + "\n\n"
        "Sadece JSON dondur. Ya yetenek kullan: "
        '{"yetenek": "isim", "args": {...}} '
        'ya da cevap ver: {"cevap": "metin"}.\n'
        "Gorev bitince mutlaka {\"cevap\": \"...\"} ile bitir. /no_think"
    )


def istek_isle(soz, gecmis):
    """Bir kullanici istegini isler. (cevap, adimlar) dondurur."""
    yetenekler = yetenekleri_yukle()
    gecmis.append({"role": "user", "content": soz})
    adimlar = []
    cevap = "(Cevap alinamadi)"
    for _ in range(8):  # bir istek icin en fazla 8 adim
        mesajlar = [{"role": "system", "content": sistem_mesaji(yetenekler)}] + gecmis
        ham = llm(mesajlar)
        gecmis.append({"role": "assistant", "content": ham})
        karar = json_ayikla(ham)
        if "cevap" in karar:
            cevap = str(karar["cevap"])
            break
        ad = karar.get("yetenek")
        if ad not in yetenekler:
            gecmis.append({"role": "user", "content": f"Hata: '{ad}' diye yetenek yok."})
            continue
        try:
            sonuc = yetenekler[ad].calistir(karar.get("args", {}))
        except Exception as e:
            sonuc = f"Hata: {e}"
        adimlar.append(f"{ad}: {str(sonuc)[:200]}")
        yetenekler = yetenekleri_yukle()  # yeni yetenek eklendiyse hemen gor
        gecmis.append({"role": "user", "content": f"Sonuc: {sonuc}"})
    gecmis[:] = gecmis[-30:]
    return cevap, adimlar


def main():
    gecmis = []
    print("Hazir. Cikmak icin 'cik' yaz.")
    while True:
        soz = input("\nSen: ").strip()
        if soz.lower() in ("cik", "exit"):
            break
        cevap, adimlar = istek_isle(soz, gecmis)
        for a in adimlar:
            print(f"[{a}]")
        print("AI:", cevap)


if __name__ == "__main__":
    main()
