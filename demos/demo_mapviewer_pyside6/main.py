import os
import sys
import traceback

from PySide6.QtCore import Qt, QResource, __version__, QMetaObject, QFile
from PySide6.QtGui import QPalette, QColor, QActionGroup, QShortcut, QKeySequence
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QFileDialog
from PySide6.QtUiTools import QUiLoader

from webview2.embed.pyside6 import *

from winapp.common_types import WNDPROC
from winapp.const import *
from winapp.dlls import user32

APP_NAME = 'MapViewer'
APP_URL = 'https://59de44955ebd.github.io/map/'
APP_DIR = os.path.dirname(__file__)
IS_FROZEN = getattr(sys, 'frozen', False)

env_opts = EnvironmentOptions()

# Use a local profile folder
if IS_FROZEN:
    env_opts.USER_DATA_FOLDER = os.path.join(APP_DIR, 'profile')

# Allow to use a custom runtime (download .cab and extract e.g. with 7-Zip as local folder 'runtime')
if os.path.isdir(os.path.join(APP_DIR, 'runtime')):
    env_opts.BROWSER_EXECUTABLE_FOLDER = os.path.join(APP_DIR, 'runtime')


########################################
#
########################################
class UiLoader(QUiLoader):
    """
    Source: https://gist.github.com/cpbotha/1b42a20c8f3eb9bb7cb8
    Subclass QUiLoader to create the user interface in a base instance.
    Unlike QUiLoader itself this class does not create a new instance of
    the top-level widget, but creates the user interface in an existing
    instance of the top-level class.
    """

    def __init__(self, baseinstance):
        QUiLoader.__init__(self, baseinstance)
        self.baseinstance = baseinstance

    def createWidget(self, class_name, parent=None, name=''):
        """
        Function that is called for each widget defined in ui file,
        overridden here to populate baseinstance instead.
        """
        if parent is None and self.baseinstance:
            return self.baseinstance
        else:
            # create a new widget for child widgets
            widget = QUiLoader.createWidget(self, class_name, parent, name)
            setattr(self.baseinstance, name, widget)
            return widget


########################################
# Utility function that allows to load an .ui file into the current
# class instance, just like in PyQt5/6.
########################################
def loadUi(filename: str, baseinstance: QWidget) -> QWidget:
    loader = UiLoader(baseinstance)
    ui_file = QFile(filename)
    ui_file.open(QFile.ReadOnly)
    widget = loader.load(ui_file)
    ui_file.close()
    QMetaObject.connectSlotsByName(widget)
    return widget


########################################
#
########################################
class MainWindow(QMainWindow):

	########################################
	#
	########################################
    def __init__(self):
        super().__init__()

        QResource.registerResource(os.path.join(APP_DIR, 'main.rcc'))
        loadUi(os.path.join(APP_DIR, 'main.ui'), self)

        self.setWindowTitle(APP_NAME)

        self.webview = WebView2(
            url = APP_URL,
            environment_options = env_opts,
            webview_settings = WebviewSettings(STATUS_BAR_ENABLED=False),
        )

        self.setCentralWidget(self.webview.widget)

        self.action_open_file.triggered.connect(self.open_file)
        self.action_save_html.triggered.connect(self.save_page)
        self.action_save_as_pdf.triggered.connect(self.save_as_pdf)
        self.action_save_as_image.triggered.connect(self.save_as_image)
        self.action_print.triggered.connect(self.webview.show_print_ui)
        self.action_fullscreen.triggered.connect(self.toggle_fullscreen)
        ag = QActionGroup(self)
        ag.addAction(self.action_theme_auto)
        ag.addAction(self.action_theme_light)
        ag.addAction(self.action_theme_dark)
        ag.triggered.connect(self.set_theme)
        self.action_about.triggered.connect(self.about)
        self.action_open_dev_tools.triggered.connect(self.webview.open_dev_tools_window)

        # Escape fullscreen with ESC
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self).activated.connect(lambda:
                self.toggle_fullscreen() if self.isFullScreen() else None)

        # Only activated in fullscreen mode (without menuBar), so F11 also escapes fullscreen
        self.shortcut_f11 = QShortcut(QKeySequence(Qt.Key.Key_F11), self)
        self.shortcut_f11.activated.connect(self.toggle_fullscreen)
        self.shortcut_f11.setEnabled(False)

        self.set_theme(self.action_theme_auto)

        self.resize(1024, 768)
        self.show()

        self.webview.connect(EVENT.STATUS_BAR_TEXT_CHANGED,
                lambda emitter, sender, args: self.statusBar.showMessage(self.webview.get_status_bar_text()))

        ########################################
        #
        ########################################
        def _on_webview_ready(emitter):
            # Since our app starts with theme = AUTO, always also reset local profile to AUTO.
            self.webview.profile.apply_theme(PREFERRED_COLOR_SCHEME.AUTO)
            self.webview.profile.set_permission_state(PERMISSION_KIND.GEOLOCATION, APP_URL)

            # Subclass WebView2 to forward key events to Qt
            hwnd_webview = user32.FindWindowExW(int(self.webview.widget.winId()), None, 'Chrome_WidgetWin_0', None)
            def window_proc_callback(hwnd, msg, wparam, lparam):
                if msg in (WM_KEYDOWN, WM_KEYUP, WM_SYSKEYDOWN, WM_SYSKEYUP):
                    user32.PostMessageW(int(self.winId()), msg, wparam, lparam)
                return self.old_proc(hwnd, msg, wparam, lparam)

            self.new_proc = WNDPROC(window_proc_callback)
            self.old_proc = user32.SetWindowLongPtrW(hwnd_webview, GWL_WNDPROC, self.new_proc)

        self.webview.connect(EVENT.WEBVIEW_READY, _on_webview_ready)

        self.webview.move_focus()

	########################################
	# IMPORTANT
	########################################
    def closeEvent(self, event):
        self.webview.close()

    ########################################
    #
    ########################################
    def toggle_fullscreen(self):
        fullscreen = not self.isFullScreen()
        if fullscreen:
            self.menuBar.hide()
            self.statusBar.hide()
            self.showFullScreen()
        else:
            self.menuBar.show()
            self.statusBar.show()
            self.showNormal()
        self.shortcut_f11.setEnabled(fullscreen)
        self.webview.move_focus()

   ########################################
    #
    ########################################
    def open_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, 'Open File', None, 'HTML Files (*.html *.html);;All Files (*.*)')
        if filename:
            self.webview.navigate(f'file:///{filename}')

    ########################################
    #
    ########################################
    def save_page(self):
        self.webview.show_save_as_ui()

    ########################################
    #
    ########################################
    def save_as_pdf(self):
        filename, _ = QFileDialog.getSaveFileName(self, 'Save as PDF', 'page.pdf', 'PDF Files (*.pdf)')
        if filename:
            self.webview.print_to_pdf(filename)

    ########################################
    #
    ########################################
    def save_as_image(self):
        filename, _ = QFileDialog.getSaveFileName(self, 'Save as Image', 'page.png', 'PNG Files (*.png);;JPEG Files (*.jpg)')
        if filename:
            image_format = IMAGE_FORMAT.JPEG if filename.lower().endswith('.jpg') else IMAGE_FORMAT.PNG
            istream = POINTER(IStream)()
            hr = shlwapi.SHCreateStreamOnFileW(filename, STGM_CREATE | STGM_WRITE, byref(istream))
            self.webview.capture_preview(image_format, istream, lambda error_code, args: print(error_code == 0))

	########################################
	#
	########################################
    def set_theme(self, action):
        if action == self.action_theme_auto:
            is_dark = None
            qApp.styleHints().setColorScheme(Qt.ColorScheme.Unknown)
            if self.webview.webview_ready:
                self.webview.profile.apply_theme(PREFERRED_COLOR_SCHEME.AUTO)
        else:
            is_dark = action == self.action_theme_dark
            qApp.styleHints().setColorScheme(Qt.ColorScheme.Dark if is_dark else Qt.ColorScheme.Light)
            if self.webview.webview_ready:
                self.webview.profile.apply_theme(PREFERRED_COLOR_SCHEME.DARK if is_dark else PREFERRED_COLOR_SCHEME.LIGHT)

	########################################
	#
	########################################
    def about(self):
        QMessageBox.about(
            self,
            'About',
            (
                f'<b>{APP_NAME}</b><br><br>A simple demo based on Python, PySide6 and WebView2.<br><br>'
                f'Python version: {sys.version.split()[0]}<br>'
                f'PySide6 version: {__version__}<br>'
                f'WebView2 version: {self.webview.environment.get_browser_version_string()}'
            )
        )
        self.webview.move_focus()


if __name__ == '__main__':
    sys.excepthook = traceback.print_exception
    QApplication.setStyle('Fusion')
    app = QApplication([])
    main = MainWindow()
    app.exec()
