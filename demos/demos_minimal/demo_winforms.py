import clr
import System
clr.AddReference('System.Windows.Forms')
import System.Windows.Forms as WinForms
from System.Drawing import Size
from webview2.embed.winforms import WebView2

main = WinForms.Form()
main.Text = 'WebView2'
main.Size = Size(1024, 768)
webview = WebView2(main, url = 'https://startpage.com/')
WinForms.Application.Run(main)
