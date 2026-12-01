# https://learn.microsoft.com/en-us/windows/win32/controls/list-boxes
from winapp.window import *

class DRAGLISTINFO(Structure):
    _fields_ = [
        ('uNotification', UINT),
        ('hWnd', HWND),
        ('ptCursor', POINT),
    ]


########################################
# Wrapper Class
########################################
class ListBox(Window):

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
        wrap_hwnd = None,
        h_font = H_FONT_SHELL,
    ):
        super().__init__(
            WC_LISTBOX,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
            h_font = h_font,
        )

        self.send_message(WM_CHANGEUISTATE, MAKELONG(UIS_SET, UISF_HIDEFOCUS), 0)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=240, height=240, window_title='ListBox')
    listbox = ListBox(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
    )
    for i in range(20):
        listbox.send_message(LB_ADDSTRING, 0, f'Line {i + 1}')
    main.show()
    main.run()
