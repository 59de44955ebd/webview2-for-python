# https://learn.microsoft.com/en-us/windows/win32/controls/tree-view-control-reference
from winapp.window import *

class TVITEMW(Structure):
    _fields_ = [
        ("mask", UINT),
        ("hItem", HANDLE),  #HTREEITEM
        ("state", UINT),
        ("stateMask", UINT),
        ("pszText", LPWSTR),
        ("cchTextMax", INT),
        ("iImage", INT),
        ("iSelectedImage", INT),
        ("cChildren", INT),
        ("lParam", LPARAM),
    ]

class TVINSERTSTRUCTW(Structure):
    _fields_ = [
        ("hParent", HANDLE),  #HTREEITEM
        ("hInsertAfter", HANDLE),  #HTREEITEM
        ("item", TVITEMW),
    ]

class NMTVCUSTOMDRAW(Structure):
    _fields_ = [
        ("nmcd", NMCUSTOMDRAW),
        ("clrText", COLORREF),
        ("clrTextBk", COLORREF),
        ("iLevel", INT),
    ]
#LPNMTVCUSTOMDRAW = POINTER(NMTVCUSTOMDRAW)

class NMTREEVIEWW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("action", UINT),
        ("itemOld", TVITEMW),
        ("itemNew", TVITEMW),
        ("ptDrag", POINT),
    ]

class TVHITTESTINFO(Structure):
    _fields_ = [
        ("pt", POINT),
        ("flags", UINT),
        ("hItem", HANDLE), # HTREEITEM
    ]

class NMTVDISPINFOW(Structure):
    _fields_ = [
        ("hdr",          NMHDR),
        ("item",         TVITEMW),
    ]

class NMTVGETINFOTIPW(Structure):
    _fields_ = [
        ("hdr",          NMHDR),
        ("pszText",         LPWSTR),
        ("cchTextMax",         INT),
        ("hItem",         HANDLE),  # HTREEITEM
        ("lParam",         LPARAM),
    ]

class NMTVKEYDOWN(Structure):
    _fields_ = [
        ("hdr",         NMHDR),
        ("wVKey",       WORD),
        ("flags",       UINT),
    ]
#LPNMTVKEYDOWN = POINTER(NMTVKEYDOWN)

#TreeView_DeleteAllItems = lambda hwnd: user32.SendMessageW(hwnd, TVM_DELETEITEM, 0, TVI_ROOT)
#TreeView_DeleteItem = lambda hwnd, hitem: user32.SendMessageW(hwnd, TVM_DELETEITEM, 0, hitem)
#TreeView_EnsureVisible = lambda hwnd, hitem: user32.SendMessageW(hwnd, TVM_ENSUREVISIBLE, 0, hitem)
#TreeView_Expand = lambda hwnd, hitem, code: user32.SendMessageW(hwnd, TVM_EXPAND, code, hitem)
#TreeView_GetChild = lambda hwnd, hitem          :TreeView_GetNextItem(hwnd, hitem, TVGN_CHILD)
#TreeView_GetDropHilight = lambda hwnd           :TreeView_GetNextItem(hwnd, 0,  TVGN_DROPHILITE)
#TreeView_GetFirstVisible = lambda hwnd          :TreeView_GetNextItem(hwnd, 0,  TVGN_FIRSTVISIBLE)
#TreeView_GetItem = lambda hwnd, pitem: user32.SendMessageW(hwnd, TVM_GETITEMW, 0, pitem)  #(LPARAM)(TV_ITEM *)(pitem))
#TreeView_GetLastVisible = lambda hwnd           :TreeView_GetNextItem(hwnd, 0,  TVGN_LASTVISIBLE)
#TreeView_GetNextItem = lambda hwnd, hitem, code: user32.SendMessageW(hwnd, TVM_GETNEXTITEM, code, hitem)
#TreeView_GetNextSelected = lambda hwnd, hitem   :TreeView_GetNextItem(hwnd, hitem, TVGN_NEXTSELECTED)
#TreeView_GetNextSibling = lambda hwnd, hitem    :TreeView_GetNextItem(hwnd, hitem, TVGN_NEXT)
#TreeView_GetNextVisible = lambda hwnd, hitem    :TreeView_GetNextItem(hwnd, hitem, TVGN_NEXTVISIBLE)
#TreeView_GetParent = lambda hwnd, hitem         :TreeView_GetNextItem(hwnd, hitem, TVGN_PARENT)
#TreeView_GetPrevSibling = lambda hwnd, hitem    :TreeView_GetNextItem(hwnd, hitem, TVGN_PREVIOUS)
#TreeView_GetPrevVisible = lambda hwnd, hitem    :TreeView_GetNextItem(hwnd, hitem, TVGN_PREVIOUSVISIBLE)
#TreeView_GetRoot = lambda hwnd                  :TreeView_GetNextItem(hwnd, 0,  TVGN_ROOT)
#TreeView_GetSelection = lambda hwnd             :TreeView_GetNextItem(hwnd, 0,  TVGN_CARET)
#TreeView_GetToolTips = lambda hwnd: user32.SendMessageW(hwnd, TVM_GETTOOLTIPS, 0, 0)
#TreeView_InsertItem = lambda hwnd, lpis: user32.SendMessageW(hwnd, TVM_INSERTITEM, 0, lpis)  # byref()
#TreeView_Select = lambda hwnd, hitem, code: user32.SendMessageW(hwnd, TVM_SELECTITEM, code, hitem)
#TreeView_SelectItem = lambda hwnd, hitem: TreeView_Select(hwnd, hitem, TVGN_CARET)
#TreeView_SetImageList = lambda hwnd, himl, iImage: user32.SendMessageW(hwnd, TVM_SETIMAGELIST, iImage, himl)
#TreeView_SetItem = lambda hwnd, pitem: user32.SendMessageW(hwnd, TVM_SETITEMW, 0, pitem)  #(LPARAM)(const TV_ITEM *)(pitem))
#TreeView_SetItemHeight = lambda hwnd, iHeight: user32.SendMessageW(hwnd, TVM_SETITEMHEIGHT, iHeight, 0)


########################################
# Wrapper Class
########################################
class TreeView(Window):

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
            WC_TREEVIEW,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

        self.hwnd_tooltips = user32.SendMessageW(self.hwnd, TVM_GETTOOLTIPS, 0, 0)

    ########################################
    #
    ########################################
    def set_image_list(self, h_imagelist, list_type=TVSIL_NORMAL):
        TreeView_SetImageList(self.hwnd, h_imagelist, list_type)

    ########################################
    #
    ########################################
    def insert_item(self, pszText, htiParent, iImage=None, lparam=None, selected=False, expanded=False):  #, iSelectedImage):
        tvi = TVITEMW()
        tvi.mask = TVIF_TEXT
        tvi.pszText = pszText
        tvi.cchTextMax = sizeof(c_wchar_p(pszText))

        if iImage:
            tvi.mask |= (TVIF_IMAGE | TVIF_SELECTEDIMAGE)
            tvi.iImage = iImage
            tvi.iSelectedImage = iImage

        if lparam:
            tvi.mask |= TVIF_PARAM
            tvi.lParam = lparam  #cast(lparam, LPVOID)

        if selected:
            tvi.mask |= TVIF_STATE
            tvi.stateMask = TVIS_SELECTED
            tvi.state = TVIS_SELECTED

        if expanded:
            tvi.mask |= TVIF_STATE
            tvi.stateMask = TVIS_EXPANDED
            tvi.state = TVIS_EXPANDED

        tvis = TVINSERTSTRUCTW()
        tvis.item = tvi
        tvis.hInsertAfter = 0
        tvis.hParent = htiParent

        return user32.SendMessageW(self.hwnd, TVM_INSERTITEMW, 0, byref(tvis))

    ########################################
    #
    ########################################
    def set_item_state(self, hti, data, _mask):
        tvi = TVITEMW()
        tvi.mask = TVIF_STATE
        tvi.hItem = hti
        tvi.stateMask = _mask
        tvi.state = data
        user32.SendMessageW(self.hwnd, TVM_SETITEMW, 0, byref(tvi))

    ########################################
    #
    ########################################
    def set_item_text(self, hti, pszText):
        tvi = TVITEMW()
        tvi.mask = TVIF_TEXT
        tvi.hItem = hti
        tvi.pszText = pszText
        tvi.cchTextMax = sizeof(c_wchar_p(pszText))
        user32.SendMessageW(self.hwnd, TVM_SETITEMW, 0, byref(tvi))

    ########################################
    #
    ########################################
    def get_item_text(self, hti, max_len=32):
        buf = create_unicode_buffer(max_len)
        tvi = TVITEMW()
        tvi.hItem = hti
        tvi.mask = TVIF_TEXT
        tvi.pszText = cast(buf, c_wchar_p)
        tvi.cchTextMax = max_len
        user32.SendMessageW(self.hwnd, TVM_GETITEMW, 0, byref(tvi))
        return buf.value


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=240, height=240, window_title='TreeView')
    treeview = TreeView(
        main,
        style=WS_CHILD | WS_VISIBLE | WS_VSCROLL | TVS_HASBUTTONS | TVS_HASLINES | TVS_SHOWSELALWAYS,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
    )

    treeview.send_message(TVM_SETITEMHEIGHT, 18, 0)

    h_root = treeview.insert_item("C:", TVI_ROOT, expanded=True)
    h_folder1 = treeview.insert_item("Folder 1", h_root, expanded=True)
    treeview.insert_item("Subfolder 1", h_folder1)
    treeview.insert_item("Subfolder 2", h_folder1)
    treeview.insert_item("Subfolder 3", h_folder1)
    for i in range(2, 11):
        treeview.insert_item(f"Folder {i}", h_root)

    main.show()
    main.run()
