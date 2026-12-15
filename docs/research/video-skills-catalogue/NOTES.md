# The 662-skill video catalogue: what we haven't reviewed yet

**Source:** the catalogue inside [zhenbai123/GPT-code-video-skills](https://github.com/zhenbai123/GPT-code-video-skills) @ `ef323ef` (12 Dec 2026, MIT), itself a snapshot (11 Dec 2026) of [zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) and the [Agent Skills Hub](https://agentskillshub.top/best/claude-video-skills/) benchmark. Compiled 15 December 2026. Only names, star counts, licences and test results are listed here; nothing else is copied. Star counts are from the snapshot.

**Why this page exists:** to pick the next surveys from evidence instead of from whatever list turns up. Of the catalogue's 662 repos, **about 30 are already linked somewhere in this repo**; 632 are not. "Linked" was checked by matching GitHub URLs, so a few we know by another name may show as unreviewed.

## The head-to-head test

The hub gave 16 skills the same job in one sandbox: a 15-second app promo, five fixed lines, 1920×1080 at 30 fps, no paid video, image or voice keys. All 16 passed the four checks and kept the text readable, so the differences are speed, sound and look. "Close to no skill" means the film looked like what the agent makes with no skill installed. A no-skill baseline passed everything in 4.4 minutes.

| # | Repo | Sound | Look | Time | Here? |
|---:|---|---|---|---:|---|
| 1 | [vincentsch/explainroo](https://github.com/vincentsch/explainroo) | yes | its own look | 2.0 min |  |
| 2 | [wshuyi/remotion-video-skill](https://github.com/wshuyi/remotion-video-skill) | no | close to no skill | 3.4 min |  |
| 3 | [vibe-motion/skills](https://github.com/vibe-motion/skills) | yes | its own look | 4.4 min |  |
| 4 | [remotion-dev/skills](https://github.com/remotion-dev/skills) | no | close to no skill | 4.5 min | yes |
| 5 | [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) | no | its own look | 4.7 min |  |
| 6 | [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | yes | close to no skill | 5.5 min | yes |
| 7 | [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) | no | close to no skill | 5.6 min |  |
| 8 | [hypit-ai/hypit](https://github.com/hypit-ai/hypit) | yes | close to no skill | 6.5 min |  |
| 9 | [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) | yes | its own look | 6.5 min | yes |
| 10 | [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | yes | close to no skill | 7.0 min | yes |
| 11 | [howseen-ai/claude-motion-design](https://github.com/howseen-ai/claude-motion-design) | yes | its own look | 7.9 min | yes |
| 12 | [feitangyuan/onetake](https://github.com/feitangyuan/onetake) | yes | its own look | 8.5 min |  |
| 13 | [calesthio/OpenMontage](https://github.com/calesthio/OpenMontage) | no | its own look | 8.6 min | yes |
| 14 | [op7418/guizang-product-video-skill](https://github.com/op7418/guizang-product-video-skill) | yes | its own look | 8.6 min |  |
| 15 | [echris6/motion-video-kit](https://github.com/echris6/motion-video-kit) | no | its own look | 21.8 min |  |
| 16 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | no | its own look | 23.5 min | yes |

What it suggests for us: a skill earns its place by **a fixed look or a proven shot recipe**, not by making a simple promo possible. HyperFrames was the slowest (23.5 min) but kept its own look; explainroo was the fastest with sound and a distinct look.

## Biggest unreviewed repos, by category

"Benchmarked" means it was one of the 16 above. "Caution" is the hub's own grade (22 of 662 carry it); check scripts before running any of those. "(none stated)" means no licence was detected: notes only, never copy.

### Frameworks and general toolkits (114 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [hypit-ai/hypit](https://github.com/hypit-ai/hypit) | 33,207 | (none stated) | yes |  |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | 19,640 | Apache-2.0 |  |  |
| [bangtutorial/bang-motion](https://github.com/bangtutorial/bang-motion) | 3,709 | MIT |  |  |
| [NarratorAI-Studio/narrator-ai-cli-skill](https://github.com/NarratorAI-Studio/narrator-ai-cli-skill) | 3,481 | MIT |  |  |
| [digitalsamba/agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit) | 3,006 | MIT |  |  |
| [vibe-motion/skills](https://github.com/vibe-motion/skills) | 2,704 | (none stated) | yes |  |
| [voyager-so/vork](https://github.com/voyager-so/vork) | 2,593 | (none stated) |  |  |
| [JDhruv14/line-art-animation](https://github.com/JDhruv14/line-art-animation) | 1,634 | MIT |  |  |

### Promo and product demos (116 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [feitangyuan/onetake](https://github.com/feitangyuan/onetake) | 5,146 | (none stated) | yes |  |
| [echris6/motion-video-kit](https://github.com/echris6/motion-video-kit) | 1,514 | MIT | yes |  |
| [op7418/guizang-product-video-skill](https://github.com/op7418/guizang-product-video-skill) | 1,006 | AGPL-3.0 | yes |  |
| [talsiach/take-one](https://github.com/talsiach/take-one) | 549 | MIT |  |  |
| [Kianzzz/xilo-opus-video](https://github.com/Kianzzz/xilo-opus-video) | 488 | MIT |  |  |
| [geekjourneyx/hyperframes-motion-director](https://github.com/geekjourneyx/hyperframes-motion-director) | 487 | AGPL-3.0 |  |  |
| [Jane-xiaoer/paper-collage-ad-codex](https://github.com/Jane-xiaoer/paper-collage-ad-codex) | 429 | MIT |  |  |
| [aaitor/skill-video-studio](https://github.com/aaitor/skill-video-studio) | 413 | MIT |  |  |

### Explainers (112 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [EverMind-AI/Raven](https://github.com/EverMind-AI/Raven/tree/HEAD/skills/git-story-film) | 6,476 | Apache-2.0 |  |  |
| [HeyChengC/vibe-knowledge-film](https://github.com/HeyChengC/vibe-knowledge-film) | 1,939 | (none stated) |  |  |
| [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) | 1,791 | MIT |  |  |
| [vincentsch/explainroo](https://github.com/vincentsch/explainroo) | 1,643 | MIT | yes |  |
| [HeyChengC/wallstreet-explainer](https://github.com/HeyChengC/wallstreet-explainer) | 1,542 | (none stated) |  |  |
| [adithya-s-k/manim_skill](https://github.com/adithya-s-k/manim_skill) | 1,434 | MIT |  |  |
| [GTKottman/mortiflix-oss](https://github.com/GTKottman/mortiflix-oss) | 721 | AGPL-3.0 |  |  |
| [hi-nikola/hand-drawn-explainer-video-nikola](https://github.com/hi-nikola/hand-drawn-explainer-video-nikola) | 537 | Apache-2.0 |  |  |

### Editing and post (76 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline) | 3,805 | Apache-2.0 |  |  |
| [0xsline/OpenChatCut](https://github.com/0xsline/OpenChatCut) | 3,589 | AGPL-3.0 |  |  |
| [Agentchengfeng/chengfeng-videocut-skills](https://github.com/Agentchengfeng/chengfeng-videocut-skills) | 3,316 | Apache-2.0 |  |  |
| [JimLiu/baocut](https://github.com/JimLiu/baocut) | 1,981 | (none stated) |  |  |
| [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) | 1,783 | (none stated) | yes |  |
| [pireel/pireel](https://github.com/pireel/pireel) | 1,575 | AGPL-3.0 |  |  |
| [Vibha-Ramprakash/claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) | 1,489 | (none stated) |  |  |
| [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | 1,292 | MIT |  |  |

### Shorts and social (92 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director) | 11,272 | MIT |  |  |
| [artemnovitckii/claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) | 2,498 | MIT |  |  |
| [adunext/adu-motion-video](https://github.com/adunext/adu-motion-video) | 1,211 | MIT |  |  |
| [lumtekvn/lumreels](https://github.com/lumtekvn/lumreels) | 735 | (none stated) |  |  |
| [fendouai/ViralForge](https://github.com/fendouai/ViralForge) | 582 | Apache-2.0 |  |  |
| [hassancs91/claude-faceless-shorts-creator](https://github.com/hassancs91/claude-faceless-shorts-creator) | 443 | MIT |  |  |
| [Yuuhann1999/agent-storyboard](https://github.com/Yuuhann1999/agent-storyboard) | 411 | MIT |  |  |
| [soyenriquerocha/editor-pro-max](https://github.com/soyenriquerocha/editor-pro-max) | 324 | (none stated) |  |  |

### Motion graphics and logos (42 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) | 5,899 | MIT | yes |  |
| [nolangz/pixel2motion](https://github.com/nolangz/pixel2motion) | 2,789 | MIT |  |  |
| [WoYun520/gif-factory](https://github.com/WoYun520/gif-factory) | 2,210 | MIT |  |  |
| [pyang5166/gbro-collage-broll](https://github.com/pyang5166/gbro-collage-broll) | 2,134 | MIT |  |  |
| [cclank/lanshu-animated-architecture-diagram](https://github.com/cclank/lanshu-animated-architecture-diagram) | 1,077 | MIT |  |  |
| [ythx-101/live-panel-skill](https://github.com/ythx-101/live-panel-skill) | 885 | MIT |  |  |
| [lazypay/Archscribe](https://github.com/lazypay/Archscribe) | 397 | MIT |  |  |
| [deenukhan/animation-styles](https://github.com/deenukhan/animation-styles) | 389 | MIT |  |  |

### Stories and animation (38 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [gnipbao/story-to-handdrawn-video](https://github.com/gnipbao/story-to-handdrawn-video) | 2,607 | MIT |  |  |
| [edenfunf/reelmimic](https://github.com/edenfunf/reelmimic) | 2,108 | MIT |  |  |
| [ffroliva/gflow-cli](https://github.com/ffroliva/gflow-cli) | 2,108 | MIT |  |  |
| [JamesDimachkie/make-the-film](https://github.com/JamesDimachkie/make-the-film) | 789 | Apache-2.0 |  |  |
| [Lanqiao-Luca/ai-video-marker](https://github.com/Lanqiao-Luca/ai-video-marker) | 672 | MIT |  |  |
| [lemomo-ai/lemo-animi](https://github.com/lemomo-ai/lemo-animi) | 539 | (none stated) |  |  |
| [kelano86/what-if-animation](https://github.com/kelano86/what-if-animation) | 470 | MIT |  |  |
| [mromidev/claude-blender-skills](https://github.com/mromidev/claude-blender-skills) | 355 | MIT |  |  |

### Music videos (21 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [EGSECDA/vocaloid-style-mv-pipeline](https://github.com/EGSECDA/vocaloid-style-mv-pipeline) | 340 | MIT |  |  |
| [Joker-chichi/claude-mv-skill](https://github.com/Joker-chichi/claude-mv-skill) | 294 | (none stated) |  |  |
| [10291124jcjc-dotcom/ancient-rap-battle](https://github.com/10291124jcjc-dotcom/ancient-rap-battle) | 262 | MIT |  |  |
| [Rain-dust/paper-vinyl](https://github.com/Rain-dust/paper-vinyl) | 159 | MIT |  |  |
| [lintsinghua/paint-mv-skills](https://github.com/lintsinghua/paint-mv-skills) | 113 | (none stated) |  |  |
| [ledbetterljoshua/functional-emotions-video](https://github.com/ledbetterljoshua/functional-emotions-video) | 83 | MIT |  |  |
| [SyanChen7/dancing-notes](https://github.com/SyanChen7/dancing-notes) | 44 | MIT |  |  |
| [archerzjp-dev/lyric-mv-kit](https://github.com/archerzjp-dev/lyric-mv-kit) | 42 | MIT |  |  |

### Avatars (11 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [cclank/lanshu-create-ai-presenter-video](https://github.com/cclank/lanshu-create-ai-presenter-video) | 3,126 | MIT |  |  |
| [heygen-com/skills](https://github.com/heygen-com/skills) | 602 | MIT |  |  |
| [Upload-Post/avatar-mix](https://github.com/Upload-Post/avatar-mix) | 142 | MIT |  |  |
| [Kanvis-chen/kanvis-video](https://github.com/Kanvis-chen/kanvis-video) | 61 | MIT |  |  |
| [0xMomo-NGClubs/ai-digital-human](https://github.com/0xMomo-NGClubs/ai-digital-human) | 45 | MIT |  |  |
| [GTAI-1/vids-mcp](https://github.com/GTAI-1/vids-mcp) | 30 | (none stated) |  |  |
| [AgriciDaniel/lipnardo](https://github.com/AgriciDaniel/lipnardo) | 26 | (none stated) |  |  |
| [zlong6943-commits/football-prediction-avatar-video](https://github.com/zlong6943-commits/football-prediction-avatar-video) | 9 | (none stated) |  |  |

### Scripts and learning (10 not yet reviewed)

| Repo | Stars | Licence | Benchmarked | Hub grade |
|---|---:|---|---|---|
| [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) | 2,323 | MIT |  |  |
| [eternityspring/reelbench-skills](https://github.com/eternityspring/reelbench-skills) | 1,283 | Apache-2.0 |  |  |
| [gnipbao/minimax-h3-video-reverse-skill](https://github.com/gnipbao/minimax-h3-video-reverse-skill) | 360 | MIT |  |  |
| [wyuzhi/qisi-video-remix](https://github.com/wyuzhi/qisi-video-remix) | 204 | MIT |  |  |
| [adityaarsharma/youtube-marketing-skills](https://github.com/adityaarsharma/youtube-marketing-skills) | 100 | MIT |  |  |
| [wocha-xiaoli/video-shot-analysis-feishu](https://github.com/wocha-xiaoli/video-shot-analysis-feishu) | 50 | MIT |  |  |
| [liuliu-66-create/ll-video-decomposer](https://github.com/liuliu-66-create/ll-video-decomposer) | 27 | MIT |  |  |
| [chenmisss/laoxu-video-script](https://github.com/chenmisss/laoxu-video-script) | 18 | MIT |  |  |

## Suggested next surveys

1. **The unreviewed benchmark entries:** explainroo, vibe-motion/skills, onetake, motion-video-kit, guizang-product-video-skill (AGPL-3.0: notes only), Barty-Bart/motion-graphics, diffusionstudio/lottie, hypit.
2. **The two biggest frameworks:** nexu-io/openmotion (reference video → editable motion, Apache-2.0) and hypit-ai/hypit (no licence stated).
3. **Explainer and story skills close to our news work:** EverMind-AI/Raven, Moh4696/cinematic-skill, adithya-s-k/manim_skill, kaomei/stickman-video-director (by the author of [`skills/explainer-video`](../../../skills/explainer-video/NOTES.md)).

To regenerate the list against a newer catalogue, match its `repo_full_name` fields against every `github.com/<owner>/<repo>` link in the repo's Markdown.
