# FreeMoCap — notes

**Source:** [freemocap/freemocap](https://github.com/freemocap/freemocap) @ `18901a2` (11 November 2026). **AGPL-3.0**: use it as a program, and never copy its code here or into a client tool. Read 27 December 2026. **Nothing copied.** What you record with it is yours.

## What it does

Motion capture with ordinary webcams and no suit. Two or more cameras film a person; it finds the body in each picture and works out the 3D movement. Out come data files and, through Blender, an **FBX or BVH** skeleton.

## When to use it

- **A specific action no library has:** a bricklayer's hands, someone reading a drawing, a presenter's gesture.
- **Client and paid work.** The usual video-to-motion research models depend on SMPL-X, which is non-commercial. This route doesn't.
- **Not for a walk, a run or a wave.** Mixamo has those already.
- **Not from existing footage.** It needs several cameras filming at once, set up and calibrated. One phone clip won't do.

## What you need

| | |
|---|---|
| Cameras | Two is the minimum. Upstream suggests three or four for general use. Same model, 720p, at least 30 fps |
| Settings | Exposure, focus and white balance fixed by hand. Automatic exposure spoils the calibration |
| Calibration | A printed ChArUco board on something rigid. Do it again if any camera is bumped |
| Room | Even light, plain background, cameras spread round the person and slightly above |
| USB | Spread cameras over separate USB controllers, or they drop frames |
| Computer | NVIDIA GPU on Windows or Linux; CPU works, slowly |

```bash
pip install "freemocap[cuda]"        # Python 3.11; or freemocap[cpu]. The plain package has no tracker
```

The `main` branch on GitHub is an alpha of version 2 with developer setup steps. The notes below come from its guides.

## Using it

1. Record the calibration board, then the action, without moving the cameras.
2. In the processing settings choose **MediaPipe** as the detector.
3. Turn on Blender export. The FBX and BVH land in the recording's `3d_models` folder.
4. Clean up feet and hands in Blender, then retarget to the character.

**Choose MediaPipe, not RTMPose.** In this version Blender export only works with MediaPipe. RTMPose gives you 3D data but no FBX.

**Without Blender:** the MediaPipe body points (33 per frame, in millimetres, Z up) can feed [`mixamo-retarget`](../mixamo-retarget/NOTES.md), which wants 24 joints in metres, Y up. That page describes the mapping. Nobody has written the converter yet.

For a character to put it on, see [`mpfb`](../mpfb/NOTES.md) with the `mixamo` rig.

## Limits

- Cameras are synchronised in software. Upstream says to keep takes under 30 minutes.
- Fingers, crossed arms and anything hidden from all cameras will need fixing by hand.
- Filming staff for motion data is still filming people: get their agreement.

**Not tested here:** it needs cameras and a person.
