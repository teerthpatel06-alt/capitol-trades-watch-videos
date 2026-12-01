"""AI narration for Capitol Trades Watch (free, offline: Piper TTS, voice "Ryan").

The voice model is downloaded once from Piper's GitHub release (github.com is reachable
from the scheduled-task workspace; huggingface.co is not) and cached in ~/.cache/ctw-voice.

    from voice import synth, speakable
    dur = synth("Nasdaq jumped 1.3 percent today.", "/tmp/line.wav")
"""
import os, re, subprocess, sys, wave

VOICE = 'en-us-ryan-high'
URL = f'https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-{VOICE}.tar.gz'
CACHE = os.path.expanduser('~/.cache/ctw-voice')
SPEED = 0.92          # piper length_scale: < 1 = a little faster, energetic but clear


def ensure():
    """Install piper-tts and fetch the voice if missing. Returns the .onnx path."""
    try:
        import piper  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'piper-tts'], check=True)
    model = os.path.join(CACHE, f'{VOICE}.onnx')
    if not os.path.exists(model):
        os.makedirs(CACHE, exist_ok=True)
        tgz = os.path.join(CACHE, 'voice.tgz')
        subprocess.run(['curl', '-sSL', '--retry', '3', '-o', tgz, URL], check=True)
        subprocess.run(['tar', 'xzf', tgz, '-C', CACHE], check=True)
        os.remove(tgz)
    return model


_NAMES = {'S&P 500': 'S and P 500', 'S&P': 'S and P', 'Nasdaq': 'Nasdaq', 'YoY': 'year over year',
          'EPS': 'E P S', 'ET': 'Eastern', 'Q1': 'first quarter', 'Q2': 'second quarter',
          'Q3': 'third quarter', 'Q4': 'fourth quarter', 'vs.': 'versus', 'vs': 'versus', 'CEO': 'C E O',
          'AI': 'A I', 'AM': 'A M', 'PM': 'P M', 'Mon': 'Monday', 'Tue': 'Tuesday', 'Wed': 'Wednesday', 'Thu': 'Thursday', 'Fri': 'Friday',
          'Jan': 'January', 'Feb': 'February', 'Dec': 'December', 'Nov': 'November', 'Oct': 'October', 'Sep': 'September', 'Aug': 'August', 'Jul': 'July', 'Jun': 'June', 'Apr': 'April', 'Mar': 'March', 'Fed': 'Fed', 'ETF': 'E T F', 'IPO': 'I P O', 'GDP': 'G D P', 'CPI': 'C P I'}


def speakable(text):
    """Turn screen text into something the voice reads naturally."""
    t = text.replace('−', '-').replace('–', ' to ').replace('—', ', ').replace('·', ',').replace('…', '.')
    for k, v in _NAMES.items():
        t = re.sub(r'(?<![A-Za-z])' + re.escape(k) + r'(?![A-Za-z])', v, t)
    t = re.sub(r'\$([\d,.]+)\s*([BMK])\b', lambda m: f"{m.group(1)} {dict(B='billion', M='million', K='thousand')[m.group(2)]} dollars", t)
    t = re.sub(r'\$([\d,]+)\.(\d\d)\b', r'\1 dollars \2', t)
    t = re.sub(r'\$([\d,.]+)', r'\1 dollars', t)
    t = re.sub(r'\+([\d.]+)\s*%', r'up \1 percent', t)
    t = re.sub(r'-([\d.]+)\s*%', r'down \1 percent', t)
    t = re.sub(r'(\d)\s*%\+', r'\1 percent plus', t)
    t = t.replace('%', ' percent').replace('&', ' and ').replace('#', '')
    t = re.sub(r'(\d),(\d{3})', r'\1\2', t)
    t = re.sub(r'[\U0001F300-\U0001FAFF☀-➿]', '', t)   # emoji
    return re.sub(r'\s+', ' ', t).strip()


def synth(text, path, speed=SPEED):
    """Write speech for `text` to a mono wav at `path`; return its duration in seconds."""
    model = ensure()
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    v = _voice(model)
    with wave.open(path, 'wb') as w:
        v.synthesize_wav(speakable(text), w, syn_config=SynthesisConfig(length_scale=speed))
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


_cache = {}


def _voice(model):
    if model not in _cache:
        from piper import PiperVoice
        _cache[model] = PiperVoice.load(model)
    return _cache[model]


if __name__ == '__main__':
    print(synth(' '.join(sys.argv[2:]) or 'Capitol Trades Watch test.', sys.argv[1]))
