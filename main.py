import sounddevice as sd
import numpy as np
import sys

def callback(indata, outdata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    print(frames, time)
    outdata[:] = indata
    

def main():
    try:
        with sd.Stream(
            device=("BlackHole", "Built-in Output"),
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
        if "No input device matching 'BlackHole'" in str(e):
            print("BlackHole not found. Install it blackhole according to its instructions: https://github.com/ExistentialAudio/BlackHole#installation-instructions")

if __name__ == "__main__":
    main()
