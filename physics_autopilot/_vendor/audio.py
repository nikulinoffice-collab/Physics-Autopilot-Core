# Derived from Ankitchopradk/Automated_educational_video_generator @ d1feaca80e3bbae3d36c4f3ef3db4038104f99b4, src/video_agent/audio_aligner.py, lines 111-123, 280-301.
# MIT license: third_party/licenses/EM.txt. Selected functions only; not an upstream runtime.
import wave

def get_audio_duration(audio_path: str) -> float:
    """
    Get exact duration of a WAV file.
    """
    try:
        with wave.open(audio_path, "rb") as w:
            frames = w.getnframes()
            rate = w.getframerate()
            duration = frames / rate
            return duration
    except Exception as e:
        raise RuntimeError(f"Failed to read audio duration from {audio_path}: {e}")

def validate_audio_duration(
    audio_path: str,
    video_duration: float,
    tolerance: float = 0.05,
) -> dict:
    """
    Validate that audio duration matches video duration.

    Returns validation report.
    """
    audio_duration = get_audio_duration(audio_path)
    diff = abs(audio_duration - video_duration)

    return {
        "audio_path": audio_path,
        "audio_duration": audio_duration,
        "video_duration": video_duration,
        "difference": diff,
        "tolerance": tolerance,
        "passed": diff <= tolerance,
    }
