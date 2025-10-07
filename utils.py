import subprocess, json, shutil

def which(bin_name: str) -> bool:
    return shutil.which(bin_name) is not None

def check_ffmpeg_tools():
    if not which("ffmpeg"):
        return {'success': False, 'message': "ffmpeg not found on PATH."}
    if not which("ffprobe"):
        return {'success': False, 'message': "ffprobe not found on PATH."}
    return {'success': True, 'message': "ffmpeg & ffprobe detected."}

def probe_duration(input_path: str) -> float:
    """Return duration in seconds using ffprobe, or 0.0 on failure."""
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "format=duration",
            "-of", "json", input_path
        ]
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
        data = json.loads(out.decode("utf-8", errors="ignore"))
        dur = float(data.get("format", {}).get("duration", 0.0))
        return max(dur, 0.0)
    except Exception:
        return 0.0

def estimate_video_bitrate_kbps(target_size_mb: float, duration_sec: float, audio_kbps: int = 128) -> int:
    """Estimate video bitrate (kbps) to hit approx target size (MB).
    """
    if duration_sec <= 0:
        return 1000  # fallback
    total_kbps = (target_size_mb * 8192) / duration_sec  # MB->Kb then /sec
    video_kbps = max(int(total_kbps - audio_kbps - 64), 300)
    return video_kbps
