import os
from winapp.mainwin import MainWin
from webview2.embed.winapp import *
import webview2

APP_DIR = os.path.dirname(__file__)

# Since the extension has a pub key, its extension_id is actually fixed,
# it's: hflbpcniegedogkodpopfoooieckjkhl
# But we ignore this and get the extension_id from the installation callback,
# so the same code would also work for extensions without pub key in their manifest.
extension_id = None

main = MainWin(window_title = 'Extension Demo')

# Visible main webview
webview = WebView2(
    main,
    url = 'https://local/index.html',
    local_webroot = os.path.join(APP_DIR, 'local'),
    environment_options = EnvironmentOptions(
        BROWSER_EXTENSIONS_ENABLED = True,
        USER_DATA_FOLDER = os.path.join(APP_DIR, 'profile')
    ),
)

# Hidden second webview used to access browser extension APIs.
# I call it 'backend'.
backend_webview = webview2.WebView2(
    parent_hwnd = main.hwnd,
    is_hidden = True,
    load_api = False,
)

########################################
#
########################################
def on_proxy_set(error_code, res):
    if error_code == 0:
        # Reload the iframe that displays the current public IP
        webview.execute_js("document.querySelector('iframe').src += ''")
    else:
        print('Error: failed to change the proxy settings')

########################################
#
########################################
def set_proxy(config_dict):
    backend_webview.execute_js(f"browser.proxy.settings.set({json.dumps(config_dict)}, function() {{}})", on_proxy_set)

# An exposed functions 'foo' can be called by JS code inside the webview as python.foo(...)
webview.expose('set_proxy', lambda scheme, host, port:
        set_proxy({
          "value": {
            "mode": "fixed_servers",
            "rules": {
              "singleProxy": {
                "scheme": scheme,
                "host": host,
                "port": port
              },
            },
          },
          "scope": "regular"
        }))

webview.expose('use_direct', lambda: set_proxy({"value": {"mode": "direct"}, "scope": "regular"}))

########################################
#
########################################
def on_webview_ready(emitter):

    ########################################
    #
    ########################################
    def on_extension_installed(error_code, extension):
        if error_code == 0:
            global extension_id
            extension_id = extension.get_Id()
            # Load the extension's default popup into the hidden webview
            backend_webview.navigate(f"chrome-extension://{extension_id}/index.html")
        else:
            print('Error: failed to install the extension')

    # Install our dummy extension in the current webview profile
    backend_webview.profile.add_browser_extension(os.path.join(APP_DIR, "backend"), on_extension_installed)

backend_webview.connect(EVENT.WEBVIEW_READY, on_webview_ready)

# Remove the default handler for WM_CLOSE which would quit the application immediately.
# Instead we want to first uninstall our extension from the profile, and then quit.
main.unregister_message_callback(WM_CLOSE)

########################################
#
########################################
def on_WM_CLOSE(*args):

    ########################################
    #
    ########################################
    def on_extension_uninstalled(error_code, _):
        if error_code != 0:
            print('Error: failed to uninstall the extension')

        # Now finally close both webviews and quit the application
        webview.close()
        backend_webview.close()
        main.quit()

    webview.profile.remove_browser_extension(extension_id, callback = on_extension_uninstalled)

    # We have to return something other then None to stop the main window from closing
    return FALSE

main.register_message_callback(WM_CLOSE, on_WM_CLOSE)

main.show()
main.run()
