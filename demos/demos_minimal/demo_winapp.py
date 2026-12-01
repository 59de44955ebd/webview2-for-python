from winapp.mainwin import MainWin
from webview2.embed.winapp import *

main = MainWin(window_title = 'WebView2')
webview = WebView2(main, url = 'https://startpage.com/')
main.show()
main.run()
