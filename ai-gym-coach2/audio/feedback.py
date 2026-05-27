"""
Audio feedback via numpy-generated tones.
Falls back silently if sounddevice is not installed.
"""
import threading
import numpy as np

try:
    import sounddevice as sd
    _AUDIO_AVAILABLE = True
except ImportError:
    _AUDIO_AVAILABLE = False


def _generate_tone(frequency: float, duration: float, volume: float = 0.4,
                   sample_rate: int = 44100) -> np.ndarray:
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    wave = volume * np.sin(2 * np.pi * frequency * t)
    fade = int(sample_rate * 0.01)
    wave[:fade]  *= np.linspace(0, 1, fade)
    wave[-fade:] *= np.linspace(1, 0, fade)
    return wave.astype(np.float32)


def _play_async(wave: np.ndarray, sample_rate: int = 44100):
    if not _AUDIO_AVAILABLE:
        return
    def _run():
        try:
            sd.play(wave, samplerate=sample_rate, blocking=True)
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()


_REP_TONE   = _generate_tone(880, 0.08)  if _AUDIO_AVAILABLE else None
_WARN_TONE  = _generate_tone(330, 0.15)  if _AUDIO_AVAILABLE else None
_START_TONE = (
    np.concatenate([_generate_tone(523, 0.08),
                    _generate_tone(659, 0.08),
                    _generate_tone(784, 0.12)])
    if _AUDIO_AVAILABLE else None
)


def play_rep():
    if _REP_TONE is not None:
        _play_async(_REP_TONE)

def play_warning():
    if _WARN_TONE is not None:
        _play_async(_WARN_TONE)

def play_start():
    if _START_TONE is not None:
        _play_async(_START_TONE)

def is_available() -> bool:
    return _AUDIO_AVAILABLE
