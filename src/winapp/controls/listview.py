# https://learn.microsoft.com/en-us/windows/win32/controls/list-view-control-reference
from winapp.window import *

########################################
# Structs
########################################

class ROW(Structure):
    _fields_ = [
        ("a",          UINT),
        ("b",          UINT),
        ("c",          UINT),
        ("d",          UINT),
        ("e",          UINT),
    ]

class LVITEMW(Structure):
    _fields_ = [
        ("mask",          UINT),
        ("iItem",         INT),
        ("iSubItem",      INT),
        ("state",         UINT),
        ("stateMask",     UINT),
        ("pszText",       LPWSTR),
        ("cchTextMax",    INT),
        ("iImage",        INT),
        ("lParam",        LPARAM), #POINTER(ROW)),  #LPARAM),
        ("iIndent",       INT),
        ("iGroupId",      INT),
        ("cColumns",      UINT),
        ("puColumns",     POINTER(UINT)),
        ("piColFmt",      POINTER(INT)),
        ("iGroup",        INT),
    ]

class NMLVDISPINFO(Structure):
    _fields_ = [
        ("hdr",          NMHDR),
        ("item",         LVITEMW),
    ]

class NMITEMACTIVATE(Structure):
    _fields_ = [
        ("hdr",        NMHDR),
        ("iItem",      INT),
        ("iSubItem",   INT),
        ("uNewState",  UINT),
        ("uOldState",  UINT),
        ("uChanged",   UINT),
        ("ptAction",   POINT),
        ("lParam",     LPARAM),
        ("uKeyFlags",  UINT),
    ]

class LVCOLUMNW(Structure):
    _fields_ = [
        ("mask", UINT),
        ("fmt",      INT),
        ("cx",   INT),
        ("pszText",  LPWSTR),
        ("cchTextMax",  INT),
        ("iSubItem",   INT),
        ("iImage",   INT),
        ("iOrder",     INT),
        ("cxMin",  INT),
        ("cxDefault",     INT),
        ("cxIdeal",  INT),
    ]

class LVHITTESTINFO(Structure):
    _fields_ = [
        ("pt",          POINT),
        ("flags",       UINT),
        ("iItem",       INT),
        ("iSubItem",    INT),
        ("iGroup",      INT),
    ]

class LVFINDINFOW(Structure):
    _fields_ = [
        ("flags",       UINT),
        ("psz",         LPCWSTR),
        ("lParam",      LPARAM),
        ("pt",          POINT),
        ("vkDirection", UINT),
    ]

class NMLISTVIEW(Structure):
    _fields_ = [
        ("hdr",        NMHDR),
        ("iItem",      INT),
        ("iSubItem",   INT),
        ("uNewState",  UINT),
        ("uOldState",  UINT),
        ("uChanged",  UINT),
        ("ptAction",   POINT),
        ("lParam",     LPARAM),
    ]

class NMLVCUSTOMDRAW(Structure):
    _fields_ = [
        ("nmcd", NMCUSTOMDRAW),
        ("clrText", COLORREF),
        ("clrTextBk", COLORREF),
        ("iSubItem", INT),
        ("dwItemType", DWORD),
        ("clrFace", COLORREF),
        ("iIconEffect", INT),
        ("iIconPhase", INT),
        ("iPartId", INT),
        ("iStateId", INT),
        ("rcText", RECT),
        ("uAlign", UINT),
    ]

class LVBKIMAGEW(Structure):
    _fields_ = [
        ("ulFlags",         ULONG),
        ("hbm",             HBITMAP),
        ("pszImage",        LPWSTR),
        ("cchImageMax",     UINT),
        ("xOffsetPercent",  INT),
        ("yOffsetPercent",  INT),
    ]

COMPAREPROC = WINFUNCTYPE(INT, LPARAM, LPARAM, LPARAM)


########################################
# Wrapper Class
########################################
class ListView(Window):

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
            WC_LISTVIEW,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

        self.send_message(WM_CHANGEUISTATE, MAKELONG(UIS_SET, UISF_HIDEFOCUS), 0)


if __name__ == '__main__':
    from winapp.mainwin import *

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

    main.show()
    main.run()
