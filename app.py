"""Point d’entrée autonome ou intégré au hub, toujours en loopback."""
import argparse
import json
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from server import Handler
import security


def main():
    parser = argparse.ArgumentParser(description="Look My — vérification locale de fuites par email")
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--hub-origin', help='Origine exacte du hub local autorisé à intégrer l’interface')
    parser.add_argument('--hub-parent-pipe', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.hub_origin and not security.valid_hub_origin(args.hub_origin):
        parser.error('Le hub doit utiliser http://127.0.0.1:<port>.')
    if not 0 <= args.port <= 65535:
        parser.error('Port invalide.')
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    except OSError:
        parser.exit(1, 'Port indisponible. Essayez : python app.py --port 8766\n')
    server.daemon_threads = True
    server.hub_origin = args.hub_origin
    if args.hub_origin:
        print(json.dumps({'event': 'ready', 'port': server.server_port}), flush=True)
    else:
        print(f'Look My : http://127.0.0.1:{server.server_port} — Ctrl+C pour arrêter.', flush=True)
    if not args.no_browser:
        webbrowser.open(f'http://127.0.0.1:{server.server_port}')
    if args.hub_parent_pipe:
        import sys
        def watch_parent():
            sys.stdin.buffer.read(1)
            server.shutdown()
        threading.Thread(target=watch_parent, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
