from winapp.controls.listview import *
from winapp.themes import *

MAX_ITEM_TEXT_LEN = MAX_PATH


########################################
# Wrapper Class
########################################
class ListView(ListView):

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_SELECTION)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)
        hwnd_header = self.send_message(LVM_GETHEADER, 0, 0)
        if hwnd_header:
            uxtheme.SetWindowTheme(hwnd_header, 'ItemsView', None)
            user32.SendMessageW(hwnd_header, WM_CHANGEUISTATE, MAKELONG(UIS_SET, UISF_HIDEFOCUS), 0)
            user32.SetWindowLongA(hwnd_header, GWL_STYLE, user32.GetWindowLongA(hwnd_header, GWL_STYLE) | HDS_FLAT)
            if is_dark:
                self.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_HEADER)
            else:
                self.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_HEADER)

        if is_dark:
            user32.SendMessageW(self.hwnd, LVM_SETTEXTCOLOR,   0, DARK_TEXT_COLOR)
            user32.SendMessageW(self.hwnd, LVM_SETTEXTBKCOLOR, 0, DARK_BG_COLOR)
            user32.SendMessageW(self.hwnd, LVM_SETBKCOLOR,     0, DARK_BG_COLOR)
            self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_SELECTION)
        else:
            user32.SendMessageW(self.hwnd, LVM_SETTEXTCOLOR,   0, 0x000000)
            user32.SendMessageW(self.hwnd, LVM_SETTEXTBKCOLOR, 0, 0xffffff)
            user32.SendMessageW(self.hwnd, LVM_SETBKCOLOR,     0, 0xffffff)
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_SELECTION)

    ########################################
    # For header
    ########################################
    def _on_WM_NOTIFY_HEADER(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if msg == NM_CUSTOMDRAW:
            nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents

            if nmcd.dwDrawStage == CDDS_PREPAINT:
                return CDRF_NOTIFYITEMDRAW

            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:

                if nmcd.uItemState & CDIS_SELECTED:
                    gdi32.SetBkColor(nmcd.hdc, DARK_CONTROL_BG_COLOR)
                    user32.FillRect(nmcd.hdc, byref(nmcd.rc), DARK_CONTROL_BG_BRUSH)
                    d = 1
                else:
                    gdi32.SetBkColor(nmcd.hdc, DARK_BG_COLOR)
                    user32.FillRect(nmcd.hdc, byref(nmcd.rc), DARK_BG_BRUSH)
                    d = 0

                user32.FillRect(nmcd.hdc, byref(RECT(nmcd.rc.right - 2, nmcd.rc.top, nmcd.rc.right - 1, nmcd.rc.bottom)), DARK_SEPARATOR_BRUSH)

                buf = create_unicode_buffer(MAX_ITEM_TEXT_LEN)
                lvc = LVCOLUMNW()
                lvc.mask = LVCF_TEXT
                lvc.cchTextMax = MAX_ITEM_TEXT_LEN
                lvc.pszText = cast(buf, LPWSTR)

                self.send_message(LVM_GETCOLUMNW, nmcd.dwItemSpec, byref(lvc))
                gdi32.SetTextColor(nmcd.hdc, DARK_TEXT_COLOR)
                user32.DrawTextW(nmcd.hdc, buf.value, -1, RECT(nmcd.rc.left + 6 + d, nmcd.rc.top + d, nmcd.rc.right, nmcd.rc.bottom), DT_SINGLELINE | DT_LEFT | DT_VCENTER)

                return CDRF_SKIPDEFAULT

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY_SELECTION(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if nmhdr.hwndFrom == self.hwnd and msg == NM_CUSTOMDRAW:
            nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents

            if nmcd.dwDrawStage == CDDS_PREPAINT:
                return CDRF_NOTIFYITEMDRAW

            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                if not nmcd.uItemState & LVIS_GLOW:
                    return CDRF_DODEFAULT

                nmcd.rc.right -= 2
                user32.FillRect(nmcd.hdc, byref(nmcd.rc), HIGHLIGHT_BRUSH)

                buf = create_unicode_buffer(MAX_ITEM_TEXT_LEN)
                lv = LVITEMW()
                lv.pszText = cast(buf, LPWSTR)
                lv.cchTextMax = MAX_ITEM_TEXT_LEN
                user32.SendMessageW(self.hwnd, LVM_GETITEMTEXTW, nmcd.dwItemSpec, byref(lv))
                rc = RECT(LVIR_LABEL, 0, 0, 0)
                user32.SendMessageW(self.hwnd, LVM_GETITEMRECT, nmcd.dwItemSpec, byref(rc))
                rc.left += 2
                gdi32.SetTextColor(nmcd.hdc, DARK_TEXT_COLOR)
                user32.DrawTextW(nmcd.hdc, lv.pszText, -1, rc, DT_SINGLELINE | DT_VCENTER)

                if user32.SendMessageW(self.hwnd, LVM_GETEXTENDEDLISTVIEWSTYLE, 0, 0) & LVS_EX_FULLROWSELECT:
                    hwnd_header = self.send_message(LVM_GETHEADER, 0, 0)
                    if hwnd_header:
                        column_count = user32.SendMessageW(hwnd_header, HDM_GETITEMCOUNT, 0, 0)
                        if column_count > 1:
                            for i in range(1, column_count):
                                lv.iSubItem = i
                                user32.SendMessageW(self.hwnd, LVM_GETITEMTEXTW, nmcd.dwItemSpec, byref(lv))
                                rc = RECT(LVIR_LABEL, i, 0, 0)
                                user32.SendMessageW(self.hwnd, LVM_GETSUBITEMRECT, nmcd.dwItemSpec, byref(rc))
                                rc.left += 6
                                user32.DrawTextW(nmcd.hdc, lv.pszText, -1, rc, DT_SINGLELINE | DT_VCENTER)

                return CDRF_SKIPDEFAULT

            return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    main = MainWin(width=240, height=240, window_title='ListView')
    listview = ListView(
        main,
        style=WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | LVS_REPORT | LVS_SINGLESEL | LVS_EDITLABELS,
        left=20, top=20, width=180, height=160,
    )

    lvc = LVCOLUMNW()
    lvc.mask = LVCF_TEXT | LVCF_WIDTH
    lvc.pszText = 'Column 1'
    lvc.cx = 100
    listview.send_message(LVM_INSERTCOLUMNW, 0, byref(lvc))

    lvi = LVITEMW()
    lvi.mask = LVIF_TEXT
    for i in range(20):
        lvi.iItem = i
        lvi.pszText = f'Line {i + 1}'
        listview.send_message(LVM_INSERTITEMW, 0, byref(lvi))

    main.apply_theme(True)
    main.show()
    main.run()
