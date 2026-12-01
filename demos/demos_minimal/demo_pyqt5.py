from PyQt5.QtWidgets import QApplication
from webview2.embed.pyqt5 import *

app = QApplication([])
webview = WebView2(url = 'https://startpage.com/')
webview.widget.resize(1024, 768)
webview.widget.show()
app.exec()
