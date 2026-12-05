# WebView2-for-Python

WebView2-for-Python (`webview2` as package name) is a pure Python binding to [Microsoft Edge WebView2](https://developer.microsoft.com/en-us/microsoft-edge/webview2), a webview control for Windows 11 based on recent versions of Chrome/Chromium. It does not implement the complete API, but mayor parts of it (see [interfaces.py](src/webview2/interfaces.py) for all implemented classes). `webview2` depends either on [comtypes](https://pypi.org/project/comtypes/) or on [comtypes_min](https://github.com/59de44955ebd/comtypes_min), a simplified and reduced version of the comtypes package that is easier to integrate into (frozen) standalone desktop applications.

`webview2` controls can be embedded into anything that has a window handle (HWND). For the following GUI toolkits simple [wrappers](src/webview2/embed) are provided:

* [WinApp](https://github.com/59de44955ebd/winapp) (my own simple Windows API GUI toolkit with dark mode support)
* [Windows Forms](https://pypi.org/project/pythonnet/) (via pythonnet)
* [wxWidgets](https://pypi.org/project/wxPython/) (via wxPython)
* [PyQt5](https://pypi.org/project/PyQt5/)
* [PyQt6](https://pypi.org/project/PyQt6/)
* [PySide6](https://pypi.org/project/PySide6/)

## Setup

```
pip install git+https://github.com/59de44955ebd/webview2-for-python.git
```

**Optional:**  

Package `winapp` can be used to create relatively small standalone applications without external dependancies. It can be installed using:  

```
pip install git+https://github.com/59de44955ebd/winapp.git
```

If you want to compile `.rc` resource files (without Visual Studio), you can download this `.zip` file: 
```
https://github.com/59de44955ebd/winapp/releases/download/tools/tools.zip
```
## Minimal Examples

* WinApp:
    ```python
    from winapp.mainwin import MainWin

    from webview2.embed.winapp import WebView2

    main = MainWin(window_title = 'WebView2', width = 1024, height = 768)
    webview = WebView2(main, url = 'https://startpage.com/')
    main.show()
    main.run()
    ```

* Windows Forms:
    ```python
    from webview2.embed.winforms import *
    from System.Drawing import Size

    main = WinForms.Form()
    main.Text = 'WebView2'
    main.Size = Size(1024, 768)
    webview = WebView2(main, url = 'https://startpage.com/')
    WinForms.Application.Run(main)
    ```

* wxPython:
    ```python
    import wx

    from webview2.embed.wxpython import WebView2

    app = wx.App()
    main = wx.Frame(None, -1, title = 'WebView2', size = (1024, 768))
    webview = WebView2(main, url = 'https://startpage.com/')
    main.Show()
    app.MainLoop()
    ```

* PyQt5:
    ```python
    from PyQt5.QtWidgets import QApplication

    from webview2.embed.pyqt5 import WebView2

    app = QApplication([])
    # Instead of embedding the WebView2 widget into a QMainWindow
    # we here use it as top-level widget (i.e. window).
    # This only works for the Qt wrappers.
    webview = WebView2(url = 'https://startpage.com/')
    webview.widget.resize(1024, 768)
    webview.widget.show()
    app.exec()
    ```

* PyQt6:
    ```python
    from PyQt6.QtWidgets import QApplication

    from webview2.embed.pyqt6 import WebView2

    app = QApplication([])
    # Instead of embedding the WebView2 widget into a QMainWindow
    # we here use it as top-level widget (i.e. window).
    # This only works for the Qt wrappers.
    webview = WebView2(url = 'https://startpage.com/')
    webview.widget.resize(1024, 768)
    webview.widget.show()
    app.exec()
    ```

* PySide6:
    ```python
    from PySide6.QtWidgets import QApplication

    from webview2.embed.pyside6 import WebView2

    app = QApplication([])
    # Instead of embedding the WebView2 widget into a QMainWindow
    # we here use it as top-level widget (i.e. window).
    # This only works for the Qt wrappers.
    webview = WebView2(url = 'https://startpage.com/')
    webview.widget.resize(1024, 768)
    webview.widget.show()
    app.exec()
    ```

## Documentation

There is no full documention yet. For the Python API check out [\_\_init\_\_.py](src/webview2/__init__.py) and the various [demos](demos/). For the underlying WebView2 COM APIs check out [interfaces.py](src/webview2/interfaces.py), [WebView2.h](doc/WebView2.h) and Microsoft's [Online Reference](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/?view=webview2-1.0.4314.35).

### Some concepts

* WebView2 controls are wrapped by class `WebView2` which provides various methods and properties. If needed, the internal interfaces `ICoreWebView2` and `ICoreWebView2Controller` can be accessed via `webview_instance._webview` and `webview_instance._controller`.

* Asynchronous methods are implemented via callbacks that are passed to the method. For some methods the callback is optional, for some it is mandatory (because calling the method otherwise wouldn't make sense).

  Example:
  ```python
  def on_extension_installed(error_code, result):
      if error_code == 0:
          # 'result' is an ICoreWebView2BrowserExtension object
          print(f'Extension ID is: {result.get_Id()}')
      else:
          print('Error: failed to install the extension')

  webview_instance.profile.add_browser_extension(
      'path\\to\\extension_folder', 
      on_extension_installed
  )
  ```

* Event registration is implemented by a simple `connect`/`disconnect` mechanism which allows to connect/disconnect events to callbacks:
  ```python
  webview_instance.connect(EVENT.WEBVIEW_READY, on_webview_ready)
  webview_instance.connect(EVENT.DOM_CONTENT_LOADED, on_dom_content_loaded)
  ...
  ```
  Currently 42 event types are available. `WEBVIEW_READY` is the only event that only passes the emitter - i.e. the `WebView2` instance - to the provided callback, for all other events the 3 arguments `emitter, sender, args` are passed:
  * `emitter` is the wrapped instance that emitted the event (either a `WebView2` or `Frame` instance).
  * `sender` is the responsible COM object, e.g. `ICoreWebView2` or `ICoreWebView2Controller`.
  * `args` depends on the event, see [handlers.py](src/webview2/handlers.py). For the `FRAME_CREATED` event `args` will be a wrapped `Frame` instance.
  
  For the list of available events see class `EVENT` in [\_\_init\_\_.py](src/webview2/__init__.py) or use this:
  ```python
  from webview2 import EVENT
  dir(EVENT)
  ```
* Browser frames are wrapped by class `Frame` which provides a subset of the methods and events of class `WebView2`.

* `ICoreWebView2Environment` is wrapped by class `Environment`. The current environment is available via `webview_instance.environment`.

* `ICoreWebView2Profile` is wrapped by class `Profile`. The current profile is available via `webview_instance.profile`.

* The host object API is hard/impossible to implement for Python. `webview2` instead allows to `expose` Python functions which are then available as methods of a global `python` object inside the JS world. This is implemented by using the [Web Messaging API](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/communicate-btwn-web-native) and JS code that is (optionally) injected into every web page.
  ```python
  # python
  webview_instance.expose('sum', lambda *args: sum(args))
  ```
  ```javascript
  // javascript
  python.sum(1, 2, 3).then(result => alert(result)); // 6
  ```

* To return synchronous results from JS to Python simply pass a callback to `execute_js`:
  ```python
  webview_instance.execute_js("eval('1+2')", 
        lambda error_code, result: print(result))
  ```
  
  Note that `execute_js` does not provide any infos if a JS exception occured. If you must handle exceptions, you can use `execute_js_with_result` instead:

  ```python
  # error_code is only about WebView2/Chromium errors, not JS errors, and therefor 
  # it's usually 0. We instead have to use args - an ICoreWebView2ExecuteScriptResult  
  # instance - to check if an exception was raised.
  def on_foo(error_code, args):
    if args.get_Succeeded():
        # Print the result
        print(json.loads(args.get_ResultAsJson()))
    else:
        # Print details about the exception
        print(json.loads(args.get_Exception().get_ToJson()))

  webview_instance.execute_js_with_result("foo()", on_foo)
  ```

* To resolve promises returned by asynchronous JS functions instead use `resolve_js`:
  ```python
  webview_instance.resolve_js("someAsyncFunction()", 
        lambda result: print(result))
  ```

## Demos

### 1.) Custom Scheme Demo

This [demo](demos/demo_custom_scheme) shows how to register the custom scheme `res://` and use it to load web resources that are embedded into the frozen .exe file as binary resource. A local web root folder containing various files and subfolders is packed as `.tar.gz` archive that is then embedded as `RCDATA` resource.

### 2.) Drop Demo

Simple [demo](demos/demo_drop) that shows how to handle drop events and forward them from WebView2 to Python.

### 3.) Extension Demo

Simple [demo](demos/demo_extension) that shows how to load a local (dummy) extension and use it in a second (hidden) webview to access APIs that are only available for extensions, not for frontend JS code. In this example we use it to allow to change the current proxy settings at runtime.

### 4.) MapViewer Demo

A desktop application implemented for all 6 supported GUI toolkits:
* [MapViewer WinApp](demos/demo_mapviewer_winapp)
* [MapViewer WinForms](demos/demo_mapviewer_winforms/)
* [MapViewer wxPython](demos/demo_mapviewer_wxpython/)
* [MapViewer PyQt5](demos/demo_mapviewer_pyqt5/)
* [MapViewer PyQt6](demos/demo_mapviewer_pyqt6/)
* [MapViewer PySide6](demos/demo_mapviewer_pyside6/)

It has the following features:
* Theme support (light/dark mode)
* Fullscreen support
* Print
* Save as PDF
* Save as image

*MapViewer (WinApp) running in Windows 11 (dark mode)*
![](screenshots/mapviewer_win11_dark.png)

### 4.) Notification Demo

Simple [demo](demos/demo_notification) that shows how to use the Notification API.

## Loader

The standard way to initialize WebView2 is to use the `WebView2Loader.dll` that comes with Microsofts's WebView2 SDK. WebView2-for-Python instead uses a [custom loader.dll](loader/). The reason for this is that this loader.dll allows to use `CreateCoreWebView2EnvironmentWithOptions()` and pass an instance of `CoreWebView2EnvironmentOptions` to it, which requires [WRL](https://learn.microsoft.com/en-us/cpp/cppcx/wrl/windows-runtime-cpp-template-library-wrl) and therefor is hardly possible to implement in plain C or Python/ctypes/libffi code. In particular the `loader.dll` optionally enables support of browser extensions in the used environment. It also allows to register a custom scheme like e.g. `app://` or `res://`.
