from _adb import adb
import re

ISIM = "ekran_oku"
ACIKLAMA = "Ekrandaki yazilari ve butonlari (koordinatlariyla) listeler. args: {}"


def calistir(args):
    adb("uiautomator", "dump", "/sdcard/ui.xml")
    xml = adb("cat", "/sdcard/ui.xml")
    satirlar = []
    for m in re.finditer(r'text="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        yazi, x1, y1, x2, y2 = m.groups()
        if yazi.strip():
            satirlar.append(f"{yazi} @ ({(int(x1)+int(x2))//2},{(int(y1)+int(y2))//2})")
    return "\n".join(satirlar[:60]) or "Ekranda yazi bulunamadi."
