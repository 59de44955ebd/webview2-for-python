# https://learn.microsoft.com/en-us/windows/win32/controls/up-down-control-reference
from winapp.window import *

class NMUPDOWN(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("iPos", INT),
        ("iDelta", INT),
    ]


########################################
# Wrapper Class
########################################
class UpDown(Window):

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
    ):

        super().__init__(
            WC_UPDOWN,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

        self.hwnd_buddy = self.send_message(UDM_GETBUDDY, 0, 0) if style & UDS_AUTOBUDDY else None

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.hwnd_buddy:
            user32.DestroyWindow(self.hwnd_buddy)
        super().destroy_window()

    ########################################
    # Special
    ########################################
    def set_window_pos(self, x, y, w, h, hwnd_insert_after=0, flags=0):
        if self.hwnd_buddy and flags & SWP_NOSIZE:
            rc = RECT()
            user32.GetWindowRect(self.hwnd_buddy, byref(rc))
            user32.SetWindowPos(self.hwnd_buddy, hwnd_insert_after, x, y, 0, 0, flags)
            super().set_window_pos(x + rc.right - rc.left + 1, y, 0, 0, hwnd_insert_after, SWP_NOSIZE)
        else:
            super().set_window_pos(x, y, w, h, hwnd_insert_after, flags)

    ########################################
    # Special
    ########################################
    def get_window_rect(self):
        rc = RECT()
        user32.GetWindowRect(self.hwnd, byref(rc))
        if self.hwnd_buddy:
            rc2 = RECT()
            user32.GetWindowRect(self.hwnd_buddy, byref(rc2))
            rc.left = rc2.left
        return rc


if __name__ == '__main__':
    from winapp.mainwin import *
    from winapp.controls.edit import *

    main = MainWin(width=240, height=240, window_title='UpDown')

    edit = Edit(
        main,
        style=WS_CHILD | WS_VISIBLE | ES_NUMBER | ES_LEFT,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=22,
    )

    updown = UpDown(
        main,
        style=WS_CHILD | WS_VISIBLE | UDS_AUTOBUDDY | UDS_SETBUDDYINT | UDS_ALIGNRIGHT | UDS_ARROWKEYS | UDS_HOTTRACK,
    )
    updown.send_message(UDM_SETRANGE, 0, MAKELPARAM(100, 0))
    updown.send_message(UDM_SETPOS, 0, 70)

    main.show()
    main.run()
