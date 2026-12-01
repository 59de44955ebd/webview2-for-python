# https://learn.microsoft.com/en-us/windows/win32/controls/edit-controls
from winapp.window import *


########################################
# Wrapper Class
########################################
class Edit(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None,
        h_font = H_FONT_SHELL
    ):
        super().__init__(
            WC_EDIT,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
            h_font = h_font,
        )


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=240, height=240, window_title='Edit')
    edit = Edit(
        main,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=20,
        window_title='Hello World!',
    )
    main.show()
    main.run()
