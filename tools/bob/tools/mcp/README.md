# Bob as an MCP server

`bob-mcp.py` lets any MCP client (Claude Desktop, Cursor, Claude Code, and others) use Bob as a
tool. It is one Python 3 file with no dependencies (Python 3.8 or newer, standard library only).
It speaks MCP over stdio and runs the `bob` command, so it works wherever `bob` works: natively on
Linux, through Docker on macOS and through WSL on Windows, as the installers set it up.

The installers (`tools/install.sh`, `tools/install.ps1`) put `bob-mcp.py` next to `bob` (in
`~/.local/bin`, or `%USERPROFILE%\.local\bin` on Windows) and print the Claude Code line below
with your paths filled in. They do not edit any client's config for you.

## Add it to your client

**Claude Code:**

```sh
claude mcp add -s user bob -- python3 ~/.local/bin/bob-mcp.py
```

On Windows: `claude mcp add -s user bob -- py -3 %USERPROFILE%\.local\bin\bob-mcp.py`.

**Claude Desktop:** Settings > Developer > Edit Config opens `claude_desktop_config.json`. Add:

```json
{
  "mcpServers": {
    "bob": {
      "command": "python3",
      "args": ["/Users/you/.local/bin/bob-mcp.py"],
      "env": { "BOB_MCP_DIR": "/Users/you/Documents/bob" }
    }
  }
}
```

On Windows use `"command": "py", "args": ["-3", "C:\\Users\\you\\.local\\bin\\bob-mcp.py"]`.
Restart Claude Desktop after saving.

**Cursor:** the same `mcpServers` block, in `~/.cursor/mcp.json` (all projects) or
`.cursor/mcp.json` in a project.

Use full paths: desktop apps do not expand `~` and start with a short `PATH`. The server looks for
`bob` on `PATH`, then in `~/.local/bin`; set `"BOB": "/path/to/bob"` in `env` if it is elsewhere.
On macOS it also adds the usual Docker folders (`/usr/local/bin`, `/opt/homebrew/bin`,
`~/.orbstack/bin`) to the `PATH` it gives `bob`.

## Tools

| Tool | Arguments | Returns |
| --- | --- | --- |
| `spec` | optional `topic` (`materials`, `scene`, `anim`, `sculta`, `cli`, `all`) | the language reference (`bob spec`) |
| `eval` | `script`, optional `out` (list of `.glb`/`.stl`/`.obj`), `scene`, `cwd` | the compact JSON report for every part, with any warnings (such as parts that almost touch) |
| `render` | `script`, `out` (`.png`/`.gif`/`.y4m`), optional `preview`, `size` (`WxH`), `spp`, `frames`, `show`, `cwd` | the written paths, the part report and, for PNG, the picture itself |
| `inspect` | `path` (`.stl`/`.obj`), optional `cwd` | the checks for an existing mesh |

- Scripts go to `bob eval --json` on stdin, so no script files are needed.
- Errors from Bob (a syntax error, a render that is too large) come back as tool results marked
  as errors, which the agent reads and fixes.
- `render` sends PNGs back as images, shrunk to about 512 pixels wide (`show` sets the width, 0
  sends none), since a picture costs the agent many tokens; the file on disk keeps its full size.
  `preview: true` renders 400 pixels wide at 8 samples, to check a scene's composition quickly.
  For animations it shows the first frame.
- `eval` without `scene` exports only the last part, as `bob eval --out` does.

## Paths

Relative paths (outputs, and textures or HDRIs a script names) are resolved against `cwd`. When
`cwd` is not given, it is `BOB_MCP_DIR` if set, else the folder the client started the server in.
Desktop apps start it in `/` or in their own install folder, so the server then uses `~/bob-mcp`.
Results always give full paths. Folders for outputs are created as needed.

Paths inside `cwd` reach Bob as relative paths, which work through Docker and WSL too. On Windows,
other absolute paths are converted for WSL (`D:\renders\a.png` becomes `/mnt/d/renders/a.png`).
On macOS, files outside your home folder and `cwd` are not visible to the Docker container.

## Settings

| Variable | Default |
| --- | --- |
| `BOB` | `bob` on `PATH`, then `~/.local/bin/bob` (`bob.cmd` on Windows) |
| `BOB_MCP_DIR` | the server's starting folder, or `~/bob-mcp` |
| `BOB_MCP_TIMEOUT` | 120 s for `eval` and `inspect`, 900 s for `render` |

A run that passes the time limit, or that the client cancels, is stopped. While Bob runs, the server
sends a progress notification every 5 seconds to clients that ask for them, which keeps clients
that reset their timeout on progress from giving up on long renders.

## Protocol

MCP over stdio, newline-delimited JSON-RPC 2.0. The server speaks both the stateless 2026-07-28
revision (`server/discover`, version in each request's `_meta`) and the `initialize` handshake
of 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05. It handles `tools/list`, `tools/call`,
`ping`, `notifications/cancelled` and progress.

## Test

```sh
python3 tools/mcp/test_mcp.py      # -v prints every message
```

It starts the server, lists the tools and calls each one with real scripts (a syntax error, the
near-miss warning, exports, renders, a timeout, a cancel), and checks the Windows path handling.
It uses `$BOB`, or `bob` on `PATH`, or `dist/bob-linux-x86_64`. `bench/tests.sh` runs it too.
