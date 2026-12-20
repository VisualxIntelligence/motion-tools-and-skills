#!/usr/bin/env python3
"""MCP server for Bob: lets any MCP client (Claude Desktop, Claude Code, Cursor, ...) model,
check and render with Bob. One file, Python 3.8+ standard library only.

It speaks MCP over stdio (newline-delimited JSON-RPC 2.0) and runs the `bob` command found
on PATH, or the one $BOB names. On macOS and Windows the Bob installers set up a `bob` that
runs through Docker or WSL; this server finds it the same way (bob.cmd on Windows).

Both protocol eras are served: the stateless 2026-07-28 revision (server/discover, version in
each request's _meta) and the initialize handshake of 2025-11-25 and earlier.

Environment:
  BOB              path to the bob command (default: bob on PATH)
  BOB_MCP_DIR      default working directory for relative paths (default: the server's
                   current directory, or ~/bob-mcp when that is / or not writable)
  BOB_MCP_TIMEOUT  seconds before a bob run is stopped (default 120 for eval, 900 for render)
"""

import base64
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib
from itertools import accumulate

SERVER_VERSION = "0.1.0"
MODERN = ["2026-07-28"]
LEGACY = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
SUPPORTED = MODERN + LEGACY
WINDOWS = os.name == "nt"
IMAGE_BYTES = 700_000  # largest PNG sent back as-is (base64 grows it by a third)
SHOW_WIDTH = 512  # default width of the picture sent back: images cost many tokens
INSTRUCTIONS = (
    "Bob builds solid parts and renders scenes from short scripts. Read spec once. eval checks "
    "every part (fix parts not watertight or in more pieces than meant, and act on warnings); "
    "render with preview=true to check the look. Relative paths are resolved against cwd."
)

CWD = {"type": "string", "description": "Working directory for relative paths"}
SCRIPT = {"type": "string", "description": "Bob script"}
TOOLS = [
    {
        "name": "spec",
        "description": "Bob's language reference. topic: none for the core, or materials, scene, anim, sculta, cli, all.",
        "inputSchema": {"type": "object", "properties": {"topic": {"type": "string"}}},
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "eval",
        "description": "Run a script; returns each part's checks (watertight, components, genus, volume, bbox) "
        "and warnings as JSON. out: files to export (.glb .stl .obj), the last part or all with scene=true.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "script": SCRIPT,
                "out": {"type": "array", "items": {"type": "string"}},
                "scene": {"type": "boolean"},
                "cwd": CWD,
            },
            "required": ["script"],
        },
    },
    {
        "name": "render",
        "description": "Render a script to out (.png .gif .y4m) and show the PNG. preview=true: small and fast. "
        "show: width of the picture sent back (default 512, 0 for none). frames>1 animates.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "script": SCRIPT,
                "out": {"type": "string"},
                "preview": {"type": "boolean"},
                "size": {"type": "string", "description": "WxH"},
                "spp": {"type": "integer"},
                "frames": {"type": "integer"},
                "show": {"type": "integer"},
                "cwd": CWD,
            },
            "required": ["script", "out"],
        },
    },
    {
        "name": "inspect",
        "description": "Check an .stl or .obj mesh (watertight, edges, genus, volume, bbox).",
        "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}, "cwd": CWD}, "required": ["path"]},
        "annotations": {"readOnlyHint": True},
    },
]


class ToolError(Exception):
    """A problem the agent can fix: reported as a tool result with isError, not a protocol error."""


class Cancelled(Exception):
    pass


# ---------------------------------------------------------------------------------------------
# Finding and running bob


def find_bob():
    """The command list that runs bob, and how it runs: 'native', 'wsl' or 'cmd'."""
    env = os.environ.get("BOB")
    if env:
        path = os.path.expanduser(env)
        if not os.path.exists(path):
            path = shutil.which(path) or path
    elif WINDOWS:
        path = None
        for d in os.environ.get("PATH", "").split(os.pathsep) + [
            os.path.join(os.path.expanduser("~"), ".local", "bin")
        ]:
            for ext in (".exe", ".cmd", ".bat"):
                p = os.path.join(d.strip('"'), "bob" + ext)
                if d and os.path.isfile(p):
                    path = p
                    break
            if path:
                break
    else:
        path = shutil.which("bob") or shutil.which(os.path.expanduser("~/.local/bin/bob"))
    if not path or not os.path.exists(path):
        return None, None
    if path.lower().endswith((".cmd", ".bat")):
        # The Windows installer's bob.cmd hands its arguments to ~/.local/bin/bob in WSL.
        # Calling wsl.exe directly skips cmd.exe, whose quoting mangles % and ", and lets a
        # stopped run be killed as one process.
        try:
            with open(path, "r", errors="replace") as f:
                text = f.read()
        except OSError:
            text = ""
        m = re.search(r"wsl(?:\.exe)?\s+-e\s+sh\s+-c\s+\"[^\r\n]*?\bexec\s+(\S+)\s", text, re.I)
        if m:
            return ["wsl.exe", "-e", "sh", "-c", 'exec %s "$@"' % m.group(1), "bob"], "wsl"
        return [path], "cmd"
    return [path], "native"


def child_env():
    """The environment for bob. Apps started from the macOS Dock or Finder (Claude Desktop,
    Cursor) get a bare PATH without /usr/local/bin, so the Docker shim would not find docker."""
    env = dict(os.environ)
    if not WINDOWS:
        path = env.get("PATH", "/usr/bin:/bin").split(os.pathsep)
        home = os.path.expanduser("~")
        for d in ("/usr/local/bin", "/opt/homebrew/bin", home + "/.orbstack/bin", home + "/.docker/bin",
                  "/Applications/Docker.app/Contents/Resources/bin", home + "/.local/bin"):
            if d not in path and os.path.isdir(d):
                path.append(d)
        env["PATH"] = os.pathsep.join(path)
    return env


def default_dir():
    d = os.environ.get("BOB_MCP_DIR")
    if d:
        return os.path.abspath(os.path.expanduser(d))
    cwd = os.getcwd()
    # Desktop apps start servers in / or in their own install folder: no place for renders.
    apps = [os.environ.get(v) for v in ("LOCALAPPDATA", "APPDATA", "ProgramFiles", "ProgramFiles(x86)", "WINDIR")]
    apps = [os.path.normcase(os.path.abspath(a)) for a in apps + ["/Applications"] if a]
    here = os.path.normcase(cwd)
    inside_app = any(here == a or here.startswith(a.rstrip(os.sep) + os.sep) for a in apps)
    if os.path.dirname(cwd) != cwd and os.access(cwd, os.W_OK) and not inside_app:
        return cwd
    return os.path.join(os.path.expanduser("~"), "bob-mcp")


def work_dir(args):
    d = args.get("cwd")
    if d is not None and not isinstance(d, str):
        raise ToolError("cwd must be a string")
    base = default_dir()
    d = os.path.abspath(os.path.join(base, os.path.expanduser(d))) if d else base
    if not os.path.isdir(d):
        if d == base and not args.get("cwd"):
            os.makedirs(d, exist_ok=True)
        else:
            raise ToolError("cwd %s is not a directory" % d)
    return d


def wsl_path(p):
    """A Windows path as WSL sees it: C:\\a\\b -> /mnt/c/a/b, \\\\wsl$\\Distro\\x -> /x."""
    m = re.match(r"^\\\\(?:\?\\)?(?:wsl\$|wsl\.localhost)\\[^\\]+(.*)$", p, re.I)
    if m:
        return m.group(1).replace("\\", "/") or "/"
    m = re.match(r"^([A-Za-z]):[\\/]?(.*)$", p)
    if m:
        rest = m.group(2).replace("\\", "/")
        return "/mnt/%s/%s" % (m.group(1).lower(), rest)
    return p.replace("\\", "/")


def bob_path(p, cwd, mode, nt=None):
    """How to name host path p to bob, which runs in cwd.

    Paths inside cwd become relative, which works everywhere: natively, in the Docker shim
    (it mounts the current folder) and in WSL (it starts in the same folder). Other absolute
    paths are converted for WSL, and passed unchanged otherwise.
    """
    nt = WINDOWS if nt is None else nt
    pm = __import__("ntpath") if nt else __import__("posixpath")
    full = pm.normpath(pm.join(cwd, p))
    try:
        rel = pm.relpath(full, cwd)
    except ValueError:  # another drive on Windows
        rel = None
    if rel is not None and rel != pm.pardir and not rel.startswith(pm.pardir + pm.sep):
        out = rel.replace("\\", "/") if nt else rel
    elif mode == "wsl":
        out = wsl_path(full)
    else:
        out = full
    if mode == "cmd" and re.search(r'["%^&|<>!]', out):
        raise ToolError("path %r has characters bob.cmd cannot pass on; rename it or use cwd" % p)
    return out, full


def run_bob(argv, cwd, stdin, timeout, job):
    """Runs bob; returns (exit code, stdout, stderr)."""
    cmd, mode = find_bob()
    if cmd is None:
        raise ToolError(
            "bob was not found. Install it (https://github.com/bndrwe/bob, tools/install.sh or "
            "tools/install.ps1), put it on PATH, or set BOB to its path in the MCP server's env."
        )
    flags = 0x08000000 if WINDOWS else 0  # CREATE_NO_WINDOW: no console flashing up
    try:
        proc = subprocess.Popen(
            cmd + argv,
            cwd=cwd,
            env=child_env(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=flags,
        )
    except OSError as e:
        raise ToolError("could not start %s: %s" % (cmd[0], e))
    job.proc = proc
    out, err = [], []

    def feed():
        try:
            if stdin:
                proc.stdin.write(stdin)
            proc.stdin.close()
        except OSError:
            pass

    def read_err():
        for line in iter(proc.stderr.readline, b""):
            s = line.decode("utf-8", "replace").rstrip("\r\n")
            err.append(s)

    threads = [
        threading.Thread(target=feed, daemon=True),
        threading.Thread(target=lambda: out.append(proc.stdout.read()), daemon=True),
        threading.Thread(target=read_err, daemon=True),
    ]
    for t in threads:
        t.start()
    deadline = time.monotonic() + timeout
    while True:
        try:
            proc.wait(timeout=1.0)
            break
        except subprocess.TimeoutExpired:
            pass
        if job.cancelled or time.monotonic() > deadline:
            stop(proc)
            if job.cancelled:
                raise Cancelled()
            raise ToolError(
                "bob did not finish within %d s and was stopped. Render smaller (size, spp, "
                "frames) or raise BOB_MCP_TIMEOUT." % timeout
            )
        job.progress()
    for t in threads[1:]:
        t.join(5)
    stdout = out[0].decode("utf-8", "replace") if out else ""
    return proc.returncode, stdout, "\n".join(err)


def stop(proc):
    if WINDOWS:
        subprocess.call(
            ["taskkill", "/T", "/F", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,
        )
    else:
        proc.terminate()  # SIGTERM first: the Docker client passes it on to the container
    try:
        proc.wait(3)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def timeout_for(default):
    try:
        return max(1, int(float(os.environ["BOB_MCP_TIMEOUT"])))
    except (KeyError, ValueError):
        return default


# ---------------------------------------------------------------------------------------------
# PNG: read back and shrink large renders so the agent can see them (bob writes 8-bit RGB or
# RGBA, Sub-filtered, which this decodes fast; the other filters are handled, only slower).


def png_read(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, ihdr = 8, [], None
    while pos + 8 <= len(data):
        n, kind = struct.unpack(">I4s", data[pos : pos + 8])
        body = data[pos + 8 : pos + 8 + n]
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + n
    w, h, depth, color, _, _, interlace = ihdr
    ch = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if depth != 8 or ch is None or interlace:
        raise ValueError("unsupported PNG format")
    raw = zlib.decompress(b"".join(idat))
    stride = w * ch
    rows, prev = [], bytes(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)]
        if f == 0:
            cur = bytes(line)
        elif f == 1:
            cur = bytearray(stride)
            for c in range(ch):
                cur[c::ch] = bytes(v & 255 for v in accumulate(line[c::ch]))
            cur = bytes(cur)
        else:
            cur = bytearray(line)
            for i in range(stride):
                a = cur[i - ch] if i >= ch else 0
                b = prev[i]
                if f == 2:
                    cur[i] = (cur[i] + b) & 255
                elif f == 3:
                    cur[i] = (cur[i] + ((a + b) >> 1)) & 255
                else:
                    c = prev[i - ch] if i >= ch else 0
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                    cur[i] = (cur[i] + pr) & 255
            cur = bytes(cur)
        rows.append(cur)
        prev = cur
    return w, h, ch, color, rows


def png_shrink(w, h, ch, rows, k):
    """Box-filters the image down by a whole factor k. RGBA colour is weighted by alpha, as bob
    writes straight alpha, so transparent edges keep their colour."""
    ow, oh, kk = w // k, h // k, k * k
    out = []
    if ch == 4:
        for oy in range(oh):
            band = rows[oy * k : (oy + 1) * k]
            line = bytearray(ow * 4)
            for ox in range(ow):
                s = [0, 0, 0, 0]
                for r in band:
                    for i in range(ox * k * 4, (ox + 1) * k * 4, 4):
                        a = r[i + 3]
                        s[0] += r[i] * a
                        s[1] += r[i + 1] * a
                        s[2] += r[i + 2] * a
                        s[3] += a
                if s[3]:
                    line[ox * 4 : ox * 4 + 3] = bytes((v + s[3] // 2) // s[3] for v in s[:3])
                line[ox * 4 + 3] = (s[3] + kk // 2) // kk
            out.append(bytes(line))
        return ow, oh, out
    for oy in range(oh):
        col = list(map(sum, zip(*rows[oy * k : (oy + 1) * k])))
        line = bytearray(ow * ch)
        for c in range(ch):
            parts = [col[j * ch + c :: k * ch][:ow] for j in range(k)]
            line[c::ch] = bytes((s + kk // 2) // kk for s in map(sum, zip(*parts)))
        out.append(bytes(line))
    return ow, oh, out


def png_write(w, h, ch, color, rows):
    raw = bytearray()
    for r in rows:  # Sub filter, as bob writes it
        raw.append(1)
        raw += bytes((a - b) & 255 for a, b in zip(r, bytes(ch) + r[:-ch]))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, color, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


def png_for_agent(path, width=SHOW_WIDTH):
    """The PNG at path as (bytes, note), shrunk by a whole factor to about width pixels wide
    (and under IMAGE_BYTES)."""
    with open(path, "rb") as f:
        data = f.read()
    try:
        w, h = struct.unpack(">II", data[16:24])
    except struct.error:
        return None, "the PNG could not be read"
    k = max(1, -(-w // max(width, 1)))
    if k == 1 and len(data) <= IMAGE_BYTES:
        return data, None
    try:
        w, h, ch, color, rows = png_read(data)
    except (ValueError, TypeError, zlib.error) as e:
        return None, "the PNG is too large to show (%s)" % e
    while True:
        if k > 1:
            ow, oh, small = png_shrink(w, h, ch, rows, k)
        else:
            ow, oh, small = w, h, rows
        out = png_write(ow, oh, ch, color, small)
        if len(out) <= IMAGE_BYTES or ow < 64:
            return out, "shown at %dx%d (the file is %dx%d)" % (ow, oh, w, h)
        k += 1


# ---------------------------------------------------------------------------------------------
# Tools


def text(s):
    return {"type": "text", "text": s}


def report(code, stdout, stderr, drop=()):
    """Bob's JSON report with its stderr (errors) in front; isError when it failed."""
    ok = code == 0
    try:
        rep = json.loads(stdout)
        ok = ok and not (isinstance(rep, dict) and rep.get("ok") is False)
        if isinstance(rep, dict):
            for k in drop:
                rep.pop(k, None)
        stdout = json.dumps(rep, separators=(",", ":"))
    except ValueError:
        pass
    parts = []
    if stderr.strip():
        parts.append(stderr.strip())
    if stdout.strip():
        parts.append(stdout.strip())
    return "\n".join(parts) or "(no output, exit code %d)" % code, not ok


def get_str(args, key, required=False):
    v = args.get(key)
    if v is None:
        if required:
            raise ToolError("missing argument: %s" % key)
        return None
    if not isinstance(v, str):
        raise ToolError("%s must be a string" % key)
    return v


def get_int(args, key, lo, hi):
    v = args.get(key)
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or int(v) != v or not lo <= v <= hi:
        raise ToolError("%s must be a whole number from %d to %d" % (key, lo, hi))
    return int(v)


def prepare_out(p, cwd, mode, exts):
    if not p.lower().endswith(exts):
        raise ToolError("%s: the file must end in %s" % (p, " ".join(exts)))
    arg, full = bob_path(p, cwd, mode)
    parent = os.path.dirname(full)
    if parent and not os.path.isdir(parent):
        try:
            os.makedirs(parent)
        except OSError as e:
            raise ToolError("cannot create %s: %s" % (parent, e))
    return arg


_spec_cache = {}


def tool_spec(args, job):
    topic = get_str(args, "topic") or ""
    if not re.match(r"^[a-z]{0,12}$", topic):
        raise ToolError("topic must be a word, such as materials")
    if topic not in _spec_cache:
        code, out, err = run_bob(["spec"] + ([topic] if topic else []), default_dir_or_home(), None, 60, job)
        if code != 0:
            raise ToolError((err or out).strip() or "bob spec failed")
        _spec_cache[topic] = out
    return [text(_spec_cache[topic])], False


def default_dir_or_home():
    d = default_dir()
    return d if os.path.isdir(d) else os.path.expanduser("~")


def tool_eval(args, job):
    script = get_str(args, "script", True)
    cwd = work_dir(args)
    _, mode = find_bob()
    argv = ["eval", "--json"]
    outs = args.get("out") or []
    if isinstance(outs, str):
        outs = [outs]
    if not isinstance(outs, list) or not all(isinstance(o, str) for o in outs):
        raise ToolError("out must be a list of file paths")
    for o in outs:
        argv += ["--out", prepare_out(o, cwd, mode, (".glb", ".stl", ".obj"))]
    if args.get("scene"):
        argv.append("--scene")
    argv.append("-")
    code, out, err = run_bob(argv, cwd, script.encode("utf-8"), timeout_for(120), job)
    msg, failed = report(code, out, err, ("written",))
    if outs and not failed:
        msg += "\nwrote: " + ", ".join(os.path.normpath(os.path.join(cwd, o)) for o in outs)
    return [text(msg)], failed


def render_paths(cwd, out, written, path=os.path):
    """Bob writes every frame next to out. Keep the host directory, since Bob may
    report a WSL path like /mnt/d/renders/a_0000.png, and take just the filenames."""
    target = path.normpath(path.join(cwd, out))
    parent = path.dirname(target)
    return [path.join(parent, path.basename(w)) for w in written] or [target]


def tool_render(args, job):
    script = get_str(args, "script", True)
    out = get_str(args, "out", True)
    cwd = work_dir(args)
    _, mode = find_bob()
    argv = ["eval", "--json", "--render", prepare_out(out, cwd, mode, (".png", ".gif", ".y4m"))]
    size = get_str(args, "size")
    if size is not None:
        if not re.match(r"^\d{1,5}x\d{1,5}$", size.strip()):
            raise ToolError("size must look like 640x360")
        argv += ["--size", size.strip()]
    spp = get_int(args, "spp", 1, 65536)
    if spp:
        argv += ["--spp", str(spp)]
    frames = get_int(args, "frames", 1, 10000)
    if frames:
        argv += ["--frames", str(frames)]
    if args.get("preview"):
        argv.append("--preview")
    show = get_int(args, "show", 0, 8192)
    show = SHOW_WIDTH if show is None else show
    argv.append("-")
    code, stdout, err = run_bob(argv, cwd, script.encode("utf-8"), timeout_for(900), job)
    msg, failed = report(code, stdout, err, ("written",))
    content = []
    if not failed:
        try:
            written = json.loads(stdout).get("written") or []
        except ValueError:
            written = []
        host = render_paths(cwd, out, written)
        shown = len(host) if len(host) <= 4 else 2
        names = host[:shown] + (["... (%d files)" % len(host), host[-1]] if shown < len(host) else [])
        msg = "wrote: " + ", ".join(names) + "\n" + msg
        first = host[0]
        if show and first.lower().endswith(".png") and os.path.isfile(first):
            data, note = png_for_agent(first, show)
            if note:
                msg += "\nimage " + note
            if data:
                content.append({"type": "image", "data": base64.b64encode(data).decode("ascii"), "mimeType": "image/png"})
    return [text(msg)] + content, failed


def tool_inspect(args, job):
    p = get_str(args, "path", True)
    cwd = work_dir(args)
    _, mode = find_bob()
    arg, full = bob_path(p, cwd, mode)
    if not os.path.isfile(full):
        raise ToolError("%s: no such file" % full)
    code, out, err = run_bob(["inspect", arg], cwd, None, timeout_for(120), job)
    msg, failed = report(code, out, err)
    return [text(msg)], failed


HANDLERS = {"spec": tool_spec, "eval": tool_eval, "render": tool_render, "inspect": tool_inspect}


# ---------------------------------------------------------------------------------------------
# JSON-RPC over stdio

_write_lock = threading.Lock()
_jobs = {}
_jobs_lock = threading.Lock()


def send(msg):
    line = json.dumps(msg, separators=(",", ":"), ensure_ascii=False) + "\n"
    with _write_lock:
        sys.stdout.buffer.write(line.encode("utf-8"))
        sys.stdout.buffer.flush()


def log(s):
    sys.stderr.write("bob-mcp: %s\n" % s)
    sys.stderr.flush()


def server_meta():
    return {"io.modelcontextprotocol/serverInfo": {"name": "bob", "version": SERVER_VERSION}}


def result(rid, res):
    res.setdefault("resultType", "complete")
    res.setdefault("_meta", {}).update(server_meta())
    send({"jsonrpc": "2.0", "id": rid, "result": res})


def error(rid, code, message, data=None):
    e = {"code": code, "message": message}
    if data is not None:
        e["data"] = data
    send({"jsonrpc": "2.0", "id": rid, "error": e})


class Job:
    def __init__(self, rid, token):
        self.rid, self.token = rid, token
        self.cancelled, self.proc = False, None
        self.count, self.last = 0, time.monotonic()

    def progress(self):
        """A progress notification every 5 s, when the client asked for them, keeps long renders
        from hitting client timeouts that reset on progress."""
        if self.token is None:
            return
        now = time.monotonic()
        if now - self.last < 5 or self.cancelled:
            return
        self.last = now
        self.count += 1
        p = {"progressToken": self.token, "progress": self.count, "message": "bob is running"}
        send({"jsonrpc": "2.0", "method": "notifications/progress", "params": p})


def call_tool(job, params):
    rid = job.rid
    name = params.get("name")
    args = params.get("arguments") or {}
    try:
        if job.cancelled:
            return
        if not isinstance(args, dict):
            raise ToolError("arguments must be an object")
        content, failed = HANDLERS[name](args, job)
        res = {"content": content, "isError": failed}
    except Cancelled:
        return
    except ToolError as e:
        res = {"content": [text(str(e))], "isError": True}
    except Exception as e:  # a bug here should still reach the agent as a readable result
        log("tool %s failed: %r" % (name, e))
        res = {"content": [text("bob-mcp internal error: %r" % (e,))], "isError": True}
    finally:
        with _jobs_lock:
            _jobs.pop(rid, None)
    if not job.cancelled:
        result(rid, res)


def capabilities():
    return {"tools": {"listChanged": False}}


def handle(msg):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        error(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid Request")
        return
    method = msg.get("method")
    rid = msg.get("id")
    params = msg.get("params") or {}
    if not isinstance(method, str):
        if "id" in msg and ("result" in msg or "error" in msg):
            return  # a response to nothing we sent; ignore
        error(rid, -32600, "Invalid Request")
        return
    if "id" not in msg:  # notification
        if method == "notifications/cancelled":
            with _jobs_lock:
                job = _jobs.get(params.get("requestId"))
            if job:
                job.cancelled = True
        return
    if not isinstance(params, dict):
        error(rid, -32602, "params must be an object")
        return
    meta = params.get("_meta") or {}
    version = meta.get("io.modelcontextprotocol/protocolVersion") if isinstance(meta, dict) else None
    if version is not None and version not in SUPPORTED:
        error(rid, -32022, "Unsupported protocol version", {"supported": SUPPORTED, "requested": version})
        return
    if method == "initialize":
        asked = params.get("protocolVersion")
        result(
            rid,
            {
                "protocolVersion": asked if asked in LEGACY else LEGACY[0],
                "capabilities": capabilities(),
                "serverInfo": {"name": "bob", "title": "Bob", "version": SERVER_VERSION},
                "instructions": INSTRUCTIONS,
            },
        )
    elif method == "server/discover":
        result(
            rid,
            {
                "supportedVersions": SUPPORTED,
                "capabilities": capabilities(),
                "instructions": INSTRUCTIONS,
                "ttlMs": 3600000,
                "cacheScope": "public",
            },
        )
    elif method == "ping":
        result(rid, {})
    elif method == "tools/list":
        result(rid, {"tools": TOOLS, "ttlMs": 3600000, "cacheScope": "public"})
    elif method == "tools/call":
        if params.get("name") not in HANDLERS:
            error(rid, -32602, "Unknown tool: %s" % params.get("name"))
            return
        token = meta.get("progressToken") if isinstance(meta, dict) else None
        job = Job(rid, token)
        with _jobs_lock:
            _jobs[rid] = job
        try:
            threading.Thread(target=call_tool, args=(job, params), daemon=True).start()
        except RuntimeError:
            with _jobs_lock:
                _jobs.pop(rid, None)
            error(rid, -32603, "Unable to start tool worker")
    elif method in ("resources/list", "prompts/list"):
        key = method.split("/")[0]
        result(rid, {key: [], "ttlMs": 3600000, "cacheScope": "public"})
    else:
        error(rid, -32601, "Method not found: %s" % method)


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help", "--version"):
        print(__doc__.strip() if sys.argv[1] != "--version" else SERVER_VERSION)
        return
    cmd, mode = find_bob()
    log("bob is %s (%s); working directory %s" % (" ".join(cmd) if cmd else "NOT FOUND", mode, default_dir()))
    for line in iter(sys.stdin.buffer.readline, b""):
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            error(None, -32700, "Parse error")
            continue
        for m in msg if isinstance(msg, list) else [msg]:
            try:
                handle(m)
            except Exception as e:
                log("error handling message: %r" % (e,))
                if isinstance(m, dict) and "id" in m and m.get("method"):
                    error(m.get("id"), -32603, "Internal error")
    # stdin closed: stop any bob still running, then exit.
    with _jobs_lock:
        jobs = list(_jobs.values())
    for job in jobs:
        job.cancelled = True
        if job.proc and job.proc.poll() is None:
            stop(job.proc)


if __name__ == "__main__":
    main()
