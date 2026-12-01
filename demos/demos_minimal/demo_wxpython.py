import wx
from webview2.embed.wxpython import *

app = wx.App()
main = wx.Frame(None, -1, title = 'WebView2', size = (1024, 768))
webview = WebView2(main, url = 'https://startpage.com/')
main.Show()
app.MainLoop()
