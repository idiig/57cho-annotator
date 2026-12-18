#!/usr/bin/env python3
"""文節帖 local server: serves the static page and a 近代文語UniDic tokenizer API.

Usage:
    .venv/bin/python server.py [--port 2718] [--dict PATH] [--read-only] [--cors ORIGIN ...]

The dictionary defaults to $BUNSETSU_UNIDIC or
~/.local/share/unidic/kindai-bungo-v202512. If fugashi or the dictionary is
missing, the page is still served and the browser falls back to Kuromoji.
"""
import argparse
import csv
import json
import os
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DICT = os.environ.get(
    "BUNSETSU_UNIDIC",
    os.path.expanduser("~/.local/share/unidic/kindai-bungo-v202512"),
)
MAX_CHARS = 200_000
USER_DICT = "user-dict.txt"

# UniDic feature columns (see the dictionary's feature.def / dicrc).
POS1, POS2, POS3, CTYPE, CFORM, LEMMA, ORTH_BASE, KANA = 0, 1, 2, 4, 5, 7, 10, 20


class UniDic:
    def __init__(self, path):
        import fugashi  # imported lazily so the page works without it

        self.path = path
        # -r /dev/null: the package has no mecabrc; settings come from dicrc.
        self.tagger = fugashi.GenericTagger(f'-d "{path}" -r /dev/null')
        self.lock = threading.Lock()  # MeCab taggers are not thread-safe

    def tokenize(self, text):
        with self.lock:
            words = [(w.surface, w.feature_raw) for w in self.tagger(text)]
        out = []
        for surface, raw in words:
            f = next(csv.reader([raw]))
            out.append(to_token(surface, f, out[-1] if out else None))
        return out


def field(f, i):
    v = f[i] if i < len(f) else "*"
    return None if v in ("", "*") else v


def to_token(surface, f, prev):
    """Map UniDic features onto the Kuromoji/IPADIC-style fields the page groups on."""
    p1, p2, p3 = field(f, POS1), field(f, POS2), field(f, POS3)
    pos, detail = p1 or "未知語", p2 or "*"
    if p1 == "接頭辞":
        pos = "接頭詞"
    elif p1 == "接尾辞":
        detail = "接尾"
    elif p1 == "名詞":
        if p3 == "サ変可能":
            detail = "サ変接続"
        elif p3 == "副詞可能":
            detail = "副詞可能"
    elif p1 in ("動詞", "形容詞") and p2 == "非自立可能" and prev and prev["pos"] == "助詞" \
            and prev["surface_form"] in ("て", "で"):
        detail = "非自立"  # 〜てゐる, 〜てしまふ attach to the previous bunsetsu
    kana = field(f, KANA)
    return {
        "surface_form": surface,
        "pos": pos,
        "pos_detail_1": detail,
        "reading": kana,  # 仮名形出現形: keeps historical kana (商ひ → アキナヒ)
        "basic_form": field(f, ORTH_BASE) or surface,
        "lemma": field(f, LEMMA),
        "conjugation": field(f, CTYPE),
        "form": field(f, CFORM),
    }


class Handler(SimpleHTTPRequestHandler):
    unidic = None
    unidic_error = None
    read_only = False  # public deployments must not let visitors rewrite user-dict.txt
    cors = ()  # origins (e.g. the GitHub Pages site) allowed to call the API

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin and self.path.startswith("/api/") and origin in type(self).cors:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        super().end_headers()

    def do_OPTIONS(self):
        if self.path not in ("/api/health", "/api/unidic"):
            return self.send_error(404)
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def send_json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            u = type(self).unidic
            return self.send_json(200, {
                "unidic": bool(u),
                "dictionary": os.path.basename(u.path) if u else None,
                "error": type(self).unidic_error,
            })
        if self.path.startswith("/.") or "/.venv" in self.path:
            return self.send_error(404)
        return super().do_GET()

    def do_PUT(self):
        if self.path != "/api/user-dict":
            return self.send_error(404)
        if type(self).read_only:
            return self.send_json(403, {"error": "read-only server"})
        length = int(self.headers.get("Content-Length", 0))
        if length > 1_000_000:
            return self.send_json(413, {"error": "user dictionary too large"})
        try:
            text = self.rfile.read(length).decode("utf-8")
        except UnicodeDecodeError:
            return self.send_json(400, {"error": "expected UTF-8 text"})
        path = os.path.join(ROOT, USER_DICT)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text if text.endswith("\n") or not text else text + "\n")
        os.replace(tmp, path)  # atomic: a half-written file is never served
        return self.send_json(200, {"saved": USER_DICT, "bytes": len(text.encode("utf-8"))})

    def do_POST(self):
        if self.path != "/api/unidic":
            return self.send_error(404)
        u = type(self).unidic
        if not u:
            return self.send_json(503, {"error": type(self).unidic_error or "UniDic unavailable"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > MAX_CHARS * 4:
                return self.send_json(413, {"error": "text too long"})
            data = json.loads(self.rfile.read(length) or b"{}")
            texts = data.get("texts")
            if not isinstance(texts, list) or not all(isinstance(t, str) for t in texts):
                return self.send_json(400, {"error": "expected {\"texts\": [string, ...]}"})
            if sum(map(len, texts)) > MAX_CHARS:
                return self.send_json(413, {"error": "text too long"})
            return self.send_json(200, {"tokens": [u.tokenize(t) for t in texts]})
        except (ValueError, json.JSONDecodeError) as e:
            return self.send_json(400, {"error": str(e)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 2718)))
    ap.add_argument("--dict", default=DEFAULT_DICT, help="近代文語UniDic directory (contains sys.dic)")
    ap.add_argument("--read-only", action="store_true", help="refuse PUT /api/user-dict")
    ap.add_argument("--cors", nargs="*", default=[], metavar="ORIGIN",
                    help="origins allowed to call the API, e.g. https://idiig.github.io")
    args = ap.parse_args()
    Handler.read_only = args.read_only
    Handler.cors = tuple(o.rstrip("/") for o in args.cors)

    if not os.path.exists(os.path.join(args.dict, "sys.dic")):
        Handler.unidic_error = f"dictionary not found: {args.dict}"
    else:
        try:
            Handler.unidic = UniDic(args.dict)
        except Exception as e:  # missing fugashi, broken dictionary, ...
            Handler.unidic_error = f"{type(e).__name__}: {e}"
    print(f"UniDic: {'loaded ' + args.dict if Handler.unidic else Handler.unidic_error}", file=sys.stderr)

    server = ThreadingHTTPServer((args.host, args.port), partial(Handler, directory=ROOT))
    print(f"Serving 文節帖 on http://{args.host}:{args.port}/", file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
