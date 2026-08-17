from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from tkinter import BooleanVar, StringVar, Tk, filedialog, messagebox
from tkinter import scrolledtext, ttk

from .config import positive_int


@dataclass(frozen=True)
class GuiOptions:
    keywords_file: str = "input/keywords.txt"
    top_n: str = "5"
    output_dir: str = "output"
    profile_dir: str = ".browser-profile"
    log_level: str = "INFO"
    headed: bool = False


def build_cli_command(options: GuiOptions, *, resume: bool = False, validate_only: bool = False) -> list[str]:
    top_n = positive_int(options.top_n)
    command = [
        sys.executable,
        "-m",
        "youtube_collector",
        "--keywords-file",
        options.keywords_file,
        "--top-n",
        str(top_n),
        "--output-dir",
        options.output_dir,
        "--profile-dir",
        options.profile_dir,
        "--log-level",
        options.log_level,
    ]
    if options.headed:
        command.append("--headed")
    if resume:
        command.append("--resume")
    if validate_only:
        command.append("--validate-only")
    return command


def utf8_subprocess_environment() -> dict[str, str]:
    environment = os.environ.copy()
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    return environment


class CollectorGUI:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("YouTube Comment Collector")
        self.root.geometry("920x680")
        self.root.minsize(760, 560)
        self.process: subprocess.Popen[str] | None = None
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()

        self.keywords_file = StringVar(value="input/keywords.txt")
        self.top_n = StringVar(value="5")
        self.output_dir = StringVar(value="output")
        self.profile_dir = StringVar(value=".browser-profile")
        self.log_level = StringVar(value="INFO")
        self.headed = BooleanVar(value=False)
        self.status = StringVar(value="Ready")

        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(100, self._poll_events)

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)

        config = ttk.LabelFrame(outer, text="Collector configuration", padding=10)
        config.pack(fill="x")
        config.columnconfigure(1, weight=1)

        self._path_row(config, 0, "Keywords file", self.keywords_file, self._browse_keywords)
        self._path_row(config, 1, "Output directory", self.output_dir, lambda: self._browse_directory(self.output_dir))
        self._path_row(config, 2, "Profile directory", self.profile_dir, lambda: self._browse_directory(self.profile_dir))

        ttk.Label(config, text="Top N").grid(row=3, column=0, sticky="w", padx=(0, 10), pady=5)
        ttk.Spinbox(config, from_=1, to=100, textvariable=self.top_n, width=8).grid(row=3, column=1, sticky="w", pady=5)
        ttk.Label(config, text="Log level").grid(row=3, column=1, sticky="w", padx=(110, 0), pady=5)
        ttk.Combobox(config, textvariable=self.log_level, values=("DEBUG", "INFO", "WARNING", "ERROR"), state="readonly", width=10).grid(row=3, column=1, sticky="w", padx=(180, 0), pady=5)
        ttk.Checkbutton(config, text="Show browser window", variable=self.headed).grid(row=3, column=2, sticky="e", pady=5)

        actions = ttk.Frame(outer, padding=(0, 10))
        actions.pack(fill="x")
        self.start_button = ttk.Button(actions, text="Start new run", command=lambda: self._start(False, False))
        self.resume_button = ttk.Button(actions, text="Resume", command=lambda: self._start(True, False))
        self.validate_button = ttk.Button(actions, text="Validate output", command=lambda: self._start(False, True))
        self.stop_button = ttk.Button(actions, text="Stop", command=self._stop, state="disabled")
        self.open_button = ttk.Button(actions, text="Open output", command=self._open_output)
        for widget in (self.start_button, self.resume_button, self.validate_button, self.stop_button, self.open_button):
            widget.pack(side="left", padx=(0, 8))

        self.progress = ttk.Progressbar(actions, mode="indeterminate")
        self.progress.pack(side="right", fill="x", expand=True, padx=(12, 0))

        console_frame = ttk.LabelFrame(outer, text="Live log", padding=8)
        console_frame.pack(fill="both", expand=True)
        self.console = scrolledtext.ScrolledText(console_frame, wrap="word", height=24, state="disabled", font=("Consolas", 9))
        self.console.pack(fill="both", expand=True)
        self.console.tag_configure("error", foreground="#b00020")
        self.console.tag_configure("success", foreground="#087f23")

        status_bar = ttk.Frame(outer, padding=(0, 8, 0, 0))
        status_bar.pack(fill="x")
        ttk.Label(status_bar, textvariable=self.status).pack(side="left")

    def _path_row(self, parent: ttk.LabelFrame, row: int, label: str, variable: StringVar, browse) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 10), pady=5)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Button(parent, text="Browse…", command=browse).grid(row=row, column=2, padx=(8, 0), pady=5)

    def _browse_keywords(self) -> None:
        selected = filedialog.askopenfilename(title="Select keywords file", filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
        if selected:
            self.keywords_file.set(selected)

    def _browse_directory(self, variable: StringVar) -> None:
        selected = filedialog.askdirectory(title="Select directory", initialdir=variable.get() or ".")
        if selected:
            variable.set(selected)

    def _options(self) -> GuiOptions:
        values = GuiOptions(
            keywords_file=self.keywords_file.get().strip(),
            top_n=self.top_n.get().strip(),
            output_dir=self.output_dir.get().strip(),
            profile_dir=self.profile_dir.get().strip(),
            log_level=self.log_level.get(),
            headed=self.headed.get(),
        )
        if not values.keywords_file or not values.output_dir or not values.profile_dir:
            raise ValueError("Keywords, output and profile paths are required")
        positive_int(values.top_n)
        return values

    def _start(self, resume: bool, validate_only: bool) -> None:
        if self.process and self.process.poll() is None:
            return
        try:
            command = build_cli_command(self._options(), resume=resume, validate_only=validate_only)
        except ValueError as exc:
            messagebox.showerror("Invalid configuration", str(exc), parent=self.root)
            return

        self._append("\n$ " + subprocess.list2cmdline(command) + "\n")
        self._set_running(True)
        self.status.set("Validating…" if validate_only else "Collector running…")
        thread = threading.Thread(target=self._run_process, args=(command,), daemon=True)
        thread.start()

    def _run_process(self, command: list[str]) -> None:
        creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=creationflags,
                env=utf8_subprocess_environment(),
            )
            assert self.process.stdout is not None
            for line in self.process.stdout:
                self.events.put(("log", line))
            code = self.process.wait()
            self.events.put(("done", code))
        except Exception as exc:
            self.events.put(("failure", repr(exc)))

    def _stop(self) -> None:
        if not self.process or self.process.poll() is not None:
            return
        if not messagebox.askyesno("Stop collector", "Stop the active process? Persisted checkpoints will remain resumable.", parent=self.root):
            return
        self.status.set("Stopping…")
        self.process.terminate()

    def _poll_events(self) -> None:
        try:
            while True:
                event, payload = self.events.get_nowait()
                if event == "log":
                    self._append(str(payload), "error" if " ERROR " in str(payload) or "Traceback" in str(payload) else None)
                elif event == "done":
                    code = int(payload)
                    self._set_running(False)
                    if code == 0:
                        summary = self._summary()
                        self.status.set("PASS" + (f" — {summary}" if summary else ""))
                        self._append(f"\nProcess finished successfully (exit {code}).\n", "success")
                    else:
                        self.status.set(f"FAIL — exit {code}")
                        self._append(f"\nProcess failed (exit {code}). Review the log above.\n", "error")
                elif event == "failure":
                    self._set_running(False)
                    self.status.set("Failed to launch")
                    self._append(f"\nCould not launch collector: {payload}\n", "error")
        except queue.Empty:
            pass
        self.root.after(100, self._poll_events)

    def _summary(self) -> str:
        checkpoint = Path(self.output_dir.get()) / "checkpoint.json"
        try:
            counts = json.loads(checkpoint.read_text(encoding="utf-8"))["counts"]
            return f"{counts['videos']} videos, {counts['comments']} comments, {counts['replies']} replies"
        except (OSError, KeyError, TypeError, json.JSONDecodeError):
            return ""

    def _append(self, text: str, tag: str | None = None) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text, tag)
        self.console.see("end")
        self.console.configure(state="disabled")

    def _set_running(self, running: bool) -> None:
        state = "disabled" if running else "normal"
        for button in (self.start_button, self.resume_button, self.validate_button):
            button.configure(state=state)
        self.stop_button.configure(state="normal" if running else "disabled")
        if running:
            self.progress.start(12)
        else:
            self.progress.stop()

    def _open_output(self) -> None:
        directory = Path(self.output_dir.get()).resolve()
        if not directory.exists():
            messagebox.showinfo("Output", f"Directory does not exist yet:\n{directory}", parent=self.root)
            return
        if os.name == "nt":
            os.startfile(directory)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(directory)])
        else:
            subprocess.Popen(["xdg-open", str(directory)])

    def _on_close(self) -> None:
        if self.process and self.process.poll() is None:
            if not messagebox.askyesno("Exit", "Collector is running. Stop it and close the GUI?", parent=self.root):
                return
            self.process.terminate()
        self.root.destroy()


def main() -> int:
    root = Tk()
    CollectorGUI(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
