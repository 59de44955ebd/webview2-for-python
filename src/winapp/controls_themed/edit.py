from winapp.controls.edit import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Edit(Edit):

    ########################################
    #
    ########################################
    def __init__(
        self,
        *args,
        bg_color_dark = DARK_CONTROL_BG_COLOR,
        text_color_dark = DARK_TEXT_COLOR,
        **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.bg_color_dark = bg_color_dark
        self.text_color_dark = text_color_dark
        self.has_client_edge = 'ex_style' in kwargs and kwargs['ex_style'] & WS_EX_CLIENTEDGE

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if is_dark:
            self.parent_window.register_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
            if self.has_client_edge:
                # Replace client edge with border
                ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
                style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style | WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_CLIENTEDGE)
                user32.SetWindowPos(self.hwnd, 0, 0,0, 0,0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        else:
            self.parent_window.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
            if self.has_client_edge:
                # Replace border with client edge
                style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
                ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style | WS_EX_CLIENTEDGE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style & ~WS_BORDER)
                user32.SetWindowPos(self.hwnd, 0, 0,0, 0,0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLOREDIT(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetTextColor(wparam, self.text_color_dark)
            gdi32.SetBkColor(wparam, self.bg_color_dark)
            gdi32.SetDCBrushColor(wparam, self.bg_color_dark)
            return gdi32.GetStockObject(DC_BRUSH)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_title='Edit')
    edit = Edit(
        main,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=20,
        window_title='Hello World!',
    )
    main.apply_theme(True)
    main.show()
    main.run()
