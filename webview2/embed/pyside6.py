from webview2 import *
from PySide6.QtWidgets import QWidget


########################################
#
########################################
class WebViewWidget(QWidget):

    ########################################
    #
    ########################################
    def __init__(self, webview):
        super().__init__()
        self._webview = webview
        self.setWindowTitle('WebView2')

	########################################
	#
	########################################
    def resizeEvent(self, event):
        size = self.size()
        self._webview.put_bounds(RECT(0, 0, size.width(), size.height()))

	########################################
	# Only triggered if it's a top-level widget
	########################################
    def closeEvent(self, event):
        self._webview.close()


########################################
#
########################################
class WebView2(WebView2):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        self.widget = WebViewWidget(self)
        super().__init__(int(self.widget.winId()), *args, **kwargs)


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication

    app = QApplication([])
    webview = WebView2(url = 'https://startpage.com/')
    webview.widget.resize(1024, 768)
    webview.widget.show()
    app.exec()
