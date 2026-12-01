from winapp.mainwin import MainWin
from webview2.embed.winapp import *

main = MainWin(window_title = 'Notification Demo')

webview = WebView2(
    main,
    url = 'https://local/index.html',
    local_webroot = os.path.join(os.path.dirname(__file__), 'local'),
)

########################################
#
########################################
def _on_webview_ready():
    webview.profile.set_permission_state(PERMISSION_KIND.NOTIFICATIONS, 'https://local/')

webview.connect(EVENT.WEBVIEW_READY, _on_webview_ready)

########################################
#
########################################
def _on_dom_content_loaded(sender, args):
    webview.execute_js('new Notification("Hi there!")')

webview.connect(EVENT.DOM_CONTENT_LOADED, _on_dom_content_loaded)

main.show()
main.run()
