from winapp.controls.tooltips import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Tooltips(Tooltips):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    from winapp.controls_themed.button import *

    main = MainWin(width=240, height=240, window_title='Tooltips')

    btn = Button(main, left=20, top=20, width=120, window_title='Button with tooltip')

    tooltips = Tooltips(main)
    ti = TOOLINFOW()
    ti.uFlags = TTF_IDISHWND | TTF_SUBCLASS
    ti.hwnd = main.hwnd
    ti.uId = btn.hwnd
    ti.lpszText = "Hello World!"
    tooltips.send_message(TTM_ADDTOOLW, 0, byref(ti))

    main.apply_theme(True)
    main.show()
    main.run()
