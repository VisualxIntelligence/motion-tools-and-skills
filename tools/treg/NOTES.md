# treg — notes

**Source:** [superdesigndev/treg](https://github.com/superdesigndev/treg) @ `3e9d080` (16 December 2026); prices from its catalog files (`src/treg/catalog/*.yaml`) at that commit. Apache-2.0 with Additional Terms (no hosted, managed or embedded service for third parties without written permission), © 2026 Superdesign Dev Pty Ltd. Read 16 December 2026. **Nothing copied.** The skills are in [`../../skills/treg-skills/`](../../skills/treg-skills/NOTES.md). The full gateway notes (MCP tools, routing, self-hosting) are in agentic-tools-and-skills `tools/treg`.

## What it does

One treg account and token reach image, video, voice and music models from many vendors, paid per call from one prepaid balance. treg adds each vendor's key on its own server. For motion work it is a second route to the models we otherwise reach through Higgsfield, ElevenLabs or Fal.ai, plus a few we don't have elsewhere.

**Video** (text-to-video, image-to-video, video-to-video):
- ByteDance Seedance 2.5 (reAPI, PiAPI, OpenRouter), 2.0, 2.0 Fast/Mini, 1.5 Pro
- Google Veo 3.1, Veo 3.1 Fast and Lite
- Kling v3.0 Pro and Standard, Kling O1
- Alibaba Wan 3.0 and Wan 3.0 Prime, Wan 2.6/2.7; HappyHorse 1.0/1.1
- Runway Aleph 2.0 (edits an existing clip) and Gen-4.5
- OpenAI Sora 2 Pro
- MiniMax Hailuo 2.3 and H3
- FLUX.3 Video
- Grok Imagine Video 1.5
- HeyGen Avatar IV (lip-sync from a still)
- About 66 more video models through Replicate, among them Leonardo Motion 2.0, Luma modify-video, Wan 2.7 reference-to-video and MiniMax video-01-director

**Video finishing:**
- **FLUX Video Upscale**
- **Gemini 3.8 Flash video understanding**, about $0.10 a call: an automatic second pair of eyes on a rendered film (timing, legibility, glitches)

**Images:**
- GPT Image 2 and 2.5
- Gemini 3 Pro Image (Nano Banana Pro), Nano Banana 2, 2.1 and 3
- Seedream
- MiniMax image-01
- FLUX (schnell, dev, pro, Kontext), Ideogram and Recraft through Replicate (about 58 image models)

**Voice and music:**
- **Fish Audio S2.1 Pro**: text-to-speech at about $15 per million bytes of text, free private voice cloning, and a public voice library
- **MiniMax Speech 2.8 HD and Turbo**: about $1 per 10,000 characters for HD, with word-level subtitle timing
- **Gemini 3.8 Flash TTS**: about $0.05 for roughly 3.7 minutes
- **Google Lyria 3.5** (about $0.08 a track) and **Lyria 3 Clip** (about $0.04): music beds

**Footage and publishing:**
- **DansUGC**: search and license real UGC reaction clips
- **Postiz**: schedule posts and read analytics. The account already has the Postiz plugin.

**Hosting reference files: `treg host <file>`.** Video and image APIs take reference images, voice clips and videos only as public URLs that their servers download. `treg host` uploads a local file and returns a short-lived URL ending in the right extension (`.png`, `.mp3`, `.mp4`). The URL is unguessable and served with no listing, and uploads have a daily quota. Images, audio and video are accepted; SVG is refused.

## Prices to plan with

Listed provider rates at `3e9d080`. Check with `treg catalog get <id>` before a run, because routes change.

| Model | Listed price |
|---|---|
| Seedance 2.5 (reAPI) | about $0.12/s at 480p, $0.27/s at 720p, $0.46/s at 1080p of output; failed or moderated jobs refunded. A job with automatic length reserves 30 s ($3.56 / $8.00 / $13.86) until it settles |
| Kling v3.0 Pro | $0.168 per second with audio |
| Runway Aleph 2.0 | $0.28 per second |
| Sora 2 Pro, 1080p | $0.50 per second |
| HeyGen Avatar IV | $0.05 per second |
| Lyria 3.5 / Lyria 3 Clip | $0.08 / $0.04 per track |
| Gemini 3.8 Flash video understanding | about $0.10 per call |

treg states it adds no markup. The generation charge is **reserved** when the job starts and settled when it finishes.

## When to use it

- A model we can't reach through the connected apps (Runway Aleph, Sora 2 Pro, FLUX Video Upscale, Lyria, Gemini video understanding), or a one-off test without another subscription.
- Automated QA of a finished film with Gemini video understanding.
- **Not for** work Higgsfield or ElevenLabs already covers on credits we have. Compare the price first.
- **Avoid the "Less Restriction" Seedance routes** for client or broadcast work. They are content-filter-relaxed reseller routes.

## Setup

```bash
curl -fsSL https://treg.to/install.sh | sh
treg login
treg catalog search "image to video with audio"
treg catalog get openrouter.x.kwaivgi-kling-v3-0-pro      # price table and a ready call line
treg host ./frame_001.png                                  # public URL for a reference frame
```

- **MCP:** `https://treg.to/mcp/` carries the media models. The claude.ai connector surface `https://treg.to/mcp/v2/` **leaves out image, video and audio generation**.
- **Auth:** one treg token. Vendor keys stay on treg's server.
- **Data:** prompts, reference files and outputs pass through treg and the vendor. Hosted references expire.

## Limits

- Video download URLs from some vendors expire (MiniMax after about 9 hours), so download straight away.
- Async jobs: poll with the tool treg names. A 202 that is still pending may still charge, so don't retry it.

**Not tested here.** No account was created and nothing was generated.
