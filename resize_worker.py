import subprocess, re, os
from PySide6.QtCore import QObject, Signal

class ResizeWorker(QObject):
    progress_signal = Signal(int)
    finished_signal = Signal(bool, str)

    def __init__(self, input_path: str, output_path: str, params: dict):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.params = params

    def _get_codecs(self):
        codec = self.params.get("codec", "h264/aac")
        if codec == "h264/aac":
            return ("libx264", "aac")
        if codec == "h265/aac":
            return ("libx265", "aac")
        if codec == "vp9/opus":
            return ("libvpx-vp9", "libopus")
        return ("libx264", "aac")

    def _build_common(self, video_bitrate=None, pass_num=None):
        vcodec, acodec = self._get_codecs()
        args = ["-y", "-hide_banner", "-loglevel", "info", "-progress", "pipe:2"]
        if video_bitrate:
            args += ["-b:v", f"{video_bitrate}k"]
        args += ["-c:v", vcodec, "-c:a", acodec, "-b:a", f"{self.params.get('audio_kbps',128)}k"]
        if pass_num is not None:
            args += ["-pass", str(pass_num), "-passlogfile", os.path.splitext(self.output_path)[0]]
        return args

    def run(self):
        try:
            vf_filters = []
            mode = self.params.get("mode")
            if mode == "Resolution":
                w = int(self.params["width"])//2*2
                h = int(self.params["height"])//2*2
                vf_filters.append(f"scale={w}:{h}")
            elif mode == "Percentage":
                p = float(self.params["percent"]) / 100.0
                vf_filters.append(f"scale=trunc(iw*{p}/2)*2:trunc(ih*{p}/2)*2")

            two_pass = self.params.get("two_pass", False)
            video_kbps = self.params.get("video_kbps", None)
            container = self.params.get("container", "mp4")
            if not self.output_path.lower().endswith("." + container):
                self.output_path += "." + container

            vf = ",".join(vf_filters) if vf_filters else None

            def run_ffmpeg(pass_num=None):
                cmd = ["ffmpeg", "-i", self.input_path]
                if vf:
                    cmd += ["-vf", vf]
                cmd += self._build_common(video_bitrate=video_kbps, pass_num=pass_num)
                cmd += [self.output_path] if (pass_num is None or pass_num == 2) else ["-f", "mp4", "NUL" if os.name == "nt" else "/dev/null"]

                proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, bufsize=1, universal_newlines=True)
                duration = None
                # Prefer progress API: out_time_ms=...
                out_time_re = re.compile(r"out_time_ms=(\d+)")
                last_pct = 0
                while True:
                    line = proc.stderr.readline()
                    if not line:
                        break
                    line = line.strip()
                    if duration is None and "Duration:" in line:
                        # try to parse duration
                        import re as _re
                        m2 = _re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", line)
                        if m2:
                            hh, mm, ss = int(m2.group(1)), int(m2.group(2)), float(m2.group(3))
                            duration = hh*3600 + mm*60 + ss
                    m_ot = out_time_re.search(line)
                    if m_ot and duration:
                        ms = int(m_ot.group(1))
                        pct = max(0, min(100, int((ms/1000000.0)/duration*100)))
                        if pct != last_pct:
                            last_pct = pct
                            self.progress_signal.emit(pct)

                code = proc.wait()
                if code != 0:
                    raise RuntimeError("ffmpeg failed (exit code %s)." % code)

            if two_pass and video_kbps:
                run_ffmpeg(pass_num=1)
                run_ffmpeg(pass_num=2)
            else:
                run_ffmpeg(pass_num=None)

            self.progress_signal.emit(100)
            self.finished_signal.emit(True, self.output_path)
        except Exception as e:
            self.finished_signal.emit(False, str(e))
