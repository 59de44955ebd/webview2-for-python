# https://learn.microsoft.com/en-us/windows/win32/controls/rich-edit-controls
from winapp.window import *

kernel32.LoadLibraryW('Msftedit.dll')

class CHARFORMATW(Structure):
    def __init__(self, *args, **kwargs):
        super(CHARFORMATW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", UINT),
        ("dwMask", DWORD),
        ("dwEffects", DWORD),
        ("yHeight", LONG),
        ("yOffset", LONG),
        ("crTextColor", COLORREF),
        ("bCharSet", BYTE),
        ("bPitchAndFamily", BYTE),
        ("szFaceName", WCHAR * LF_FACESIZE),
    ]

class PARAFORMAT(Structure):
    def __init__(self, *args, **kwargs):
        super(PARAFORMAT, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", UINT),
        ("dwMask", DWORD),
        ("wNumbering", WORD),

        ("wReserved", WORD),

        ("dxStartIndent", LONG),
        ("dxRightIndent", LONG),
        ("dxOffset", LONG),

        ("wAlignment", WORD),
        ("cTabCount", SHORT),
        ("rgxTabs", LONG * MAX_TAB_STOPS),
    ]

class PARAFORMAT2(Structure):
    def __init__(self, *args, **kwargs):
        super(PARAFORMAT2, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", UINT),
        ("dwMask", DWORD),
        ("wNumbering", WORD),
        ("wReserved", WORD),
        ("dxStartIndent", LONG),
        ("dxRightIndent", LONG),
        ("dxOffset", LONG),
        ("wAlignment", WORD),
        ("cTabCount", SHORT),
        ("rgxTabs", LONG * MAX_TAB_STOPS),

        ("dySpaceBefore", LONG),
        ("dySpaceAfter", LONG),
        ("dyLineSpacing", LONG),
        ("sStyle", SHORT),
        ("bLineSpacingRule", BYTE),
        ("bOutlineLevel", BYTE),
        ("wShadingWeight", WORD),
        ("wShadingStyle", WORD),
        ("wNumberingStart", WORD),
        ("wNumberingStyle", WORD),
        ("wNumberingTab", WORD),
        ("wBorderSpace", WORD),
        ("wBorderWidth", WORD),
        ("wBorders", WORD),
    ]

class SETTEXTEX(Structure):
    _fields_ = [
        ("flags", DWORD),
        ("codepage", UINT),
    ]

class GETTEXTEX(Structure):
    _fields_ = [
        ("cb", DWORD),
        ("flags", DWORD),
        ("codepage", UINT),
        ("lpDefaultChar", LPCSTR),
        ("lpUsedDefChar", LPBOOL)
    ]

class GETTEXTLENGTHEX(Structure):
    _fields_ = [
        ("flags", DWORD),
        ("codepage", UINT),
    ]

class ENDROPFILES(Structure):
    _pack_ = 4
    _fields_ = [
        ("nmhdr", NMHDR),
        ("hDrop", HANDLE),
        ("cp", LONG),
        ("fProtected", BOOL),
    ]

class CHARRANGE(Structure):
    _fields_ = [
        ("cpMin", LONG),
        ("cpMax", LONG),
    ]

class FINDTEXTW(Structure):
    _fields_ = [
        ("chrg", CHARRANGE),
        ("lpstrText", LPCWSTR),
    ]

class FORMATRANGE(Structure):
    _fields_ = [
        ("hdc", HDC),
        ("hdcTarget", HDC),
        ("rc", RECT),
        ("rcPage", RECT),
        ("chrg", CHARRANGE),
    ]

EDITSTREAMCALLBACK = WINFUNCTYPE(DWORD, DWORD_PTR, LPBYTE, LONG, POINTER(LONG))

class EDITSTREAM(Structure):
    _pack_ = 2
    _fields_ = [
        ("dwCookie", DWORD_PTR),
        ("dwError", DWORD),
        ("pfnCallback", EDITSTREAMCALLBACK),
    ]


########################################
# Wrapper Class
########################################
class RichEdit(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None
    ):
        super().__init__(
            MSFTEDIT_CLASS,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *
    main = MainWin(width=240, height=240, window_title='RichEdit')
    richedit = RichEdit(
        main,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
        window_title='Hello World!',
    )
    main.show()
    main.run()
