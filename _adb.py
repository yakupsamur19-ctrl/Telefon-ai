import subprocess


def adb(*komut, zaman=30):
    """Kablosuz ADB ile telefonda komut calistirir (adb connect yapilmis olmali)."""
    r = subprocess.run(["adb", "shell", *komut], capture_output=True, text=True, timeout=zaman)
    return (r.stdout + r.stderr).strip()
