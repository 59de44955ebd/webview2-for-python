from winapp.mainwin import *
from winapp.themes import *


class MainWin(MainWin):

    ########################################
    #
    ########################################
    def __init__(
        self,
        *args,
        h_brush_dark = DARK_BG_BRUSH,
        **kwargs
    ):
        self.h_brush_dark = h_brush_dark
        super().__init__(*args, **kwargs)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        if self.is_dark == is_dark:
            return

        # Update colors of window titlebar
        dwm_use_dark_mode(self.hwnd, is_dark)

        # Update colors of menubar
        if self.h_menu:
            theme_menubar(self, is_dark)

        # Update window's bgcolor
        user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, self.h_brush_dark if is_dark else self.h_brush)

        # Update child windows
        super().apply_theme(is_dark)

        # Force redraw
        user32.RedrawWindow(self.hwnd, 0, 0, RDW_ERASE | RDW_INVALIDATE | RDW_FRAME | RDW_ALLCHILDREN)
#        user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        # Update colors of menus
        uxtheme.SetPreferredAppMode(PreferredAppMode.ForceDark if is_dark else PreferredAppMode.ForceLight)
        uxtheme.FlushMenuThemes()


if __name__ == '__main__':
    h_menu = user32.CreateMenu()
    hmenu_child = user32.CreateMenu()
    user32.AppendMenuW(h_menu, MF_POPUP, hmenu_child, '&File')
    user32.AppendMenuW(hmenu_child, MF_STRING, 100, 'E&xit')

    main = MainWin(width=240, height=240, window_title='MainWin', h_menu=h_menu)
    main.register_message_callback(WM_COMMAND, lambda hwnd, wparam, lparam: main.quit() if wparam == 100 else None)
    main.apply_theme(True)
    main.show()
    main.run()
