#!/usr/bin/env python3
"""Capture d'écran en PNG + retour du blob base64, bibliothèque standard uniquement.

Lancement identique à avant :
    python capture_ecran.py [fichier.png]
ou en import :
    from capture_ecran import run
    blob = run(tempfile="capture.png")
"""
import base64
import shutil
import struct
import subprocess
import sys
import zlib
from datetime import datetime
from pathlib import Path


def image_to_base64(image_path):
    with open(image_path, "rb") as image:
        return base64.b64encode(image.read()).decode("utf-8")


def ecrire_png(chemin, largeur, hauteur, bgra):
    """Écrit des pixels BGRA (haut vers bas) dans un PNG RGB."""
    rgb = bytearray(largeur * hauteur * 3)
    rgb[0::3] = bgra[2::4]
    rgb[1::3] = bgra[1::4]
    rgb[2::3] = bgra[0::4]

    pas = largeur * 3
    lignes = b"".join(b"\x00" + rgb[y * pas:(y + 1) * pas] for y in range(hauteur))

    def bloc(nom, data):
        return (struct.pack(">I", len(data)) + nom + data
                + struct.pack(">I", zlib.crc32(nom + data)))

    entete = struct.pack(">IIBBBBB", largeur, hauteur, 8, 2, 0, 0, 0)
    Path(chemin).write_bytes(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", entete)
                             + bloc(b"IDAT", zlib.compress(lignes, 6))
                             + bloc(b"IEND", b""))


def capture_windows(fichier):
    """Capture tous les écrans via l'API Win32 (GDI), sans dépendance externe."""
    import ctypes
    from ctypes import wintypes as w

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

    def declarer(fonction, retour, *args):
        fonction.restype, fonction.argtypes = retour, args

    declarer(user32.GetDC, w.HDC, w.HWND)
    declarer(user32.ReleaseDC, ctypes.c_int, w.HWND, w.HDC)
    declarer(gdi32.CreateCompatibleDC, w.HDC, w.HDC)
    declarer(gdi32.CreateCompatibleBitmap, w.HBITMAP, w.HDC, ctypes.c_int, ctypes.c_int)
    declarer(gdi32.SelectObject, w.HGDIOBJ, w.HDC, w.HGDIOBJ)
    declarer(gdi32.BitBlt, w.BOOL, w.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int,
             ctypes.c_int, w.HDC, ctypes.c_int, ctypes.c_int, w.DWORD)
    declarer(gdi32.GetDIBits, ctypes.c_int, w.HDC, w.HBITMAP, w.UINT, w.UINT,
             ctypes.c_void_p, ctypes.c_void_p, w.UINT)
    declarer(gdi32.DeleteObject, w.BOOL, w.HGDIOBJ)
    declarer(gdi32.DeleteDC, w.BOOL, w.HDC)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", w.DWORD), ("biWidth", w.LONG), ("biHeight", w.LONG),
            ("biPlanes", w.WORD), ("biBitCount", w.WORD),
            ("biCompression", w.DWORD), ("biSizeImage", w.DWORD),
            ("biXPelsPerMeter", w.LONG), ("biYPelsPerMeter", w.LONG),
            ("biClrUsed", w.DWORD), ("biClrImportant", w.DWORD),
        ]

    user32.SetProcessDPIAware()

    x, y = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    largeur, hauteur = user32.GetSystemMetrics(78), user32.GetSystemMetrics(79)

    ecran = user32.GetDC(None)
    memoire = gdi32.CreateCompatibleDC(ecran)
    bitmap = gdi32.CreateCompatibleBitmap(ecran, largeur, hauteur)
    try:
        ancien = gdi32.SelectObject(memoire, bitmap)
        ok = gdi32.BitBlt(memoire, 0, 0, largeur, hauteur, ecran, x, y,
                          0x00CC0020 | 0x40000000)
        gdi32.SelectObject(memoire, ancien)
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())

        info = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER),
                                largeur, -hauteur, 1, 32, 0)
        tampon = ctypes.create_string_buffer(largeur * hauteur * 4)
        if gdi32.GetDIBits(ecran, bitmap, 0, hauteur, tampon,
                           ctypes.byref(info), 0) != hauteur:
            raise RuntimeError("GetDIBits a échoué")
    finally:
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(memoire)
        user32.ReleaseDC(None, ecran)

    ecrire_png(fichier, largeur, hauteur, tampon.raw)


def capture_macos(fichier):
    subprocess.run(["screencapture", "-x", str(fichier)], check=True)


def capture_linux(fichier):
    commandes = [
        ["grim", str(fichier)],
        ["gnome-screenshot", "-f", str(fichier)],
        ["spectacle", "-b", "-n", "-o", str(fichier)],
        ["scrot", "-o", str(fichier)],
        ["import", "-window", "root", str(fichier)],
    ]
    for commande in commandes:
        if shutil.which(commande[0]):
            resultat = subprocess.run(commande)
            if resultat.returncode == 0 and Path(fichier).exists():
                return
    raise RuntimeError("Aucun outil fonctionnel (grim, gnome-screenshot, "
                       "spectacle, scrot ou ImageMagick)")


def capture_ecran(filename):
    if sys.platform == "win32":
        capture_windows(filename)
    elif sys.platform == "darwin":
        capture_macos(filename)
    else:
        capture_linux(filename)


def run(**args):
    filename = args.get("tempfile") or f"capture_{datetime.now():%Y%m%d_%H%M%S}.png"
    capture_ecran(filename)
    return image_to_base64(filename)

