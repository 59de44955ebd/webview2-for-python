from winapp.mainwin import MainWin
from webview2.embed.winapp import *

main = MainWin(window_title = 'WebView2', width = 1024, height = 768)
webview = WebView2(main, url = 'https://startpage.com/')
main.show()
main.run()
