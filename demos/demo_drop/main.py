"""
This demo shows how to handle drop events in WebView2 and forward them to Python.
"""
import json
import os
import sys
from winapp.mainwin import MainWin
from winapp.dialogs import show_message_box
from webview2.embed.winapp import *

IS_FROZEN = getattr(sys, 'frozen', False)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Drop Demo</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<style>div {position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font:bold 24px sans-serif;}</style>
</head>
<body><div>Drop files/folders into this window.</div></body>
</html>
"""

DROP_INIT_JS = """
window.addEventListener('DOMContentLoaded', () => {
    const drop_target = document.querySelector('html');
    drop_target.addEventListener('dragover', (evt) => {
        if (evt.dataTransfer.files) {
            evt.stopPropagation();
            evt.preventDefault();
        }
    });
    drop_target.addEventListener('drop', (evt) => {
        if (evt.dataTransfer.files.length) {
            evt.stopPropagation();
            evt.preventDefault();
            chrome.webview.postMessageWithAdditionalObjects('files_dropped', evt.dataTransfer.files);
        }
    });
});
"""

main = MainWin(window_title = 'Drop demo')

webview = WebView2(
    main,
    html = HTML,
    load_api = False,
    environment_options = EnvironmentOptions(
        USER_DATA_FOLDER = os.path.join(os.path.dirname(__file__), 'profile') if IS_FROZEN else None
    ),
)

webview.add_script_to_execute_on_document_created(DROP_INIT_JS)

########################################
#
########################################
def on_web_message_received(emitter, sender, args):
    data = json.loads(args.get_WebMessageAsJson())
    if data == 'files_dropped':
        additional_objects = args.get_AdditionalObjects()
        files = [additional_objects.GetValueAtIndex(i).get_Path() for i in range(additional_objects.get_Count())]
        show_message_box(text = "\n".join(files), window_title = 'Dropped Items:')

webview.connect(EVENT.WEB_MESSAGE_RECEIVED, on_web_message_received)

main.show()
main.run()
