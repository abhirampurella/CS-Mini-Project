import hashlib
import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from datetime import datetime

APP_DIR = Path(__file__).resolve().parent
BASELINE = APP_DIR / "baseline.json"

def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def scan(folder):
    found, errors = {}, []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not (Path(root) / d).is_symlink()]
        for name in files:
            path = Path(root) / name
            if path.is_symlink():
                continue
            try:
                found[str(path.relative_to(folder))] = file_hash(path)
            except OSError as e:
                errors.append(f"{path}: {e}")
    return found, errors

class App:
    def __init__(self, root):
        self.root = root
        self.folder = None
        root.title("File Integrity Monitor | Cybersecurity")
        root.geometry("850x560")
        root.configure(bg="#101827")

        header = tk.Frame(root, bg="#17243a", padx=20, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="FILE INTEGRITY MONITOR", bg="#17243a",
                 fg="white", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Detect file changes using SHA-256 hashing",
                 bg="#17243a", fg="#b9c7dc").pack(anchor="w", pady=(4, 0))

        bar = tk.Frame(root, bg="#101827", padx=18, pady=15)
        bar.pack(fill="x")
        self.button(bar, "Choose Folder", self.choose, "#2563eb")
        self.button(bar, "Create Baseline", self.create, "#16845b")
        self.button(bar, "Scan for Changes", self.check, "#a65b13")

        panel = tk.Frame(root, bg="#1b2940", padx=12, pady=10)
        panel.pack(fill="x", padx=18, pady=(0, 12))
        tk.Label(panel, text="MONITORED FOLDER", bg="#1b2940",
                 fg="#8fa8c8", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.path_label = tk.Label(panel, text="No folder selected",
                 bg="#1b2940", fg="white", wraplength=790, justify="left")
        self.path_label.pack(anchor="w", pady=(4, 0))

        area = tk.Frame(root, bg="#101827", padx=18)
        area.pack(fill="both", expand=True)
        tk.Label(area, text="SCAN RESULTS", bg="#101827", fg="white",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 7))
        self.table = ttk.Treeview(area, columns=("file", "status"),
                                  show="headings")
        self.table.heading("file", text="File")
        self.table.heading("status", text="Status")
        self.table.column("file", width=620)
        self.table.column("status", width=150, anchor="center")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1b2940", foreground="#e5edf8",
                        fieldbackground="#1b2940", rowheight=27)
        style.configure("Treeview.Heading", background="#263954",
                        foreground="white", font=("Segoe UI", 9, "bold"))
        self.table.tag_configure("MODIFIED", foreground="#ff7777")
        self.table.tag_configure("ADDED", foreground="#75d69b")
        self.table.tag_configure("DELETED", foreground="#ffbd69")
        self.table.tag_configure("UNCHANGED", foreground="#c8d5e8")
        scroll = ttk.Scrollbar(area, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.status = tk.StringVar(value="Choose a folder to begin.")
        tk.Label(root, textvariable=self.status, bg="#17243a", fg="#dbeafe",
                 padx=18, pady=12, wraplength=810, justify="left").pack(fill="x")
        tk.Label(root, text="Educational demo • Monitor only folders you own or are authorized to inspect",
                 bg="#101827", fg="#8293aa", font=("Segoe UI", 8), pady=7).pack()

    def button(self, parent, label, command, color):
        tk.Button(parent, text=label, command=command, bg=color, fg="white",
                  activebackground=color, relief="flat", padx=14, pady=9,
                  cursor="hand2").pack(side="left", padx=(0, 9))

    def clear(self):
        for item in self.table.get_children():
            self.table.delete(item)

    def choose(self):
        selected = filedialog.askdirectory(title="Choose a folder to monitor")
        if selected:
            self.folder = Path(selected)
            self.path_label.config(text=str(self.folder))
            self.status.set("Folder selected. Create a baseline first.")
            self.clear()

    def create(self):
        if not self.folder:
            messagebox.showwarning("Choose folder", "Please choose a folder first.")
            return
        files, errors = scan(self.folder)
        data = {"folder": str(self.folder), "created_at": datetime.now().isoformat(),
                "algorithm": "SHA-256", "files": files}
        try:
            BASELINE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError as e:
            messagebox.showerror("Save error", str(e))
            return
        self.clear()
        for name in sorted(files):
            self.table.insert("", "end", values=(name, "BASELINE"))
        self.status.set(f"Baseline created: {len(files)} file(s). Read errors: {len(errors)}.")
        messagebox.showinfo("Baseline created", f"Recorded {len(files)} file(s).")

    def check(self):
        if not self.folder:
            messagebox.showwarning("Choose folder", "Please choose a folder first.")
            return
        if not BASELINE.exists():
            messagebox.showwarning("No baseline", "Create a baseline before scanning.")
            return
        try:
            old = json.loads(BASELINE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            messagebox.showerror("Baseline error", str(e))
            return
        if Path(old.get("folder", "")).resolve() != self.folder.resolve():
            messagebox.showwarning("Folder mismatch", "Create a new baseline for this folder.")
            return
        previous = old.get("files", {})
        current, errors = scan(self.folder)
        counts = {"UNCHANGED": 0, "MODIFIED": 0, "ADDED": 0, "DELETED": 0}
        self.clear()
        for name in sorted(previous.keys() | current.keys()):
            if name not in previous:
                result = "ADDED"
            elif name not in current:
                result = "DELETED"
            elif previous[name] != current[name]:
                result = "MODIFIED"
            else:
                result = "UNCHANGED"
            counts[result] += 1
            self.table.insert("", "end", values=(name, result), tags=(result,))
        message = "WARNING: Changes detected!" if any(counts[k] for k in ("MODIFIED", "ADDED", "DELETED")) else "No changes detected."
        self.status.set(message + "  |  " + "  ".join(f"{k}: {v}" for k, v in counts.items()) + f"  |  Read errors: {len(errors)}")

if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
