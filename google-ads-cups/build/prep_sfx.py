"""Trim, level and encode the Mixkit sound effects for the cups playable.

  python -I google-ads-cups/build/prep_sfx.py </dev/null
Sources: _src/cups/mixkit/<id>.wav, downloaded from https://assets.mixkit.co/active_storage/sfx/<id>/<id>.wav
Licence: Mixkit Sound Effects Free License (https://mixkit.co/license/#sfxFree): commercial use, "Online
marketing ads" listed, no attribution; not to be redistributed on their own (here they are inside the ad).
"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '_src', 'cups', 'mixkit'))
OUT = os.path.join(HERE, 'assets')
# name: (mixkit id, title on mixkit.co, max seconds kept, seconds skipped after the onset)
SFX = {
    'tap':     (1109, 'Select click', 0.35, 0),
    'whoosh':  (1489, 'Air woosh', 0.6, 0.35),   # its swell peaks 0.6s in; skip the build-up so it peaks mid-swap
    'knock':   (3158, 'Thin metal plate drop', 0.6, 0),  # cut before its second bounce
    'lift':    (2350, 'Magic sparkle whoosh', 1.4, 0),
    'win':     (1999, 'Gold coin prize', 1.96, 0),
    'fanfare': (2067, 'Casino bling achievement', 3.0, 0),  # tail below -45 dB after 3s
}
for name, (mid, title, d, skip) in SFX.items():
    af = (f'silenceremove=start_periods=1:start_threshold=-45dB,atrim={skip}:{skip + d},asetpts=PTS-STARTPTS,'
          f'afade=t=out:st={max(0, d - 0.12):.2f}:d=0.12,loudnorm=I=-16:TP=-1.5')
    dst = os.path.join(OUT, f'sfx_{name}.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SRC, f'{mid}.wav'), '-af', af,
                    '-ac', '1', '-ar', '44100', '-b:a', '64k', dst], check=True, stdin=subprocess.DEVNULL)
    print(f'{name:8} {mid} {title:28} {os.path.getsize(dst):6} bytes')
