# https://learn.microsoft.com/en-us/windows/win32/controls/tab-control-reference
from winapp.window import *

class TCITEMW(Structure):
    _fields_ = [
        ("mask", UINT),
        ("dwState", DWORD),
        ("dwStateMask", DWORD),
        ("pszText", LPWSTR),
        ("cchTextMax", INT),
        ("iImage", INT),
        ("lParam", LPARAM),
        ]

class TCHITTESTINFO(Structure):
    _pack_ = 4
    _fields_ = [
        ("pt", POINT),
        ("flags", UINT),
        ]

MAX_TAB_TEXT_LEN = MAX_PATH


########################################
# Wrapper Class
########################################
class TabControl(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        wrap_hwnd = None,
        h_font = H_FONT_SHELL,
    ):
        super().__init__(
            WC_TABCONTROL,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            wrap_hwnd = wrap_hwnd,
            h_font = h_font
        )

        self.height = height
        self.send_message(WM_CHANGEUISTATE, MAKELONG(UIS_SET, UISF_HIDEFOCUS), 0)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=280, height=240, window_title='TabControl')
    tabcontrol = TabControl(main)
    tci = TCITEMW()
    tci.mask = TCIF_TEXT
    for i in range(3):
        text = f'Tab {i + 1}'
        tci.pszText = cast(create_unicode_buffer(text), LPWSTR)
        tci.cchTextMax = len(text)
        tabcontrol.send_message(TCM_INSERTITEMW, i, byref(tci))
    main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
            tabcontrol.set_window_pos(width=lparam & 0xFFFF, height=21, flags=SWP_NOMOVE))
    main.show()
    main.run()
