import tkinter as tk
from tkinter import scrolledtext, font
import threading
import time
from datetime import datetime
from pathlib import Path
import glob
import os
import configparser
import sys
from tkinter import filedialog, messagebox


# ==================== CONFIG ====================
CONFIG_FILE = "config.ini"


def load_config():
    config = configparser.ConfigParser()
    
    if not os.path.exists(CONFIG_FILE):
        messagebox.showinfo("First Run", "Please select your EVE chatlogs folder")
        log_folder = filedialog.askdirectory(title="Select EVE Chatlogs Folder")
        
        if not log_folder:
            messagebox.showerror("Error", "You must select a folder to continue")
            sys.exit()
        
        # Properly create config using ConfigParser sections
        config['Settings'] = {
            'LOG_FOLDER': log_folder,
            'WINDOW_WIDTH': '720',
            'WINDOW_HEIGHT': '560'
        }
        config['Ignore'] = {
            'characters': 'Evil,feyaa,hler joe,hrbs'
        }
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            config.write(f)
        print(f"✅ Config created with path: {log_folder}")
    else:
        config.read(CONFIG_FILE, encoding='utf-8')
    
    log_folder = config['Settings'].get('LOG_FOLDER', '')
    ignore_chars = config['Ignore'].get('characters', '')
    ignore_list = [x.strip() for x in ignore_chars.split(',') if x.strip()]
    
    return log_folder, ignore_list


# Load config at module level
LOG_FOLDER, IGNORE = load_config()


def get_latest_intel_file():
    if not LOG_FOLDER:
        return None
    pattern = str(Path(LOG_FOLDER) / "I. Ftn Intel*.txt")
    files = glob.glob(pattern)
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def is_good_intel(message: str) -> bool:
    """Everything gets highlighted - no filtering"""
    return True


class IntelWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("EVE Online Intel Monitor")
        self.root.geometry("720x560")
        self.root.attributes("-topmost", True)
        self.root.resizable(True, True)
        self.root.configure(bg="#1e1e1e")

        self.current_font_size = 11
        self.text_font = font.Font(family="Consolas", size=self.current_font_size)

        self.text = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, font=self.text_font,
            bg="#1e1e1e", fg="#d4d4d4", insertbackground="white"
        )
        self.text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        status_frame = tk.Frame(root, bg="#1e1e1e")
        status_frame.pack(fill=tk.X, padx=8, pady=(0, 6))

        self.status = tk.Label(status_frame, text="Starting...", bg="#1e1e1e", fg="#888888", anchor="w")
        self.status.pack(side=tk.LEFT, fill=tk.X, expand=True)

        clear_btn = tk.Button(status_frame, text="Clear Window", bg="#333333", fg="#ffffff", 
                            command=self.clear_window)
        clear_btn.pack(side=tk.RIGHT)

        self.seen = set()
        self.running = True

        self.root.bind("<Configure>", self.on_resize)

        self.thread = threading.Thread(target=self.watch_intel, daemon=True)
        self.thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_resize(self, event):
        if event.widget != self.root:
            return
        new_size = max(9, min(18, int(event.width / 48)))
        if new_size != self.current_font_size:
            self.current_font_size = new_size
            self.text_font.configure(size=new_size)
            self.text.configure(font=self.text_font)

    def clear_window(self):
        self.text.delete(1.0, tk.END)
        self.seen.clear()

    def insert_line(self, line, is_good=False):
        self.text.insert(tk.END, line + "\n")
        if is_good:
            last_line_start = self.text.index("end-2l linestart")
            self.text.tag_add("good", last_line_start, "end-1c")
            self.text.tag_config("good", foreground="#ffcc00", font=("Consolas", self.current_font_size, "bold"))
        self.text.see(tk.END)

    def watch_intel(self):
        log_file = get_latest_intel_file()
        if not log_file:
            self.root.after(0, lambda: self.status.config(text="❌ No log file found! Check config.ini"))
            return

        self.root.after(0, lambda: self.status.config(text=f"✅ Monitoring: {Path(log_file).name}"))

        try:
            with open(log_file, "r", encoding="utf-16", errors="ignore") as f:
                f.seek(0, 2)

                while self.running:
                    line = f.readline()
                    if not line:
                        time.sleep(0.25)
                        continue
                    if " > " not in line:
                        continue

                    try:
                        after_bracket = line.split("] ", 1)[1]
                        reporter, message = after_bracket.split(" > ", 1)
                        reporter = reporter.strip()
                        message = message.strip()

                        if any(reporter.lower() == ign.lower() for ign in IGNORE):
                            continue
                        if not message or message in self.seen:
                            continue

                        self.seen.add(message)
                        now = datetime.now().strftime("%H:%M:%S")
                        display_line = f"[{now}] {message}"
                        
                        self.root.after(0, self.insert_line, display_line, True)
                    except:
                        pass

        except Exception as e:
            self.root.after(0, lambda: self.status.config(text=f"Error: {e}"))

    def on_close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = IntelWindow(root)
    root.mainloop()

