from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QLineEdit, QFileDialog, QComboBox, QSpinBox,
                               QDoubleSpinBox, QProgressBar, QMessageBox, QGroupBox, QFormLayout)
from PySide6.QtCore import QThread
from resize_worker import ResizeWorker
from utils import probe_duration, estimate_video_bitrate_kbps

class VideoResizerGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Video Resizer")
        self.setGeometry(200, 140, 820, 520)

        self.central = QWidget()
        self.setCentralWidget(self.central)
        self.vbox = QVBoxLayout(self.central)

        self._build_io()
        self._build_modes()
        self._build_controls()

        self.thread = None

    def _build_io(self):
        row = QHBoxLayout()
        self.in_edit = QLineEdit()
        self.in_edit.setPlaceholderText("Choose input video...")
        btn_browse = QPushButton("Browse")
        btn_browse.clicked.connect(self._choose_input)
        row.addWidget(QLabel("Input:"))
        row.addWidget(self.in_edit)
        row.addWidget(btn_browse)
        self.vbox.addLayout(row)

        row2 = QHBoxLayout()
        self.out_edit = QLineEdit()
        self.out_edit.setPlaceholderText("Choose output file (e.g., .mp4)")
        btn_save = QPushButton("Save As")
        btn_save.clicked.connect(self._choose_output)
        row2.addWidget(QLabel("Output:"))
        row2.addWidget(self.out_edit)
        row2.addWidget(btn_save)
        self.vbox.addLayout(row2)

    def _build_modes(self):
        box = QGroupBox("Resize Mode")
        form = QFormLayout()

        self.mode = QComboBox()
        self.mode.addItems(["Resolution", "Percentage", "Bitrate (kbps)", "Target File Size (MB)"])
        form.addRow("Mode:", self.mode)

        # Resolution
        res_row = QHBoxLayout()
        self.w_spin = QSpinBox(); self.w_spin.setRange(16, 7680); self.w_spin.setValue(1280)
        self.h_spin = QSpinBox(); self.h_spin.setRange(16, 4320); self.h_spin.setValue(720)
        res_row.addWidget(QLabel("Width:")); res_row.addWidget(self.w_spin)
        res_row.addWidget(QLabel("Height:")); res_row.addWidget(self.h_spin)
        form.addRow("Resolution:", res_row)

        # Percentage
        self.percent = QDoubleSpinBox(); self.percent.setRange(5.0, 400.0); self.percent.setValue(60.0)
        self.percent.setSuffix(" %")
        form.addRow("Scale %:", self.percent)

        # Bitrate
        self.v_kbps = QSpinBox(); self.v_kbps.setRange(100, 20000); self.v_kbps.setValue(2500)
        self.a_kbps = QSpinBox(); self.a_kbps.setRange(32, 512); self.a_kbps.setValue(128)
        form.addRow("Video kbps:", self.v_kbps)
        form.addRow("Audio kbps:", self.a_kbps)

        # Target Size
        self.target_mb = QDoubleSpinBox(); self.target_mb.setRange(1.0, 10000.0); self.target_mb.setValue(50.0)
        self.target_mb.setSuffix(" MB")
        form.addRow("Target Size:", self.target_mb)

        # Codec container
        self.container = QComboBox(); self.container.addItems(["mp4", "mkv", "webm"])
        self.codec = QComboBox(); self.codec.addItems(["h264/aac", "h265/aac", "vp9/opus"])
        form.addRow("Container:", self.container)
        form.addRow("Codec:", self.codec)

        box.setLayout(form)
        self.vbox.addWidget(box)

    def _build_controls(self):
        self.progress = QProgressBar(); self.progress.setValue(0)
        self.status = QLabel("Ready.")
        btn = QPushButton("Start")
        btn.clicked.connect(self._start)

        row = QHBoxLayout()
        row.addWidget(btn)
        row.addWidget(self.progress, 1)
        self.vbox.addLayout(row)
        self.vbox.addWidget(self.status)

    def _choose_input(self):
        p, _ = QFileDialog.getOpenFileName(self, "Select Video", "", "Video Files (*.mp4 *.mkv *.mov *.avi *.webm)")
        if p:
            self.in_edit.setText(p)

    def _choose_output(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save Output", "", "Video (*.mp4 *.mkv *.webm)")
        if p:
            self.out_edit.setText(p)

    def _start(self):
        inp = self.in_edit.text().strip()
        outp = self.out_edit.text().strip()
        if not inp or not outp:
            QMessageBox.warning(self, "Missing Paths", "Please select input and output paths.")
            return

        mode = self.mode.currentText()
        container = self.container.currentText()
        codec = self.codec.currentText()
        a_kbps = int(self.a_kbps.value())

        params = {"mode": mode, "container": container, "codec": codec, "audio_kbps": a_kbps}

        if mode == "Resolution":
            params.update({"width": int(self.w_spin.value()), "height": int(self.h_spin.value())})
        elif mode == "Percentage":
            params.update({"percent": float(self.percent.value())})
        elif mode == "Bitrate (kbps)":
            params.update({"video_kbps": int(self.v_kbps.value())})
        elif mode == "Target File Size (MB)":
            dur = probe_duration(inp)
            est_v = estimate_video_bitrate_kbps(float(self.target_mb.value()), dur, a_kbps)
            params.update({"video_kbps": est_v, "two_pass": True})

        self.worker = ResizeWorker(inp, outp, params)
        self.worker.progress_signal.connect(self._on_progress)
        self.worker.finished_signal.connect(self._on_finished)

        self.thread = QThread()
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.thread.start()
        self.status.setText("Encoding started...")

    def _on_progress(self, val):
        self.progress.setValue(val)
        self.status.setText(f"Progress: {val}%")

    def _on_finished(self, ok, msg):
        self.thread.quit(); self.thread.wait()
        if ok:
            self.status.setText(f"Done: {msg}")
            QMessageBox.information(self, "Success", f"Completed:\n{msg}")
        else:
            self.status.setText(f"Error: {msg}")
            QMessageBox.critical(self, "Error", msg)
