from webview2.embed.winforms import *
from System.Drawing import Size

main = WinForms.Form()
main.Text = 'WebView2'
main.Size = Size(1024, 768)
webview = WebView2(main, url = 'https://startpage.com/')
WinForms.Application.Run(main)
