from _adb import adb

ISIM = "tikla"
ACIKLAMA = 'Ekranda bir noktaya dokunur. args: {"x": 540, "y": 1200}'


def calistir(args):
    adb("input", "tap", str(int(args["x"])), str(int(args["y"])))
    return "tiklandi"
