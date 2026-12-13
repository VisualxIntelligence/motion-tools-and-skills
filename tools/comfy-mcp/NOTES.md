# Comfy MCP — notes

**Source:** [Comfy-Org/comfy-mcp](https://github.com/Comfy-Org/comfy-mcp) @ `3859d10` (11 Dec 2026), version 0.12.0, and the Comfy MCP page and docs (comfy.org/mcp, docs.comfy.org/agent-tools/mcp), read 13 December 2026. **Dual-licensed: AGPL-3.0-or-later, or a commercial licence from Comfy Org.** **Nothing copied:** install with pip, or connect the cloud server.

## What it does

Comfy Org's official MCP server for driving ComfyUI from an agent. There are two ways in, and most clients can use both at once:

| | Local (`comfy-mcp`) | Cloud |
|---|---|---|
| Runs on | Your ComfyUI, your GPU | Comfy Cloud GPUs |
| Sees | Your installed models, custom nodes and VRAM | Comfy Cloud's catalogue, plus partner APIs |
| Account | None | A Comfy Cloud **subscription** (a credit top-up alone does not run generations) |
| Connect | `pip install comfy-mcp` | Custom connector `https://cloud.comfy.org/mcp`, OAuth or API key |

**Local tools:** `server_info`, `launch_comfyui`, `stop_comfyui`, `run_workflow`, `validate_workflow`, `job_status`, `wait_for_job`, `watch_job`, `fetch_outputs`, `search_templates`, `fetch_template`, `search_nodes`, `get_node`, `list_nodes`, `search_models`. The cloud set adds `run_template`, `submit_workflow`, `partner_generate` and `get_output`.

## When to use it

- Letting Claude run, validate and batch our ComfyUI workflows on the 4090 and 3090: the pi-H3 video workflows in [`../comfyui-piflow/`](../comfyui-piflow/NOTES.md), RIFE in [`../frame-interpolation/`](../frame-interpolation/NOTES.md), Depth Anything in [`../depth-anything/`](../depth-anything/NOTES.md).
- Finding a template or node by description instead of by hand.
- The cloud server, when the workstation is busy or a model needs more VRAM than we have.

## Setup (local)

```bash
pip install "comfy-cli>=1.14.0" comfy-mcp
comfy install          # a ComfyUI workspace, if you don't have one
comfy launch
claude mcp add comfy-mcp -e COMFY_BIN=/path/to/venv/bin/comfy -- comfy-mcp
```

`COMFY_BIN` is only needed when `comfy` is not on the path (on Windows, point it at `...\Scripts\comfy.exe` in the venv).

## Cautions

- **Models keep their own licences**, separate from ComfyUI (GPL-3.0) and Comfy MCP (AGPL). Several video and depth checkpoints are non-commercial; see the notes linked above.
- `launch_comfyui` and `stop_comfyui` start and stop the server: don't let an agent stop a ComfyUI someone else is rendering on.
- **AGPL:** using it is unaffected; embedding a modified Comfy MCP in a hosted service needs its source published or Comfy Org's commercial licence.

**Not tested here.** Licence, `pyproject.toml` and docs read; nothing installed.
