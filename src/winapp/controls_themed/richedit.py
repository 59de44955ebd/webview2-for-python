from winapp.controls.richedit import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class RichEdit(RichEdit):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        user32.SendMessageW(self.hwnd, EM_SETBKGNDCOLOR, 0, DARK_CONTROL_BG_COLOR if is_dark else 0xffffff)
        user32.SendMessageW(self.hwnd, EM_SETUNDOLIMIT, 0, 0)
        cf = CHARFORMATW()
        cf.dwMask = CFM_COLOR
        cf.crTextColor = 0xffffff if is_dark else 0x000000
        user32.SendMessageW(self.hwnd, EM_SETCHARFORMAT, SCF_ALL, byref(cf))
        user32.SendMessageW(self.hwnd, EM_SETUNDOLIMIT, 100, 0)

        if is_dark:
            # Replace client edge with border
            ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
            if ex_style & WS_EX_CLIENTEDGE:
                style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style | WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_CLIENTEDGE)
                user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)
        else:
            # Replace border with client edge
            style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
            if style & WS_BORDER:
                ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style | WS_EX_CLIENTEDGE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style & ~WS_BORDER)
                user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_title='RichEdit')
    richedit = RichEdit(
        main,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
        window_title='Hello World!',
    )
    main.apply_theme(True)
    main.show()
    main.run()
