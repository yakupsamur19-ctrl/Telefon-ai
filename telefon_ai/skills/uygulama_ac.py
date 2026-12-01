from _adb import adb

ISIM = "uygulama_ac"
ACIKLAMA = 'Paket adiyla uygulama acar. args: {"paket": "com.whatsapp"}'


def calistir(args):
    adb("monkey", "-p", args["paket"], "-c", "android.intent.category.LAUNCHER", "1")
    return "acildi"
