#!/usr/bin/env python3
"""Static server for previewing a built guide: serve.py DIR [PORT]. Creates DIR if missing."""
import http.server, os, socketserver, sys

root = sys.argv[1]
os.makedirs(root, exist_ok=True)
os.chdir(root)
socketserver.TCPServer.allow_reuse_address = True
socketserver.TCPServer(("127.0.0.1", int(sys.argv[2]) if len(sys.argv) > 2 else 8732), http.server.SimpleHTTPRequestHandler).serve_forever()
