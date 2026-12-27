"""Add recorded shake to a Cine Camera in Unreal's Sequencer. NOT RUN IN UNREAL YET: try it on a test sequence.

Set up once per shot:
  1. The move goes on a parent: put an Empty Actor (or a Camera Rig Rail/Crane) in the level and key the move on it.
  2. Attach the Cine Camera to that parent, with location and rotation 0, 0, 0.
  3. Add both to the Level Sequence. Leave the camera itself without a Transform track.

Then open the sequence, select the camera's row, and run in the Python console:

    import sys; sys.path.append(r"C:\\path\\to\\tools\\camera-shake")
    import unreal_shake
    unreal_shake.add("closeup", strength=0.6)

It adds a Transform track to the camera with one key per frame over the playback range and saves nothing.
Delete that track to go back to the clean move. It refuses a camera that already has a Transform track,
because adding shake there would push the camera along the world's axes instead of its own. Code: MIT.
"""
import sys
from pathlib import Path

import unreal

sys.path.append(str(Path(__file__).resolve().parent))
import shake  # noqa: E402

CHANNELS = ("x", "y", "z", "roll", "pitch", "yaw")  # Sequencer's order: Location X Y Z, Rotation X Y Z


def add(name, strength=1.0, position=None, speed=1.0, offset=0.0, fade_in=0.0, fade_out=0.0):
    editor = unreal.LevelSequenceEditorBlueprintLibrary
    seq = editor.get_current_level_sequence()
    if not seq:
        raise RuntimeError("Open a Level Sequence first")
    picked = editor.get_selected_bindings()
    if len(picked) != 1:
        raise RuntimeError(f"Select one camera row in Sequencer ({len(picked)} selected)")
    binding = picked[0]
    if binding.find_tracks_by_type(unreal.MovieScene3DTransformTrack):
        raise RuntimeError("This camera already has a Transform track. Move those keys to a parent actor first (see the top of this file)")

    rate = seq.get_display_rate()
    fps = rate.numerator / rate.denominator
    first, last = seq.get_playback_start(), seq.get_playback_end()  # the end frame is not played
    rows = shake.bake(name, fps, last - first, fade_in, fade_out, "unreal",
                      strength=strength, position=position, speed=speed, offset=offset)

    with unreal.ScopedEditorTransaction(f"Camera shake: {name}"):
        section = binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
        section.set_range(first, last)
        channels = section.get_all_channels()
        for r in rows:
            frame = unreal.FrameNumber(first + r["frame"])
            for channel, key in zip(channels, CHANNELS):
                channel.add_key(frame, r[key], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE,
                                unreal.MovieSceneKeyInterpolation.LINEAR)
    unreal.log(f"Camera shake '{name}' x{strength:g}: frames {first}-{last - 1} at {fps:g} fps")
    return section
