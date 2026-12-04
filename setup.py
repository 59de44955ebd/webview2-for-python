from setuptools import setup

setup(
    name='webview2',
    version='0.1.0',
    description='Simplified and reduced version of the comtypes package',
    url='https://github.com/59de44955ebd/webview2',
    author='59de44955ebd',
    packages=[
        'webview2',
        'webview2.embed',
        'webview2.native.win32',
        'webview2.native.win-amd64',
        'webview2.native.win-arm64',
    ],
    include_package_data=True,
    install_requires=[
        "comtypes_min @ git+https://github.com/59de44955ebd/comtypes_min",
    ],
)
