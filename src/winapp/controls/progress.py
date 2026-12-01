# https://learn.microsoft.com/en-us/windows/win32/controls/progress-bar-control-reference
from winapp.window import *


########################################
# Wrapper Class
########################################
class Progress(Window):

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
        wrap_hwnd = None
    ):
        super().__init__(
            WC_PROGRESS,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *
    main = MainWin(width=240, height=240, window_title='Progress')
    progress = Progress(
        main,
        left=20, top=20, width=180, height=20,
    )
    progress.send_message(PBM_SETPOS, 70, 0)
    main.show()
    main.run()
