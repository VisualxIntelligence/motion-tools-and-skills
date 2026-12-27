# GNM (Google) — notes

**Source:** [google/GNM](https://github.com/google/GNM) @ `69a73d4` (21 Dec 2026). Apache-2.0. Read 23 December 2026. **Nothing copied:** it installs from the repo with pip, and the models download on first use from Hugging Face or Kaggle.

## What it does

Google's **3D model of people as numbers**: change a few sliders and get a new head, face or whole body as a clean mesh. Upstream releases it for commercial use. SMPL-X, the usual body model in research, needs a paid licence for that.

- **GNM Head:** skin, eyeballs, teeth and tongue in one mesh of 17,821 points, with 253 identity and 383 expression controls. It can also be asked for by label ("happy", "surprise").
- **GNM Body** (preview, 21 Dec 2026): body, head and hands in one 37,105-point mesh with a 64-joint skeleton. Exports to OBJ through `trimesh`.
- **GNM Head Prediction** (17 Dec 2026): a photo or an ordinary video → a moving 3D head, and that motion as 68 standard OpenXR face values that can drive another character.

## When to use it

- **Anonymous people in 3D explainers**: crowds, passengers, workers, a medical or ergonomic figure, with no licence to clear and nobody recognisable.
- **Face capture from a phone video** for an original character, which nothing else here does. Body motion is a separate job: see [`../mixamo-retarget/`](../mixamo-retarget/NOTES.md).
- **Not for finished, photoreal people.** You get a bare mesh: no hair, clothes or skin texture. MetaHuman in Unreal is far ahead for that, and [`../mpfb/`](../mpfb/NOTES.md) makes dressed, rigged people for the middle distance.
- **Not for body motion.** GNM Body has no video-to-motion tool yet, and no trained correction for bent joints, so hard poses will look rubbery.

**Newsroom rule:** don't fit it to a real person's face and then animate it. Use sampled, invented identities, and label the result as an illustration.

## Setup

Python 3.12 or 3.13.

```bash
git clone https://github.com/google/GNM.git && cd GNM
pip install -e .                  # shapes only (NumPy)
pip install -e ".[predict-all]"   # photo and video fitting, with rendering
```

- **Windows** is supported and tested upstream. Rendering needs LLVM: `mamba install -c conda-forge libllvm-c19`.
- **Downloads:** the large face models are about 1.6 GB and 1.9 GB; a 33 MB light version exists for landmarks.
- **Into Blender:** export OBJ for a still pose. For animation, write the vertices per frame as shape keys or a point cache; upstream ships no Blender add-on.
- **Into Unreal:** the 68 OpenXR values are not the 52 ARKit ones that MetaHuman and Live Link expect, so they need a mapping table.

## Limits

- The body model is a preview, and the prediction suite is days old.
- Upstream says its scans were collected with consent.

**Not tested here.** The model files sit on Hugging Face, which this session cannot reach.
