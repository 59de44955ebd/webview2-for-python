from winapp.controls.progress import *
from winapp.themes import *

# With Explorer theme default bar color is dark green: 0x0f7b0f = #0F7B0F
# Without theme default bar color is HIGHLIGHT_COLOR (0xff9933 = #3399ff = light blue)


########################################
# Wrapper Class
########################################
class Progress(Progress):

    #######################################

    #######################################
    def apply_theme(self, is_dark):

        if is_dark:
#            if not self.has_border:
#                # Changing style resets pos to 0, so we have to restore it
#                pos = self.send_message(PBM_GETPOS, 0, 0)
#                user32.SetWindowLongA(self.hwnd, GWL_STYLE, user32.GetWindowLongW(self.hwnd, GWL_STYLE) | WS_BORDER)
#                self.send_message(PBM_SETPOS, pos, 0)

            # Otherwise background color can't be set
            uxtheme.SetWindowTheme(self.hwnd, '', '')

            # Remove WS_EX_STATICEDGE
            user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & ~WS_EX_STATICEDGE)

            self.send_message(PBM_SETBKCOLOR, 0, DARK_CONTROL_BG_COLOR)

        else:
#            if not self.has_border:
#                # Changing style resets pos to 0, so we have to restore it
#                pos = self.send_message(PBM_GETPOS, 0, 0)
#                user32.SetWindowLongA(self.hwnd, GWL_STYLE, user32.GetWindowLongW(self.hwnd, GWL_STYLE) & ~WS_BORDER)
#                self.send_message(PBM_SETPOS, pos, 0)

            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
            user32.SendMessageW(self.hwnd, CCM_SETBKCOLOR, 0, CLR_DEFAULT)

        user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

    ########################################
    #
    ########################################
#    def apply_theme(self, is_dark):
#        if is_dark:
#            uxtheme.SetWindowTheme(self.hwnd, '', '')
#            user32.SendMessageW(self.hwnd, CCM_SETBKCOLOR, 0, CONTROL_BG_COLOR_DARK)
#        else:
#            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
#            user32.SendMessageW(self.hwnd, CCM_SETBKCOLOR, 0, CLR_DEFAULT)


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    main = MainWin(width=240, height=240, window_title='Progress')
    progress = Progress(
        main,
        left=20, top=20, width=180, height=20,
    )
    progress.send_message(PBM_SETPOS, 70, 0)
    main.apply_theme(True)
    main.show()
    main.run()
