import uuid

from ctypes import Union, Structure, sizeof, byref
from ctypes.wintypes import *

from winapp.const import *
from winapp.dlls import *

ID_TRAYICON = 300
MSG_TRAYICON = 1025

class _TimeoutVersionUnion(Union):
    _fields_ = [
        ('uTimeout', UINT),
        ('uVersion', UINT),
    ]

class NOTIFYICONDATAW(Structure):
    def __init__(self, *args, **kwargs):
        super(NOTIFYICONDATAW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ('cbSize', DWORD),
        ('hWnd', HWND),
        ('uID', UINT),
        ('uFlags', UINT),
        ('uCallbackMessage', UINT),
        ('hIcon', HICON),
        ('szTip', WCHAR * 128),
        ('dwState', DWORD),
        ('dwStateMask', DWORD),
        ('szInfo', WCHAR * 256),
        ('union', _TimeoutVersionUnion),
        ('szInfoTitle', WCHAR * 64),
        ('dwInfoFlags', DWORD),
        ('guidItem', BYTE * 16),  # GUID - but we don't want to depend on winapp.comtypes
        ('hBalloonIcon', HICON),
    ]


class TrayIcon(object):

    def __init__(
        self,
        parent_window,
        h_icon = user32.LoadIconW(kernel32.GetModuleHandleW(None), LPCWSTR(1)),
        message_id = MSG_TRAYICON,
        tooltip = '',
        show = True,
        message_timeout = 5000
    ):
        self.trayiconinfo = NOTIFYICONDATAW()
        self.trayiconinfo.hWnd = parent_window.hwnd
        self.trayiconinfo.uID = ID_TRAYICON
        self.trayiconinfo.uFlags = NIF_ICON | NIF_MESSAGE | NIF_TIP | NIF_SHOWTIP | NIF_GUID
        self.trayiconinfo.uCallbackMessage = message_id
        self.trayiconinfo.hIcon = h_icon
        self.trayiconinfo.szTip = tooltip
        self.trayiconinfo.dwState = NIS_SHAREDICON
        self.trayiconinfo.union.uTimeout = message_timeout
        self.trayiconinfo.dwInfoFlags = NIIF_INFO
        self.trayiconinfo.guidItem = (BYTE * 16)(*bytearray(uuid.uuid4().bytes))
        self.trayiconinfo.hBalloonIcon = 0
        if show:
            self.show()

    def __del__(self):
        shell32.Shell_NotifyIconW(NIM_DELETE, byref(self.trayiconinfo))

    def show(self, flag=True):
        ok = shell32.Shell_NotifyIconW(NIM_ADD if flag else NIM_DELETE, byref(self.trayiconinfo))
        if flag:
            self.trayiconinfo.union.uVersion = 4
            ok = shell32.Shell_NotifyIconW(NIM_SETVERSION, byref(self.trayiconinfo))

    def notify(self, info, info_title='', flags=NIIF_INFO):
        nid = NOTIFYICONDATAW()
        nid.uFlags = NIF_INFO | NIF_GUID
        nid.guidItem = self.trayiconinfo.guidItem
        nid.dwInfoFlags = flags
        nid.szInfoTitle = info_title
        nid.szInfo = info
        return shell32.Shell_NotifyIconW(NIM_MODIFY, byref(nid))

    def restore_tooltip(self):
        nid = NOTIFYICONDATAW()
        nid.uFlags = NIF_SHOWTIP | NIF_GUID
        nid.guidItem = self.trayiconinfo.guidItem
        return shell32.Shell_NotifyIconW(NIM_MODIFY, byref(nid))

    def set_tooltip(self, tooltip):
        nid = NOTIFYICONDATAW()
        nid.szTip = tooltip
        nid.uFlags = NIF_TIP | NIF_SHOWTIP | NIF_GUID
        nid.guidItem = self.trayiconinfo.guidItem
        return shell32.Shell_NotifyIconW(NIM_MODIFY, byref(nid))

    def set_icon(self, hicon):
        nid = NOTIFYICONDATAW()
        nid.hIcon = hicon
        nid.uFlags = NIF_ICON | NIF_SHOWTIP | NIF_GUID
        nid.guidItem = self.trayiconinfo.guidItem
        return shell32.Shell_NotifyIconW(NIM_MODIFY, byref(nid))


if __name__ == '__main__':
    from winapp.mainwin import *
    from winapp.themes import *

    main = MainWin(width=240, height=240, window_title='TrayIcon')
    trayicon = TrayIcon(main, tooltip='TrayIcon Demo')

    # Show a dark tray menu if system uses dark mode (for start menu etc.).
    if reg_should_use_dark_mode(True):
        uxtheme.SetPreferredAppMode(PreferredAppMode.ForceDark)

    ########################################
    #
    ########################################
    def _on_MSG_TRAYICON(hwnd, wparam, lparam):
        msg = LOWORD(lparam)
        if msg == WM_LBUTTONUP:
            # Restore from tray
            main.show(SW_RESTORE)
            main.set_foreground_window()
            #main.trayicon.show(False)
        elif msg == WM_RBUTTONUP:
            # Show popup menu with single item "Exit"
            h_menu = user32.CreatePopupMenu()
            user32.AppendMenuW(h_menu, MF_STRING, 100, 'E&xit')
            pt = POINT()
            user32.GetCursorPos(byref(pt))
            main.set_foreground_window()
            if user32.TrackPopupMenuEx(h_menu, TPM_CENTERALIGN | TPM_BOTTOMALIGN | TPM_LEFTBUTTON | TPM_RETURNCMD, pt.x, pt.y, main.hwnd, 0) == 100:
                main.quit()

    main.register_message_callback(MSG_TRAYICON, _on_MSG_TRAYICON)

    ########################################
    #
    ########################################
    def _on_WM_SIZE(hwnd, wparam, lparam):
        if wparam == SIZE_MINIMIZED:
            # Minimize to tray: hide the window to remove it from the task bar
            main.show(SW_HIDE)
#            self.trayicon.show()
            return 0

    main.register_message_callback(WM_SIZE, _on_WM_SIZE)

    main.show()
    main.run()
