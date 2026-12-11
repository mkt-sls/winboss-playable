"""Generate the playable's sound effects with ElevenLabs (text to sound effects).

  python google-ads-ingame/build/gen_sfx.py </dev/null            -> every effect missing from assets/sfx-src/
  python google-ads-ingame/build/gen_sfx.py press win </dev/null  -> regenerate only those

The key comes from ELEVENLABS_API_KEY; if it is not in the environment it is read from
the repo-root .env (written by `npx -y @elevenlabs/cli@latest onboard init`, gitignored).
The key is only used here, at build time: the playable itself never sees it.
Output is the raw source (44.1 kHz MP3). build.py shrinks it to mono 22.05 kHz and inlines it.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'assets', 'sfx-src')

if not os.environ.get('ELEVENLABS_API_KEY'):
    env = os.path.join(ROOT, '.env')
    if os.path.exists(env):
        for line in open(env, encoding='utf-8'):
            k, _, v = line.strip().partition('=')
            if k == 'ELEVENLABS_API_KEY' and v:
                os.environ[k] = v.strip().strip('"').strip("'")
if not os.environ.get('ELEVENLABS_API_KEY'):
    sys.exit('ELEVENLABS_API_KEY not set: run `npx -y @elevenlabs/cli@latest onboard init` in the repo root')

from elevenlabs import ElevenLabs  # after the key is in the environment

# name: (prompt, seconds, loop)
SFX = {
    'press':  ('Short arcade slot machine spin button press, bright plastic click', 0.5, False),
    'spin':   ('Slot machine reels spinning, fast mechanical ticking, steady, seamless loop', 2.0, True),
    'stop':   ('Single slot machine reel stopping, solid short mechanical thunk', 0.5, False),
    'win':    ('Casino slot machine small win, bright short chime with a few coins jingling', 1.5, False),
    'bigwin': ('Casino slot machine jackpot big win fanfare with a shower of coins, celebratory', 3.0, False),
}

want = sys.argv[1:] or [n for n in SFX if not os.path.exists(os.path.join(OUT, n + '.mp3'))]
bad = [n for n in want if n not in SFX]
if bad:
    sys.exit('unknown effect: ' + ', '.join(bad) + ' (known: ' + ', '.join(SFX) + ')')

os.makedirs(OUT, exist_ok=True)
client = ElevenLabs()
for name in want:
    text, secs, loop = SFX[name]
    audio = client.text_to_sound_effects.convert(
        text=text, model_id='eleven_text_to_sound_v3',
        duration_seconds=secs, prompt_influence=0.6, loop=loop,
    )
    path = os.path.join(OUT, name + '.mp3')
    with open(path, 'wb') as f:
        for chunk in audio:
            f.write(chunk)
    print(name, os.path.getsize(path), 'bytes')
