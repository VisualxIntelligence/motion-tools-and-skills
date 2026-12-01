# molecular-animation — notes

**Source:** [AmadeusBio-ai/Molecular_Animation](https://github.com/AmadeusBio-ai/Molecular_Animation) @ `14bf9e4` (24 Oct 2026). Apache-2.0, © 2026 AmadeusBio.ai ([LICENSE](LICENSE), [NOTICE](NOTICE)). Found through [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code). Copied 1 December 2026: two documents only.

## What the repo is

An open-source Python framework (`molanim`) and Blender 5.2 pipeline that turns a scientific brief and Protein Data Bank structures into an **honest** molecular film: proteins, membranes, ions and DNA moving by real physics (Brownian motion, normal modes, diffusion), rendered in Cycles, with a label pass that tags each beat as experimental or illustrative. It is built to be driven by Claude Code through Blender MCP (`/new-film path/to/brief.md`).

## What we copied, and why

| File | Why it is here |
|---|---|
| [`principles.md`](principles.md) | **The best short statement we have of how to make an explainer honest and beautiful at once.** A film explains one causal idea; evidence is part of the picture (label what is measured and what is illustrative, on screen); one coordinate source, many representations; motion with velocity continuity and no pops at beat boundaries; loops that repeat exactly; labels and colour accuracy; review on consecutive frames, not every 4th; write down how the film was reviewed |
| [`workflow.md`](workflow.md) | Brief → one-page understanding → storyboard → build → stills → stepped preview → final takes → delivery, with what to check at each gate |

**For our news explainers** this maps directly: "evidence level" becomes the on-screen distinction between real footage or data and a reconstruction or illustration; "review on consecutive frames" is the check that catches the one-frame jerk a contact sheet misses.

## The rest of the repo

The full pipeline is worth installing for a **science or health explainer** (a protein, a virus, a drug target): `pip install -r requirements.txt`, `python pipeline.py doctor`, then `pipeline.py new <name> --pdb <id>`. It needs Blender 5.2, an OptiX GPU and ffmpeg; the workstation has all three. Structures from the PDB are CC0; AlphaFold models are CC BY 4.0 (credit them).

Not copied: the framework, the pipeline, templates, case studies and media (9 MB).
