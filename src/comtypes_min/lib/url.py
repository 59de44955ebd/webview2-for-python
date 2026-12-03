from ctypes import *
from ctypes.wintypes import *
from comtypes_min import *

CF_UNICODETEXT = 13
DATADIR_GET = 1
DROPEFFECT_COPY	= 1
DVASPECT_CONTENT = 1
DV_E_FORMATETC = 0x80040064
FD_FILESIZE = 0x00000040
FD_UNICODE = 0x80000000
GMEM_MOVEABLE = 2
GMEM_ZEROINIT = 64
S_FALSE = 1
S_OK = 0
TYMED_HGLOBAL = 1

DVTARGETDEVICE = LPVOID
IAdviseSink = LPVOID
IEnumSTATDATA = LPVOID

kernel32 = windll.kernel32
ole32 = windll.ole32
shell32 = windll.shell32
user32 = windll.user32

kernel32.GlobalAlloc.argtypes = (UINT, DWORD)
kernel32.GlobalAlloc.restype = HGLOBAL
kernel32.GlobalLock.argtypes = (HGLOBAL,)
kernel32.GlobalLock.restype = LPVOID
kernel32.GlobalUnlock.argtypes = (HANDLE,)

FMT_SHELLURL = user32.RegisterClipboardFormatW("UniformResourceLocator")
FMT_SHELLURLW = user32.RegisterClipboardFormatW("UniformResourceLocatorW")
FMT_FILEDESCRIPTORW = user32.RegisterClipboardFormatW("FileGroupDescriptorW")
FMT_FILECONTENTS = user32.RegisterClipboardFormatW("FileContents")
FMT_MOZURL = user32.RegisterClipboardFormatW('text/x-moz-url')

class FILEDESCRIPTORW(Structure):
    _fields_ = [
        ("dwFlags",             DWORD),
        ("clsid",               GUID),
        ("sizel",               SIZEL),
        ("pointl",              POINTL),
        ("dwFileAttributes",    DWORD),
        ("ftCreationTime",      FILETIME),
        ("ftLastAccessTime",    FILETIME),
        ("ftLastWriteTime",     FILETIME),
        ("nFileSizeHigh",       DWORD),
        ("nFileSizeLow",        DWORD),
        ("cFileName",           (WCHAR * MAX_PATH)),
    ]

class FILEGROUPDESCRIPTORW(Structure):
    _fields_ = [
        ("cItems",              UINT),
        ("fgd",                 (FILEDESCRIPTORW * 1)),
    ]

class FORMATETC(Structure):
    _fields_ = [
        ("cfFormat",            WORD),  # CLIPFORMAT
        ("ptd",                 POINTER(DVTARGETDEVICE)),
        ("dwAspect",            DWORD),
        ("lindex",              LONG),
        ("tymed",               DWORD),
    ]

class STGMEDIUM(Structure):
    _fields_ = [
        ("tymed",               DWORD),
        ("hGlobal",             HGLOBAL),  # actually UNION
        ("pUnkForRelease",      POINTER(IUnknown)),
    ]

class IEnumFORMATETC(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{00000103-0000-0000-C000-000000000046}')
    _idlflags_ = []

IEnumFORMATETC._methods_ = [
    COMMETHOD([], HRESULT, 'Next',
        ( ['in'], ULONG, 'celt' ),
        ( ['in'], POINTER(FORMATETC), 'rgelt' ),
        ( ['in'], POINTER(ULONG), 'pceltFetched' )),

    COMMETHOD([], HRESULT, 'Skip',
        ( ['in'], ULONG, 'celt' )),

    COMMETHOD([], HRESULT, 'Reset'),

    COMMETHOD([], HRESULT, 'Clone',
        ( ['out'], POINTER(POINTER(IEnumFORMATETC)), 'ppenum' )),
]

class IDataObject(IUnknown):
    _case_insensitive_ = True
    _iid_ = GUID('{0000010e-0000-0000-C000-000000000046}')
    _idlflags_ = []

IDataObject._methods_ = [
    COMMETHOD([], HRESULT, 'GetData',
        ( ['in'], POINTER(FORMATETC), 'pformatetcIn' ),
        ( ['out'], POINTER(STGMEDIUM), 'pmedium' )),

    COMMETHOD([], HRESULT, 'GetDataHere',
        ( ['in'], POINTER(FORMATETC), 'pformatetc' ),
        ( ['out', 'in'], POINTER(STGMEDIUM), 'pmedium' )),

    COMMETHOD([], HRESULT, 'QueryGetData',
        ( ['in'], POINTER(FORMATETC), 'pformatetc' )),

    COMMETHOD([], HRESULT, 'GetCanonicalFormatEtc',
        ( ['in'], POINTER(FORMATETC), 'pformatectIn' ),
        ( ['out'], POINTER(FORMATETC), 'pformatetcOut' )),

    COMMETHOD([], HRESULT, 'SetData',
        ( ['in'], POINTER(FORMATETC), 'pformatetc' ),
        ( ['in'], POINTER(STGMEDIUM), 'pmedium' ),
        ( ['in'], BOOL, 'fRelease' )),

    COMMETHOD([], HRESULT, 'EnumFormatEtc',
        ( ['in'], DWORD, 'dwDirection' ),
        ( ['out'], POINTER(POINTER(IEnumFORMATETC)), 'ppenumFormatEtc' )),

    COMMETHOD([], HRESULT, 'DAdvise',
        ( ['in'], POINTER(FORMATETC), 'pformatetc' ),
        ( ['in'], DWORD, 'advf' ),
        ( ['in'], POINTER(IAdviseSink), 'pAdvSink' ),
        ( ['out'], POINTER(DWORD), 'pdwConnection' )),

    COMMETHOD([], HRESULT, 'DUnadvise',
        ( ['in'], DWORD, 'dwConnection' )),

    COMMETHOD([], HRESULT, 'EnumDAdvise',
        ( ['out'], POINTER(POINTER(IEnumSTATDATA)), 'ppenumAdvise' )),
]

shell32.SHCreateStdEnumFmtEtc.argtypes = (UINT, POINTER(FORMATETC), LPVOID)
shell32.SHDoDragDrop.argtypes = (HWND, POINTER(IDataObject), LPVOID, DWORD, LPDWORD)


class DataObject(COMObject):
    _com_interfaces_ = [IDataObject]

    ########################################
    #
    ########################################
    def __init__(self, url, name):
        self._url = url
        self._name = name
        self._formats = [FMT_SHELLURL, FMT_SHELLURLW, CF_UNICODETEXT, FMT_FILEDESCRIPTORW, FMT_FILECONTENTS, FMT_MOZURL]
        self._num_formats = len(self._formats)
        self._rgfe = (FORMATETC * self._num_formats)()
        for i, cf_format in enumerate(self._formats):
            self._rgfe[i].cfFormat = cf_format
            self._rgfe[i].tymed = TYMED_HGLOBAL
            self._rgfe[i].lindex = 0 if cf_format == FMT_FILECONTENTS else -1
            self._rgfe[i].dwAspect = DVASPECT_CONTENT

    ########################################
    #
    ########################################
    def EnumFormatEtc(self, this, dwDirection, ppefe):
        if dwDirection == DATADIR_GET:
            return shell32.SHCreateStdEnumFmtEtc(self._num_formats, self._rgfe, ppefe)

    ########################################
    #
    ########################################
    def QueryGetData(self, this, pfe):
        if pfe.contents.cfFormat in self._formats:
            return S_OK
        return S_FALSE

    ########################################
    #
    ########################################
    def GetData(self, this, pfe, pmed):
        pfe = pfe.contents
        pmed = pmed.contents
        try:
            if pfe.cfFormat == FMT_MOZURL:
                data = f'{self._url}\n{self._name}'.encode('utf-16le')
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data) + 2)
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, data, len(data))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

            elif pfe.cfFormat == FMT_SHELLURL:
                data = self._url.encode()
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data) + 1)
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, data, len(data))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

            elif pfe.cfFormat == FMT_SHELLURLW:
                data = self._url.encode('utf-16le')
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data) + 2)
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, data, len(data))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

            elif pfe.cfFormat == CF_UNICODETEXT:
                data = self._url.encode('utf-16le')
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data) + 2)
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, data, len(data))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

            elif pfe.cfFormat == FMT_FILEDESCRIPTORW:
                fgd = FILEGROUPDESCRIPTORW()
                fgd.cItems = 1
                fgd.fgd[0].cFileName = self._name + '.url'
                fgd.fgd[0].nFileSizeLow = len(f'[InternetShortcut]\r\nURL={self._url}\r\n')
                fgd.fgd[0].dwFlags = FD_FILESIZE | FD_UNICODE
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, sizeof(fgd))
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, byref(fgd), sizeof(fgd))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

            elif pfe.cfFormat == FMT_FILECONTENTS:
                data = f'[InternetShortcut]\r\nURL={self._url}\r\n'.encode()
                pmed.tymed = TYMED_HGLOBAL
                pmed.hGlobal = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data))
                pcontents = kernel32.GlobalLock(pmed.hGlobal)
                memmove(pcontents, data, len(data))
                kernel32.GlobalUnlock(pmed.hGlobal)
                return S_OK

        except Exception as e:
            print(e)

        return DV_E_FORMATETC


########################################
#
########################################
def drop_url(url, filename):
    return shell32.SHDoDragDrop(None, DataObject(url, filename), None, DROPEFFECT_COPY, byref(DWORD()))

########################################
#
########################################
def parse_url_file(filename):
    with open(filename, 'r') as f:
        lines = f.readlines()
    for line in lines[1:]:
        if line.startswith('URL='):
            return line[4:].rstrip()


if __name__ == '__main__':
    """ Demo allows to drag a virtual URL from its window to Explorer """

    from winapp.mainwin import *

    ole32.OleInitialize(0)

    main = MainWin(window_title = 'Drag URL Demo', width = 320, height = 320)

    main.register_message_callback(WM_LBUTTONDOWN,
        lambda *args: drop_url('https://google.com/', 'Google.url'))

    main.show()
    main.run()
