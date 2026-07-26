import subprocess
import sounddevice as sd
import numpy as np
import sys
import platform
import math
from select_options import Select

if __name__ != "__main__" and __name__ != "main":
    raise RuntimeError("This script is intended to be run as a standalone program, not imported as a module.")

_sample_counter = 0

def callback(indata, outdata, frames, time, status):
    global _sample_counter
    if status:
        print(status, file=sys.stderr)
    t = np.arange(frames) + _sample_counter
    phase_base = (t * PHASE_INC) % 1.0
    modulation_base = 1.0 + MODULATION_DEPTH * np.sin(2 * np.pi * phase_base)

    # lower phase freq at 1/sqrt(golden ratio) of the frequency
    phase_low = (t * PHASE_INC_LOW) % 1.0
    modulation_low = 1.0 + MODULATION_DEPTH * np.sin(2 * np.pi * phase_low)

    phase_high = (t * PHASE_INC_HIGH) % 1.0
    modulation_high = 1.0 + MODULATION_DEPTH * np.sin(2 * np.pi * phase_high)

    modulation = modulation_base * modulation_low * modulation_high

    # --no-multi
    if "--no-multi" in sys.argv:
        modulation = modulation_base

    outdata[:] = indata * modulation[:, np.newaxis] * 0.95
    _sample_counter += frames

def main():
    if platform.system() != "Darwin":
        print("This script is only supported on macOS.")
        return
    global BASE_MOD_FREQ, MODULATION_DEPTH, PHASE_INC, PHASE_INC_LOW, PHASE_INC_HIGH

    choice=Select(["Focus (16Hz)", "Relax (8Hz)", "Meditation (6Hz)", "Sleep (.5Hz)"], prompt="What are you using this for?").run()
    match choice:
        case "Focus (16Hz)":
            BASE_MOD_FREQ = 16.0
        case "Relax (8Hz)":
            BASE_MOD_FREQ = 8.0
        case "Meditation (6Hz)":
            BASE_MOD_FREQ = 6.0
        case "Sleep (.5Hz)":
            BASE_MOD_FREQ = 0.5
        case _:
            BASE_MOD_FREQ = 16.0 # Default to focus
    # https://brainfm.helpscoutdocs.com/article/16-science
    MODULATION_DEPTH = 0.3 # 0.25 to 0.35 https://focusfast.org/focus/is-brain-fm-worth-it
    PHASE_INC = BASE_MOD_FREQ / 48000
    PHASE_INC_LOW = PHASE_INC / math.sqrt((1+math.sqrt(5))/2)
    PHASE_INC_HIGH = PHASE_INC * math.sqrt((1+math.sqrt(5))/2)

    try:
        subprocess.run(["SwitchAudioSource"], capture_output=True, text=True)  # Ensure SwitchAudioSource is available
    except FileNotFoundError:
        print("SwitchAudioSource not found. Install it using Homebrew: `brew install switchaudio-osx`.")
        return

    device = subprocess.run(["SwitchAudioSource", "-c"], capture_output=True, text=True).stdout.replace("\n", "")

    devices = subprocess.run(["SwitchAudioSource", "-a"], capture_output=True, text=True).stdout.split("\n")
    blackhole_device = [d for d in devices if "BlackHole" in d]
    if not blackhole_device:
        print("BlackHole not found. Install it blackhole according to its instructions: https://github.com/ExistentialAudio/BlackHole#installation-instructions or run `brew install blackhole-2ch` followed by a system restart.")
        return
    blackhole_device = blackhole_device[0]
    print(f"Using BlackHole device: {blackhole_device}")

    try:
        _ = subprocess.run(["SwitchAudioSource", "-s", blackhole_device], capture_output=True, text=True)
        with sd.Stream(
            device=(blackhole_device, device),
            samplerate=48000,
            blocksize=512,
            dtype='float32',
            channels=2,
            callback=callback
        ):
            print("Press Ctrl+C to stop the stream")
            while True:
                sd.sleep(1000)
    except ValueError as e:
        subprocess.run(["SwitchAudioSource", "-s", device], capture_output=True, text=True)
        if "No input device matching 'BlackHole'" in str(e):
            print("BlackHole not found. Install it blackhole according to its instructions: https://github.com/ExistentialAudio/BlackHole#installation-instructions or run `brew install blackhole-2ch` followed by a system restart.")
        else:
            raise e
    except:
        subprocess.run(["SwitchAudioSource", "-s", device], capture_output=True, text=True)
        raise
    subprocess.run(["SwitchAudioSource", "-s", device], capture_output=True, text=True)

main()
