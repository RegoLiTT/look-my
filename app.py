"""Point d’entrée : arguments, serveur loopback et ouverture du navigateur."""
import argparse
import webbrowser
from http.server import ThreadingHTTPServer
from server import Handler


def main():
    parser = argparse.ArgumentParser(description="Look My — vérification locale de fuites par email")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        parser.exit(1, "Port indisponible. Essayez : python app.py --port 8766\n")
    print(f"Look My : http://127.0.0.1:{server.server_port} — Ctrl+C pour arrêter.")
    if not args.no_browser:
        webbrowser.open(f"http://127.0.0.1:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
