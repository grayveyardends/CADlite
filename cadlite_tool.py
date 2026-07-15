#!/usr/bin/env python3
"""
cadlite_tool.py — external Python macro runner for CADlite
===========================================================

Runs a CadPy macro (.py) inside CADlite from the command line or via a
file-picker dialog, the same way FreeCAD executes macros externally.

Examples
--------
    python3 cadlite_tool.py my_macro.py              # open in browser + run
    python3 cadlite_tool.py --pick                   # choose the .py in a dialog
    python3 cadlite_tool.py my_macro.py --headless   # run without a window,
                                                     #   print macro output
    python3 cadlite_tool.py my_macro.py --watch      # headless, re-run on save

The tool serves CADlite.html and the macro over a loopback HTTP server and
opens  http://127.0.0.1:<port>/CADlite.html?macro=/macro.py  — the embedded
CadPy engine fetches and executes the macro on startup.

Only the Python standard library is used.
"""

import argparse
import base64
import http.server
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_APP = os.path.join(HERE, 'CADlite.html')

BROWSERS = ['chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable',
            'chrome', 'brave', 'microsoft-edge']


def pick_file():
    """File-manager dialog (tkinter) → path of the chosen .py macro."""
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError:
        sys.exit('tkinter is not available — pass the macro path on the command line.')
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title='Choose a CADlite Python macro',
        filetypes=[('Python macros', '*.py'), ('All files', '*.*')])
    root.destroy()
    if not path:
        sys.exit('No file chosen.')
    return path


class _Quiet(http.server.SimpleHTTPRequestHandler):
    macro_path = None

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.split('?')[0] == '/macro.py':
            try:
                with open(self.macro_path, 'rb') as f:
                    body = f.read()
            except OSError as e:
                self.send_error(404, str(e))
                return
            self.send_response(200)
            self.send_header('Content-Type', 'text/x-python; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


def serve(app_dir, macro):
    """Start a loopback HTTP server for the app + macro; returns (server, port)."""
    handler = type('H', (_Quiet,), {'macro_path': os.path.abspath(macro)})
    for port in range(8741, 8790):
        try:
            srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
            break
        except OSError:
            continue
    else:
        sys.exit('No free loopback port found.')
    os.chdir(app_dir)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def find_chromium():
    for b in BROWSERS:
        exe = shutil.which(b)
        if exe:
            return exe
    return None


def run_headless(url, timeout=90):
    """Run the app headlessly, return the macro's console output."""
    exe = find_chromium()
    if not exe:
        sys.exit('--headless needs a Chromium-based browser on PATH.')
    cmd = [exe, '--headless=new', '--no-sandbox', '--enable-unsafe-swiftshader',
           '--virtual-time-budget=45000', '--dump-dom', url]
    dom = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                         errors='replace').stdout
    m = re.findall(r'<div id="py-autorun-out"[^>]*>(.*?)</div>', dom, re.S)
    if not m:
        return '(no output — did the macro print anything?)'
    out = m[-1]
    out = out.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
    return out.strip()


def main():
    ap = argparse.ArgumentParser(description='Run a Python macro in CADlite.')
    ap.add_argument('macro', nargs='?', help='path to the .py macro')
    ap.add_argument('--pick', action='store_true', help='choose the macro in a file dialog')
    ap.add_argument('--app', default=DEFAULT_APP, help='path to CADlite.html')
    ap.add_argument('--headless', action='store_true', help='run headless, print macro output')
    ap.add_argument('--watch', action='store_true', help='headless: re-run whenever the macro changes')
    args = ap.parse_args()

    macro = args.macro or (pick_file() if args.pick or not args.macro else None)
    if not macro or not os.path.isfile(macro):
        sys.exit(f'Macro not found: {macro!r}')
    if not os.path.isfile(args.app):
        sys.exit(f'CADlite app not found: {args.app!r} (use --app)')

    srv, port = serve(os.path.dirname(os.path.abspath(args.app)), macro)
    app_name = os.path.basename(args.app)
    url = f'http://127.0.0.1:{port}/{app_name}?nowelcome&macro=/macro.py'

    if args.headless or args.watch:
        print(f'▶ {os.path.basename(macro)} (headless)')
        print(run_headless(url))
        if args.watch:
            print('👁 watching for changes — Ctrl+C to stop')
            last = os.path.getmtime(macro)
            try:
                while True:
                    time.sleep(0.7)
                    mt = os.path.getmtime(macro)
                    if mt != last:
                        last = mt
                        print(f'\n▶ re-running {os.path.basename(macro)}')
                        print(run_headless(url))
            except KeyboardInterrupt:
                pass
        srv.shutdown()
        return

    print(f'▶ serving CADlite on {url}')
    print('  the macro runs automatically on startup — Ctrl+C stops the server')
    exe = find_chromium()
    if exe:
        subprocess.Popen([exe, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        srv.shutdown()
        print('\nbye')


if __name__ == '__main__':
    main()
