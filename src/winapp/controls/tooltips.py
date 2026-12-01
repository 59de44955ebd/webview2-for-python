# https://learn.microsoft.com/en-us/windows/win32/controls/tooltip-control-reference
from winapp.window import *


class TOOLINFOW(Structure):
    def __init__(self, *args, **kwargs):
        super(TOOLINFOW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ('cbSize', UINT),
        ('uFlags', UINT),
        ('hwnd', HWND),
        ('uId', HANDLE),  # UINT_PTR
        ('rect', RECT),
        ('hinst', HINSTANCE),
        ('lpszText', LPWSTR),
        ('lParam', LPARAM),
        ('lpReserved', LPVOID)
    ]

class NMTTDISPINFOW(Structure):
    _fields_ = [
        ('hdr', NMHDR),
        ('lpszText', LPWSTR),
        ('szText', WCHAR * 80),
        ('hinst', HINSTANCE),  #
        ('uFlags', UINT),
        ('lParam', LPARAM),
    ]

LPSTR_TEXTCALLBACKW = LPWSTR(-1)


########################################
# Wrapper Class
########################################
class Tooltips(Window):

    def __init__(
        self,
        parent_window = None,
        style = WS_POPUP | TTS_ALWAYSTIP, #WS_POPUP | TTS_ALWAYSTIP, # | TTS_NOANIMATE | TTS_NOFADE, # | TTS_BALLOON,
        ex_style = WS_EX_TOPMOST,
        left = CW_USEDEFAULT, top = CW_USEDEFAULT, width = CW_USEDEFAULT, height = CW_USEDEFAULT,
        window_title = None,
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_TOOLTIPS,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )


if __name__ == '__main__':
    from winapp.mainwin import *
    from winapp.controls.button import *

    main = MainWin(width=240, height=240, window_title='Tooltips')

    btn = Button(main, left=20, top=20, width=120, window_title='Button with tooltip')

    tooltips = Tooltips(main)
    ti = TOOLINFOW()
    ti.uFlags = TTF_IDISHWND | TTF_SUBCLASS
    ti.hwnd = main.hwnd
    ti.uId = btn.hwnd
    ti.lpszText = "Hello World!"
    tooltips.send_message(TTM_ADDTOOLW, 0, byref(ti))

    main.show()
    main.run()
