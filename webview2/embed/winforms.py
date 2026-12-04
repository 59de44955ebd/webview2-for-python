from webview2 import *
import clr
import System
clr.AddReference('System.Windows.Forms')
import System.Windows.Forms as WinForms


########################################
#
########################################
class WebView2(WebView2):

    ########################################
    #
    ########################################
    def __init__(self, main, *args, **kwargs):

        self.control = WinForms.UserControl()
        self.control.Text = 'WebView2Control'
        self.control.Dock = WinForms.DockStyle.Fill

        super().__init__(parent_hwnd = self.control.Handle.ToInt32(), *args, **kwargs)

        def on_resize(sender, args):
            self.put_bounds(RECT(0, 0, self.control.Width, self.control.Height))

        self.control.Resize += on_resize

        main.Controls.Add(self.control)


if __name__ == "__main__":
    from System.Drawing import Size

    main = WinForms.Form()
    main.Text = 'WebView2'
    main.Size = Size(1024, 768)
    webview = WebView2(main, url = 'https://startpage.com/')
    WinForms.Application.Run(main)
