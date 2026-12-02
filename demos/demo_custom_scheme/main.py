import io
import os
import sys
import tarfile
from urllib.parse import urlsplit

from winapp.mainwin import *
from webview2.embed.winapp import *

APP_NAME = 'WebView2 Demo Custom Scheme'
APP_DIR = os.path.dirname(__file__)
IS_FROZEN = getattr(sys, 'frozen', False)

if IS_FROZEN:
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

# Extend if needed
MIMETYPES = {
    '.css': 'text/css',
    '.gif': 'image/gif',
#    '.htm': 'text/html',
    '.html': 'text/html',
    '.ico': 'image/x-icon',
#    '.jpeg': 'image/jpeg',
#    '.jpg': 'image/jpeg',
    '.js': 'text/javascript',
#    '.json': 'application/json',
    '.png': 'image/png',
    '.svg': 'image/svg+xml',
#    '.webp': 'image/webp',
}

########################################
# LOAD .tar(.gz) from resource
# Note: the complete (compressed) .tar is loaded into memory.
#
# Memory associated with resources loaded through FindResource and LoadResource will be released
# once the module has been unloaded by a call to FreeLibrary. Any resources which remain unloaded
# at application termination will be automatically released by the system
########################################
def load_tar_resource(h_module = None, resource_id = 1):
    h_res = kernel32.FindResourceW(h_module, MAKEINTRESOURCEW(resource_id), MAKEINTRESOURCEW(10))
    if not h_res:
        return
    data_size = kernel32.SizeofResource(h_module, h_res)
    if not data_size:
        return
    h_global = kernel32.LoadResource(h_module, h_res)
    if not h_global:
        return
    data_locked = kernel32.LockResource(h_global)
    data = cast(data_locked, POINTER(BYTE * data_size))
    try:
        return tarfile.open(fileobj = io.BytesIO(bytes(data.contents)))
    except:
        pass

tar = load_tar_resource(HMOD_RESOURCES, 1)
if tar is None:
    print('Failed to load resources.')
    sys.exit(1)

main = MainWin(
    window_title = APP_NAME,
    h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
)

# Optional: release no more needed memory immediately instead of at application termination
#kernel32.FreeLibrary(HMOD_RESOURCES)

webview = WebView2(
    main,
    url = 'res://local/index.html',
    environment_options = EnvironmentOptions(
        CUSTOM_SCHEME = 'res',
        USER_DATA_FOLDER = os.path.join(APP_DIR, 'profile') if IS_FROZEN else None
    ),
)

########################################
# Our simple "server" for res:// URLs
########################################
def _on_web_resource_requested(emitter, sender, args):
    request = args.get_Request()
    info = urlsplit(request.get_Uri())
    filename = info.netloc + info.path
    try:
        data = tar.extractfile(filename).read()
        data_size = len(data)
        if data_size:
            handle = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, data_size)
            memmove(kernel32.GlobalLock(handle), data, data_size)
            kernel32.GlobalUnlock(handle)
            istream = POINTER(IStream)()
            ole32.CreateStreamOnHGlobal(handle, TRUE, byref(istream))
        else:
            istream = None
        ext = os.path.splitext(filename)[1].lower()
        ct = MIMETYPES.get(ext, 'application/octet-stream')
        response = webview.environment.create_web_resource_response(
            istream, 200, 'OK', f'Content-Type: {ct}\r\nContent-Length: {data_size}'
        )
    except:
        response = webview.environment.create_web_resource_response(
            None, 404, 'Not Found', ''
        )
    args.put_Response(response)

webview.add_web_resource_requested_filter('res://*')
webview.connect(EVENT.WEB_RESOURCE_REQUESTED, _on_web_resource_requested)

main.show()
main.run()
