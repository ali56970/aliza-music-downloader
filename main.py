import os
import sys
import shutil
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "Aliza Music Downloader"

def resource_path(name):
    if getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(sys.executable), name)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), name)

class App:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("820x650")
        self.root.minsize(720, 560)
        self.proc = None
        self.worker = None
        self.cancel_requested = False
        self.dark = True
        self.urls = []
        self.running = False

        default_dir = r"F:\Music" if os.path.isdir("F:\\") else os.path.join(os.path.expanduser("~"), "Music")
        os.makedirs(default_dir, exist_ok=True)
        self.output_dir = tk.StringVar(value=default_dir)
        self.quality = tk.StringVar(value="192")
        self.theme_var = tk.StringVar(value="Dark")
        self.status_var = tk.StringVar(value="Ready")
        self.current_var = tk.StringVar(value="No download running")

        self.build_ui()
        self.apply_theme()

    def build_ui(self):
        self.main = ttk.Frame(self.root, padding=18)
        self.main.pack(fill="both", expand=True)

        top = ttk.Frame(self.main)
        top.pack(fill="x")
        self.title_label = ttk.Label(top, text="♫  ALIZA MUSIC", font=("Segoe UI", 19, "bold"))
        self.title_label.pack(side="left")
        ttk.Label(top, text="YouTube Audio Downloader").pack(side="left", padx=12, pady=(8,0))
        self.theme_button = ttk.Button(top, text="☼  Toggle theme", command=self.toggle_theme)
        self.theme_button.pack(side="right")

        ttk.Separator(self.main).pack(fill="x", pady=14)

        ttk.Label(self.main, text="YouTube links (one link per line)", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.url_text = tk.Text(self.main, height=7, wrap="word", font=("Segoe UI", 10), relief="solid", bd=1)
        self.url_text.pack(fill="x", pady=(7, 12))

        controls = ttk.Frame(self.main)
        controls.pack(fill="x", pady=3)
        ttk.Label(controls, text="MP3 quality:").pack(side="left")
        self.quality_box = ttk.Combobox(controls, textvariable=self.quality, values=["128", "192", "320"], width=8, state="readonly")
        self.quality_box.pack(side="left", padx=(8, 20))
        ttk.Label(controls, text="kbps").pack(side="left")

        folder = ttk.Frame(self.main)
        folder.pack(fill="x", pady=12)
        ttk.Label(folder, text="Save to:").pack(side="left")
        self.folder_label = ttk.Label(folder, textvariable=self.output_dir)
        self.folder_label.pack(side="left", padx=8, fill="x", expand=True)
        ttk.Button(folder, text="Browse…", command=self.choose_folder).pack(side="right")

        actions = ttk.Frame(self.main)
        actions.pack(fill="x", pady=6)
        self.download_btn = ttk.Button(actions, text="Download MP3", command=self.start_download)
        self.download_btn.pack(side="left")
        self.clear_btn = ttk.Button(actions, text="Clear links", command=self.clear_links)
        self.clear_btn.pack(side="left", padx=8)
        self.cancel_btn = ttk.Button(actions, text="Cancel", command=self.cancel_download, state="disabled")
        self.cancel_btn.pack(side="left")

        ttk.Separator(self.main).pack(fill="x", pady=14)
        ttk.Label(self.main, text="Activity", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.progress = ttk.Progressbar(self.main, mode="indeterminate")
        self.progress.pack(fill="x", pady=8)
        ttk.Label(self.main, textvariable=self.current_var).pack(anchor="w")
        self.log = tk.Text(self.main, height=11, wrap="word", state="disabled", font=("Consolas", 9), relief="solid", bd=1)
        self.log.tag_configure("existed", foreground="#FF3B30",
                               font=("Consolas", 12, "bold"))
        self.log.tag_configure("successful", foreground="#22C55E",
                               font=("Consolas", 12, "bold"))
        self.log.tag_configure("existed", foreground="#FF3B30",
                               font=("Consolas", 12, "bold"))
        self.log.pack(fill="both", expand=True, pady=(8, 6))
        ttk.Label(self.main, textvariable=self.status_var).pack(anchor="w")

        footer = ttk.Label(self.main, text="Only download audio you own or are authorized to download.", font=("Segoe UI", 8))
        footer.pack(anchor="w", pady=(10, 0))

    def apply_theme(self):
        dark = self.dark
        bg = "#151923" if dark else "#F3F5F8"
        panel = "#202736" if dark else "#FFFFFF"
        fg = "#F1F5F9" if dark else "#182230"
        muted = "#AAB4C3" if dark else "#536171"
        entry_bg = "#111722" if dark else "#FFFFFF"
        accent = "#3478F6"

        self.root.configure(bg=bg)
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=bg, foreground=fg, fieldbackground=entry_bg, font=("Segoe UI", 10))
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background=panel, foreground=fg, padding=(12, 7), borderwidth=0)
        style.map("TButton", background=[("active", accent), ("disabled", panel)], foreground=[("active", "#FFFFFF")])
        style.configure("TCombobox", fieldbackground=entry_bg, background=panel, foreground=fg, arrowcolor=fg)
        style.configure("Horizontal.TProgressbar", troughcolor=panel, background=accent)
        for widget in (self.url_text, self.log):
            widget.configure(bg=entry_bg, fg=fg, insertbackground=fg, selectbackground=accent,
                             highlightbackground=panel, highlightcolor=accent)

    def toggle_theme(self):
        self.dark = not self.dark
        self.apply_theme()

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.output_dir.get())
        if folder:
            self.output_dir.set(folder)

    def clear_links(self):
        if self.running:
            return
        self.url_text.delete("1.0", "end")
        self.status_var.set("Links cleared")

    def write_log(self, text):
        def update():
            self.log.configure(state="normal")
            message = text.rstrip() + "\n"
            if text.lstrip().upper().startswith("EXISTED:"):
                self.log.insert("end", message, "existed")
            elif text.lstrip().upper().startswith("SUCCESSFUL:"):
                self.log.insert("end", message, "successful")
            else:
                self.log.insert("end", message)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.root.after(0, update)

    def set_status(self, status, current=None):
        def update():
            self.status_var.set(status)
            if current is not None:
                self.current_var.set(current)
        self.root.after(0, update)

    def start_download(self):
        if self.running:
            return
        raw = self.url_text.get("1.0", "end").strip()
        urls = [line.strip() for line in raw.splitlines() if line.strip()]
        if not urls:
            messagebox.showwarning(APP_NAME, "Paste at least one authorized YouTube URL.")
            return
        exe = shutil.which("yt-dlp")
        if not exe:
            messagebox.showerror(APP_NAME, "yt-dlp was not found. Install yt-dlp and reopen this app.")
            return
        if not shutil.which("ffmpeg"):
            messagebox.showerror(APP_NAME, "FFmpeg was not found. Install FFmpeg and reopen this app.")
            return
        os.makedirs(self.output_dir.get(), exist_ok=True)
        self.cancel_requested = False
        self.running = True
        self.download_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress.start(12)
        self.worker = threading.Thread(target=self.download_worker, args=(urls, exe), daemon=True)
        self.worker.start()

    
    def download_worker(self, urls, exe):
        ok = 0
        failed = 0
        existed = 0

        try:
            for index, url in enumerate(urls, 1):
                if self.cancel_requested:
                    break

                self.set_status(
                    f"Downloading {index} of {len(urls)}", url
                )
                self.write_log(f"[{index}/{len(urls)}] {url}")

                cmd = [
                    exe, "--no-warnings", "--ignore-errors", "--newline",
                    "-x", "--audio-format", "mp3",
                    "--audio-quality", f"{self.quality.get()}K",
                    "-P", self.output_dir.get(),
                    "-o", "%(title)s.%(ext)s",
                    "--no-overwrites", url
                ]

                already_exists = False
                try:
                    self.proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        creationflags=getattr(
                            subprocess, "CREATE_NO_WINDOW", 0
                        )
                    )

                    for line in self.proc.stdout:
                        if self.cancel_requested:
                            self.proc.terminate()
                            break

                        lower_line = line.lower()
                        if (
                            "has already been downloaded" in lower_line
                            or "already exists" in lower_line
                        ):
                            if not already_exists:
                                existed += 1
                                already_exists = True
                                self.write_log("EXISTED: " + line.strip())
                        else:
                            self.write_log(line)

                    code = self.proc.wait()

                    if code == 0 and not self.cancel_requested:
                        if not already_exists:
                            ok += 1
                            self.write_log("SUCCESSFUL: Download completed.")
                    else:
                        failed += 1

                except Exception as exc:
                    failed += 1
                    self.write_log(f"ERROR: {exc}")

                self.proc = None

        finally:
            self.running = False

            def finish():
                self.progress.stop()
                self.download_btn.configure(state="normal")
                self.cancel_btn.configure(state="disabled")

                if self.cancel_requested:
                    self.status_var.set(
                        f"Cancelled. Existing: {existed}, "
                        f"Completed: {ok}, Failed: {failed}"
                    )
                else:
                    self.status_var.set(
                        f"Finished. Existing: {existed}, "
                        f"Completed: {ok}, Failed: {failed}"
                    )

                self.current_var.set("Ready for next download")

            self.root.after(0, finish)

    def cancel_download(self):
        """Stop the current download process."""
        if not self.running:
            return

        self.cancel_requested = True
        self.status_var.set("Cancelling download...")
        if self.proc is not None and self.proc.poll() is None:
            try:
                self.proc.terminate()
            except OSError as exc:
                self.write_log(f"Could not stop downloader: {exc}")


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
