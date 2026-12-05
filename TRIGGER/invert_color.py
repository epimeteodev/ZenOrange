import ctypes

_MAG_READY = False
_mag = ctypes.WinDLL("Magnification.dll")


class MAGCOLOREFFECT(ctypes.Structure):
    _fields_ = [("transform", (ctypes.c_float * 5) * 5)]


_mag.MagInitialize.restype = ctypes.c_bool
_mag.MagUninitialize.restype = ctypes.c_bool
_mag.MagSetFullscreenColorEffect.argtypes = [ctypes.POINTER(MAGCOLOREFFECT)]
_mag.MagSetFullscreenColorEffect.restype = ctypes.c_bool

# 5x5 color matrix: negate RGB, keep alpha
_INVERT = MAGCOLOREFFECT((
    (ctypes.c_float * 5)(-1, 0, 0, 0, 0),
    (ctypes.c_float * 5)(0, -1, 0, 0, 0),
    (ctypes.c_float * 5)(0, 0, -1, 0, 0),
    (ctypes.c_float * 5)(0, 0, 0, 1, 0),
    (ctypes.c_float * 5)(1, 1, 1, 0, 1),
))

# Identity matrix restores normal colors
_NORMAL = MAGCOLOREFFECT((
    (ctypes.c_float * 5)(1, 0, 0, 0, 0),
    (ctypes.c_float * 5)(0, 1, 0, 0, 0),
    (ctypes.c_float * 5)(0, 0, 1, 0, 0),
    (ctypes.c_float * 5)(0, 0, 0, 1, 0),
    (ctypes.c_float * 5)(0, 0, 0, 0, 1),
))


def invert_color(enabled: bool = True) -> None:
    """Invert the whole screen's colors (enabled=True) or restore them (enabled=False)."""
    global _MAG_READY
    if not _MAG_READY:
        if not _mag.MagInitialize():
            raise RuntimeError("MagInitialize failed")
        _MAG_READY = True

    effect = _INVERT if enabled else _NORMAL
    if not _mag.MagSetFullscreenColorEffect(ctypes.byref(effect)):
        raise RuntimeError("Could not apply the color effect")

    if not enabled:
        _mag.MagUninitialize()
        _MAG_READY = False


if __name__ == "__main__":
    invert_color(True)
    input("Colors inverted. Press Enter to restore normal colors...")
    invert_color(False)