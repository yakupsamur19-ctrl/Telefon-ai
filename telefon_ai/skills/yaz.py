from _adb import adb

ISIM = "yaz"
ACIKLAMA = 'Secili metin kutusuna yazi yazar (ASCII). args: {"metin": "merhaba"}'


def calistir(args):
    metin = str(args["metin"]).replace(" ", "%s")
    adb("input", "text", metin)
    return "yazildi"
