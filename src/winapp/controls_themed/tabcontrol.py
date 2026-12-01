from winapp.controls.tabcontrol import *
from winapp.themes import *

DARK_TABBAR_BG_BRUSH = gdi32.CreateSolidBrush(0x101010)
DARK_TAB_BG_BRUSH = DARK_BG_BRUSH
DARK_TAB_ROLLOVER_BG_BRUSH = gdi32.CreateSolidBrush(0x303030)
DARK_TAB_SELECTED_BG_BRUSH = gdi32.CreateSolidBrush(0x3B3B3B)
DARK_TAB_BORDER_BRUSH = gdi32.CreateSolidBrush(0x484848)

TABBAR_BG_BRUSH = gdi32.CreateSolidBrush(0xF0F0F0)
TAB_BG_BRUSH = gdi32.CreateSolidBrush(0xF3F3F3)
TAB_SELECTED_BG_BRUSH = gdi32.CreateSolidBrush(0xF9F9F9)
TAB_ROLLOVER_BG_BRUSH = gdi32.CreateSolidBrush(0xEDEDED)
TAB_BORDER_BRUSH = gdi32.CreateSolidBrush(0xE5E5E5)


########################################
# Wrapper Class
########################################
class TabControl(TabControl):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._hover_index = -1
        self.hwnd_updown = None

        self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
        self.register_message_callback(WM_SIZE, self._on_WM_SIZE)

        ########################################
        # Prevents visual artifacts around the UpDown control
        ########################################
        def _on_WM_HSCROLL(hwnd, wparam, lparam):
            user32.RedrawWindow(self.hwnd, 0, 0, RDW_INVALIDATE)

        self.register_message_callback(WM_HSCROLL, _on_WM_HSCROLL)

        ########################################
        #
        ########################################
        def _on_WM_MOUSEMOVE(hwnd, wparam, lparam):
            x, y = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
            pt = POINT(x, y)
            idx = self.send_message(TCM_HITTEST, 0, byref(TCHITTESTINFO(pt, 0)))

            if idx != self._hover_index:
                rc = RECT()
                if self._hover_index >= 0:
                    self.send_message(TCM_GETITEMRECT, self._hover_index, byref(rc))
                    user32.InvalidateRect(self.hwnd, byref(rc), TRUE)
                self._hover_index = idx
                if self._hover_index >= 0:
                    self.send_message(TCM_GETITEMRECT, self._hover_index, byref(rc))
                    user32.InvalidateRect(self.hwnd, byref(rc), TRUE)

        self.register_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)

        ########################################
        #
        ########################################
        def _on_WM_MOUSELEAVE(hwnd, wparam, lparam):
            if self._hover_index >= 0:
                rc = RECT()
                self.send_message(TCM_GETITEMRECT, self._hover_index, byref(rc))
                self._hover_index = -1
                user32.InvalidateRect(self.hwnd, byref(rc), TRUE)

        self.register_message_callback(WM_MOUSELEAVE, _on_WM_MOUSELEAVE)

    ########################################
    #
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, DARK_TEXT_COLOR if self.is_dark else 0x000000)
        gdi32.SelectObject(hdc, self.h_font)

        # Tabbar background
        user32.FillRect(hdc, byref(ps.rcPaint), DARK_TABBAR_BG_BRUSH if self.is_dark else TABBAR_BG_BRUSH)

        # Tabbar bottom border
        ps.rcPaint.top = ps.rcPaint.bottom - 1
        user32.FillRect(hdc, byref(ps.rcPaint), DARK_TAB_BORDER_BRUSH if self.is_dark else TAB_BORDER_BRUSH)

        buf = create_unicode_buffer(MAX_TAB_TEXT_LEN)
        tc_item = TCITEMW()
        tc_item.mask = TCIF_TEXT | TCIF_IMAGE
        tc_item.cchTextMax = MAX_TAB_TEXT_LEN
        tc_item.pszText = cast(buf, LPWSTR)

        rc = RECT()

        selected_index = self.send_message(TCM_GETCURSEL, 0, 0)
        for idx in range(self.send_message(TCM_GETITEMCOUNT, 0, 0)):
            self.send_message(TCM_GETITEMRECT, idx, byref(rc))
            rc.left -= 1
            if idx != selected_index:
                rc.top += 2

            # Tab border
            user32.FillRect(hdc, byref(rc), DARK_TAB_BORDER_BRUSH if self.is_dark else TAB_BORDER_BRUSH)

            # Tab background
            rc.left += 1
            rc.right -= 1
            rc.top += 1
            if idx == selected_index:
                rc.bottom += 1
                user32.FillRect(hdc, byref(rc), DARK_TAB_SELECTED_BG_BRUSH if self.is_dark else TAB_SELECTED_BG_BRUSH)
            elif idx == self._hover_index:
                user32.FillRect(hdc, byref(rc), DARK_TAB_ROLLOVER_BG_BRUSH if self.is_dark else TAB_ROLLOVER_BG_BRUSH)
            else:
                user32.FillRect(hdc, byref(rc), DARK_TAB_BG_BRUSH if self.is_dark else TAB_BG_BRUSH)

            # Tab text
            self.send_message(TCM_GETITEMW, idx, byref(tc_item))
            user32.DrawTextW(hdc, buf.value, -1, rc, DT_SINGLELINE | DT_CENTER | DT_VCENTER | DT_END_ELLIPSIS)

        user32.EndPaint(hwnd, byref(ps))

        if self.hwnd_updown is None:
            self.hwnd_updown = user32.FindWindowExW(self.hwnd, NULL, 'msctls_updown32', '')
            if self.hwnd_updown:
                uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer' if self.is_dark else 'Explorer', None)

        return FALSE

    ########################################
    #
    ########################################
    def _on_WM_SIZE(self, hwnd, wparam, lparam):
        if self.hwnd_updown is None:
            self.hwnd_updown = user32.FindWindowExW(self.hwnd, NULL, 'msctls_updown32', '')
            if self.hwnd_updown:
                uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer' if self.is_dark else 'Explorer', None)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        if is_dark == self.is_dark:
            return
        super().apply_theme(is_dark)

        if self.hwnd_updown:
            uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        hwnd_tooltips = self.send_message(TCM_GETTOOLTIPS, 0, 0)
        if hwnd_tooltips:
            uxtheme.SetWindowTheme(hwnd_tooltips, 'DarkMode_Explorer' if is_dark else 'Explorer', None)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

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
    main.apply_theme(True)
    main.show()
    main.run()
