# Bitmap Functions
# https://learn.microsoft.com/en-us/windows/win32/gdi/bitmap-functions

from ctypes import *
from ctypes.wintypes import *

#from winapp.window import *
from winapp.dlls import gdi32, user32
from winapp.const import *

# https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmap
class BITMAP(Structure):
    _fields_ = [
        ("bmType", LONG),
        ("bmWidth", LONG),
        ("bmHeight", LONG),
        ("bmWidthBytes", LONG),
        ("bmPlanes", WORD),
        ("bmBitsPixel", WORD),
        ("bmBits", LPVOID),
    ]

# https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmapinfoheader
class BITMAPINFOHEADER(Structure):
    def __init__(self):
        self.biSize = sizeof(self)
    _fields_ = [
        ("biSize", DWORD),
        ("biWidth", LONG),
        ("biHeight", LONG),
        ("biPlanes", WORD),
        ("biBitCount", WORD),
        ("biCompression", DWORD),
        ("biSizeImage", DWORD),
        ("biXPelsPerMeter", LONG),
        ("biYPelsPerMeter", LONG),
        ("biClrUsed", DWORD),
        ("biClrImportant", DWORD)
    ]

# https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmapinfo
class BITMAPINFO(Structure):
    def __init__(self):
        self.bmiHeader.biSize = sizeof(BITMAPINFOHEADER)
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
    ]

# custom
class BMPHEADER(Structure):
    _pack_ = 2
    _fields_ = [
        ('magic', SHORT),
        ('size', DWORD),
        ('reserved', DWORD),
        ('offset', DWORD),
    ]
    def __init__(self, *args, **kwargs):
        super(BMPHEADER, self).__init__(*args, **kwargs)
        self.magic = 0x4D42  # BM
        self.offset = sizeof(self) + sizeof(BITMAPINFOHEADER)

# https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-iconinfo
class ICONINFO(Structure):
    _fields_ = [
        ("fIcon", BOOL),
        ("xHotspot", DWORD),
        ("yHotspot", DWORD),
        ("hbmMask", HBITMAP),
        ("hbmColor", HBITMAP)
    ]

# https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-rgbquad
class RGBQUAD(Structure):
    _fields_ = [
        ("rgbBlue", BYTE),
        ("rgbGreen", BYTE),
        ("rgbRed", BYTE),
        ("rgbReserved", BYTE),
    ]

class SHFILEINFOW(Structure):
    _fields_ = [
        ("hIcon",         HICON),
        ("iIcon",         INT),
        ("dwAttributes",  DWORD),
        ("szDisplayName", WCHAR * MAX_PATH),
        ("szTypeName",    WCHAR * 80),
    ]

msimg32 = windll.Msimg32

class BLENDFUNCTION(Structure):
    _fields_ = [
        ("BlendOp", BYTE),
        ("BlendFlags", BYTE),
        ("SourceConstantAlpha", BYTE),
        ("AlphaFormat", BYTE),
    ]

msimg32.AlphaBlend.argtypes = (
    HDC, INT, INT, INT, INT,
    HDC, INT, INT, INT, INT,
    BLENDFUNCTION
)

########################################
# For HBITMAPS used in menus, Windows needs hidden pixels (alpha = 0)
# to be black, otherwise the menu icons have strange artifacts. Achieving
# this with plain GDI is astonishingly complicate...
########################################
def hbitmap_fix_alpha(h_bitmap: int, w: int = 16, h: int = 16):

    hdc = user32.GetDC(None)

    h_bitmap_copy = user32.CopyImage(h_bitmap, IMAGE_BITMAP, w, h, LR_CREATEDIBSECTION)

    hdc_a = gdi32.CreateCompatibleDC(hdc)
    gdi32.SelectObject(hdc_a, h_bitmap_copy)

    hdc_b = gdi32.CreateCompatibleDC(hdc)
    h_bitmap_tmp = gdi32.CreateCompatibleBitmap(hdc_a, w, h)
    gdi32.SelectObject(hdc_b, h_bitmap_tmp)

    bi = BITMAPINFO()
    bi.bmiHeader.biWidth       = 1
    bi.bmiHeader.biHeight      = 1
    bi.bmiHeader.biPlanes      = 1
    bi.bmiHeader.biBitCount    = 32
    bi.bmiHeader.biCompression = BI_RGB

    ok = gdi32.StretchDIBits(
        hdc_a, 0, 0, w, h,
        0, 0, 1, 1,
        byref(RGBQUAD(0x00, 0x00, 0x00, 0xFF)),
        byref(bi),
        DIB_RGB_COLORS, SRCAND
    )

    # h_bitmap_copy (hdc_a) is now all black and has original alpha channel

    h_bitmap_alpha_only = user32.CopyImage(h_bitmap_copy, IMAGE_BITMAP, w, h, LR_CREATEDIBSECTION)

    gdi32.BitBlt(
        hdc_b, 0, 0, w, h,
        hdc_a, 0, 0,
        NOTSRCCOPY,
    )
    gdi32.StretchDIBits(
        hdc_b, 0, 0, w, h,
        0, 0, 1, 1,
        byref(RGBQUAD(0x00, 0x00, 0x00, 0xFF)),
        byref(bi),
        DIB_RGB_COLORS, SRCAND
    )

    # h_bitmap_tmp (hdc_b) is now all black and has inverted alpha channel

    gdi32.SelectObject(hdc_a, h_bitmap)

    ok = msimg32.AlphaBlend(
        hdc_a, 0, 0, w, h,
        hdc_b, 0, 0, w, h,
        BLENDFUNCTION(AC_SRC_OVER, 0, 255, AC_SRC_ALPHA)
    )

    # h_bitmap (hdc_a) is now a bitmap with all hidden pixels (alpha=0) being black, but with
    # wrong alpha channel, so restore the original alpha channel.

    gdi32.StretchDIBits(
        hdc_a, 0, 0, w, h,
        0, 0, 1, 1,
        byref(RGBQUAD(0xFF, 0xFF, 0xFF, 0x00)),
        byref(bi),
        DIB_RGB_COLORS, SRCAND
    )
    gdi32.SelectObject(hdc_b, h_bitmap_alpha_only)
    gdi32.BitBlt(
        hdc_a, 0, 0, w, h,
        hdc_b, 0, 0,
        SRCPAINT,
    )

    # Clean up
    gdi32.DeleteObject(h_bitmap_copy)
    gdi32.DeleteObject(h_bitmap_tmp)
    gdi32.DeleteObject(h_bitmap_alpha_only)

    gdi32.DeleteDC(hdc_a)
    gdi32.DeleteDC(hdc_b)
    user32.ReleaseDC(None, hdc)

########################################
# Saves HBITMAP as BMP file.
# This minimal code *only* works for 32-bit HBITMAPs with a width divisible by 4 (no padding)
########################################
def hbitmap_to_bmp(h_bitmap: int, width: int, height: int, bmp_file: str):
    data_size = width * height * 4

    bmi = BITMAPINFO()
    bmi.bmiHeader.biWidth = width
    bmi.bmiHeader.biHeight = -height
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = BI_RGB
    bmi.bmiHeader.biSizeImage = data_size

    hdc = gdi32.CreateCompatibleDC(None)
    gdi32.SelectObject(hdc, h_bitmap)
    bits = create_string_buffer(data_size)
    gdi32.GetDIBits(hdc, h_bitmap, 0, data_size, bits, byref(bmi), DIB_RGB_COLORS)
    gdi32.DeleteDC(hdc)

    with open(bmp_file, 'wb') as f:
        bmh = BMPHEADER()
        bmh.size = sizeof(BMPHEADER) + sizeof(BITMAPINFO) + data_size
        f.write(bytes(bmh))
        f.write(bytes(bmi))
        f.write(bits)

########################################
# Extracts image data from HBITMAP
########################################
def hbitmap_to_bytes(h_bitmap: int) -> bytes:
    bm = BITMAP()
    gdi32.GetObjectW(h_bitmap, sizeof(BITMAP), byref(bm))
    bm.bmBitsPixel = 32

    hdc = gdi32.CreateCompatibleDC(NULL)
    gdi32.SelectObject(hdc, h_bitmap)
    bmi = BITMAPINFO()
    bmi.bmiHeader.biWidth = bm.bmWidth
    bmi.bmiHeader.biHeight = bm.bmHeight
    bmi.bmiHeader.biPlanes = bm.bmPlanes
    bmi.bmiHeader.biBitCount = bm.bmBitsPixel
    bmi.bmiHeader.biCompression = BI_RGB
    bmi.bmiHeader.biSizeImage = ((((bm.bmWidth * bmi.bmiHeader.biBitCount) + 31) & ~31) >> 3) * bm.bmHeight
    bits = create_string_buffer(bmi.bmiHeader.biSizeImage)
    gdi32.GetDIBits(hdc, h_bitmap, 0, bm.bmHeight, bits, byref(bmi), DIB_RGB_COLORS)
    gdi32.DeleteDC(hdc)
    return bytes(bits)

########################################
# Creates HBITMAP from imaga data
########################################
def bytes_to_hbitmap(data: bytes, width: int, height: int, bytes_per_pixel: int=4) -> int:
    bits = create_string_buffer(data)
    bmi = BITMAPINFO()
    bmi.bmiHeader.biWidth = width
    bmi.bmiHeader.biHeight = -height
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 8 * bytes_per_pixel
    bmi.bmiHeader.biCompression = BI_RGB
    bmi.bmiHeader.biSizeImage = ((((width * bmi_header.biBitCount) + 31) & ~31) >> 3) * height
    h_bitmap = gdi32.CreateDIBSection(None, byref(bmi), DIB_RGB_COLORS, None, None, 0)
    gdi32.SetDIBits(None, h_bitmap, 0, height, bits, byref(bmi), DIB_RGB_COLORS)
    return h_bitmap

########################################
# Returns system/explorer icon  icon for specified file as HICON
########################################
def get_file_hicon(filename: str, ico_size: int=16) -> int:
    sfi = SHFILEINFOW()
    shell32.SHGetFileInfoW(filename, 0, byref(sfi), sizeof(SHFILEINFOW), SHGFI_ICON | (SHGFI_LARGEICON if ico_size > 16 else SHGFI_SMALLICON))
    return sfi.hIcon

########################################
# Converts HICON to HBITMAP
########################################
def hicon_to_hbitmap(h_icon: int, bitmap_size: int=16) -> int:
    hdc = user32.GetDC(None)
    h_bitmap = gdi32.CreateCompatibleBitmap(hdc, bitmap_size, bitmap_size)
    hdc_dest = gdi32.CreateCompatibleDC(hdc)
    gdi32.SelectObject(hdc_dest, h_bitmap)
    user32.DrawIconEx(hdc_dest, 0, 0, h_icon, bitmap_size, bitmap_size, 0, None, DI_NORMAL)
    h_bitmap_copy = user32.CopyImage(h_bitmap, IMAGE_BITMAP, bitmap_size, bitmap_size, LR_CREATEDIBSECTION)
    # Clean up
    gdi32.DeleteDC(hdc_dest)
    user32.ReleaseDC(None, hdc)
    gdi32.DeleteObject(h_bitmap)
    return h_bitmap_copy

########################################
# Returns system/explorer icon for specified file as HBITMAP
########################################
def get_file_hbitmap(filename: str, bitmap_size: int = 16) -> int:
    h_icon = get_file_hicon(filename, bitmap_size)
    h_bitmap = hicon_to_hbitmap(h_icon, bitmap_size)
    user32.DestroyIcon(h_icon)
    return h_bitmap

########################################
# Returns shell icon with specified ID as HBITMAP
########################################
def get_shell_icon_as_hbitmap(hlib_shell: int, icon_id: int, ico_size: int) -> int:
    h_icon = user32.LoadImageW(hlib_shell, MAKEINTRESOURCEW(icon_id), IMAGE_ICON, ico_size, ico_size, 0)
    h_bitmap = hicon_to_hbitmap(h_icon, ico_size)
    user32.DestroyIcon(h_icon)
    return h_bitmap

########################################
# Returns modern icon (flat) with specified ID as HICON
# https://learn.microsoft.com/en-us/windows/win32/api/shellapi/ne-shellapi-shstockiconid
########################################
def get_stock_icon(siid: int) -> int:
    sii = SHSTOCKICONINFO()
    shell32.SHGetStockIconInfo(siid, SHGSI_ICON, byref(sii))
    return sii.hIcon

########################################
# Resizes specifies HBITMAP, returns new HBITMAP
########################################
def resize_hbitmap(h_bitmap: int, width_new: int, height_new: int) -> int:
    bm = BITMAP()
    gdi32.GetObjectW(h_bitmap, sizeof(BITMAP), byref(bm))
    h_bitmap_scaled = gdi32.CreateBitmap(width_new, height_new, 1, 32, 0)
    hdc_src = gdi32.CreateCompatibleDC(0)
    gdi32.SelectObject(hdc_src, h_bitmap)
    hdc_dst = gdi32.CreateCompatibleDC(0)
    gdi32.SelectObject(hdc_dst, h_bitmap_scaled)
    gdi32.SetStretchBltMode(hdc_dst, HALFTONE)
    gdi32.StretchBlt(
        hdc_dst, 0, 0, width_new, height_new,  # Dest
        hdc_src, 0, 0, bm.bmWidth, bm.bmHeight,  # Src
        SRCCOPY
    )
    gdi32.DeleteDC(hdc_src)
    gdi32.DeleteDC(hdc_dst)
#    gdi32.DeleteObject(h_bitmap)
    return h_bitmap_scaled
