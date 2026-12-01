# https://learn.microsoft.com/en-us/windows/win32/controls/trackbar-control-reference
from winapp.window import *


########################################
# Wrapper Class
########################################
class TrackBar(Window):

    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE | TBS_HORZ | TBS_TOOLTIPS | TBS_NOTICKS,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None,

        bg_color = 0xf0f0f0,
        range_min = 0,
        range_max = 100,
    ):
        super().__init__(
            WC_TRACKBAR,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

        self.range_min = range_min
        self.range_max = range_max

        if range_min != 0:
            user32.SendMessageW(self.hwnd, TBM_SETRANGEMIN, FALSE, range_min)
        if range_min != 100:
            user32.SendMessageW(self.hwnd, TBM_SETRANGEMAX, FALSE, range_max)

        user32.SendMessageW(self.hwnd, TBM_SETPAGESIZE, 0, 0)

        self.bg_color = bg_color
        self.parent_window.register_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)

        # Makes slider scroll to click position
        def _on_WM_LBUTTONDOWN(hwnd, wparam, lparam):
            x = GET_X_LPARAM(lparam)
            rc = RECT()
            user32.GetClientRect(self.hwnd, byref(rc))
            hi = int((x - 12) * (self.range_max - self.range_min) / (rc.right - 24))
            self.send_message(TBM_SETPOS, TRUE, hi)

        self.register_message_callback(WM_LBUTTONDOWN, _on_WM_LBUTTONDOWN)

        self.send_message(WM_CHANGEUISTATE, MAKELONG(UIS_SET, UISF_HIDEFOCUS), 0)

    ########################################
    #
    ########################################
    def destroy_window(self):
        self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
        self.parent_window.unregister_message_callback(WM_HSCROLL, self._on_WM_HSCROLL)
        super().destroy_window()

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORSTATIC(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetDCBrushColor(wparam, self.bg_color)
            return gdi32.GetStockObject(DC_BRUSH)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=280, height=240, window_title='TrackBar')
    trackbar = TrackBar(
        main,
        left=20, top=20, width=220, height=20,
        bg_color=0xffffff,
    )
    main.show()
    main.run()
