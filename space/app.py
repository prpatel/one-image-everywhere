"""Where am I running? One image, every place it can run.

    python app.py          # web page on :7860 (laptop, Space, Kubernetes)
    python app.py --once   # print it and exit (HF Jobs, CI, a quick check)

No dependencies beyond the standard library, so the image stays small and a
one-line change uploads almost nothing on the next push.
"""
import html
import http.server
import os
import platform
import socket
import sys

PORT = int(os.environ.get("PORT", "7860"))


def where() -> str:
    """Best guess at the platform, from the environment it gives us."""
    if os.environ.get("RUNNING_ON"):  # explicit override, e.g. -e RUNNING_ON="HF Jobs"
        return os.environ["RUNNING_ON"]
    if os.environ.get("SPACE_ID"):
        return f"Hugging Face Space · {os.environ['SPACE_ID']}"
    if os.environ.get("KUBERNETES_SERVICE_HOST"):
        return "Kubernetes"
    if os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv"):
        return "a container on your machine"
    return "no container (plain Python)"


def facts() -> dict[str, str]:
    return {
        "Running on": where(),
        "Image": os.environ.get("APP_IMAGE", "(not set)"),
        "Version": os.environ.get("APP_VERSION", "dev"),
        "Architecture": platform.machine(),
        "Python": platform.python_version(),
        "Host": socket.gethostname(),
    }


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One image, everywhere</title>
<style>
  :root {{ --bg:#fff; --ink:#111827; --muted:#6b7280; --accent:#ff9d00; --rule:#e5e7eb; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#0b0f19; --ink:#f3f4f6; --muted:#9ca3af; --rule:#1f2937; }} }}
  body {{ margin:0; min-height:100vh; display:grid; place-items:center; background:var(--bg); color:var(--ink);
         font:16px/1.5 ui-sans-serif, system-ui, sans-serif; padding:16px; box-sizing:border-box; }}
  main {{ width:min(640px, 100%); }}
  .eyebrow {{ color:var(--accent); font:600 13px ui-monospace, monospace; letter-spacing:.15em; text-transform:uppercase; }}
  h1 {{ font-size:clamp(28px, 6vw, 48px); line-height:1.1; margin:.3em 0 .8em; }}
  h1 span {{ color:var(--accent); }}
  dl {{ display:grid; grid-template-columns:auto 1fr; gap:10px 24px; margin:0; }}
  dt {{ color:var(--muted); }}
  dd {{ margin:0; font-family:ui-monospace, monospace; overflow-wrap:anywhere; }}
  footer {{ margin-top:2em; padding-top:1em; border-top:1px solid var(--rule); color:var(--muted); font-size:14px; }}
</style></head>
<body><main>
  <div class="eyebrow">Hugging Face Containers</div>
  <h1>Running on <span>{where}</span></h1>
  <dl>{rows}</dl>
  <footer>Same image, pulled from cr.hf.co. Run it on your laptop, as an HF Job, in a Space or on Kubernetes.</footer>
</main></body></html>
"""


def render() -> bytes:
    f = facts()
    rows = "".join(f"<dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd>" for k, v in f.items() if k != "Running on")
    return PAGE.format(where=html.escape(f["Running on"]), rows=rows).encode()


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = render()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # one short line per request
        print(f"{self.address_string()} {fmt % args}", flush=True)


if __name__ == "__main__":
    if "--once" in sys.argv:
        for k, v in facts().items():
            print(f"{k:>13}: {v}")
        sys.exit(0)
    print(f"Serving on http://0.0.0.0:{PORT} · {where()}", flush=True)
    http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
