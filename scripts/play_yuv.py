import os
import re
import sys
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

KNOWN_MAPPINGS = {
    'foreman_cif.yuv': (352, 288, 30),
    'S13.yuv': (416, 240, 60),
    'S14.yuv': (416, 240, 50),
    'S15.yuv': (416, 240, 30),
    'test_64x64.yuv': (64, 64, 30),
    'test_rec.yuv': (64, 64, 30),
    'test_dec.yuv': (64, 64, 30),
}

def parse_yuv_meta(filepath):
    filename = os.path.basename(filepath)
    if filename in KNOWN_MAPPINGS:
        return KNOWN_MAPPINGS[filename]
    m = re.search(r'_(\d+)x(\d+)_(\d+)(?:_[^.]+)?\.yuv$', filename, re.IGNORECASE)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3))
    m2 = re.search(r'(\d+)x(\d+)', filename, re.IGNORECASE)
    if m2:
        return int(m2.group(1)), int(m2.group(2)), 30
    return 352, 288, 30  # Mặc định CIF nếu không rõ

def read_yuv_frame(filepath, frame_idx, width, height):
    y_size = width * height
    uv_size = (width // 2) * (height // 2)
    frame_size = y_size + 2 * uv_size

    with open(filepath, 'rb') as f:
        f.seek(frame_idx * frame_size)
        raw = f.read(frame_size)
        if len(raw) < frame_size:
            return None

        y = np.frombuffer(raw[:y_size], dtype=np.uint8).reshape((height, width)).astype(float)
        u = np.frombuffer(raw[y_size:y_size+uv_size], dtype=np.uint8).reshape((height//2, width//2)).astype(float)
        v = np.frombuffer(raw[y_size+uv_size:], dtype=np.uint8).reshape((height//2, width//2)).astype(float)

    u_up = u.repeat(2, axis=0).repeat(2, axis=1)
    v_up = v.repeat(2, axis=0).repeat(2, axis=1)

    r = np.clip(y + 1.402 * (v_up - 128), 0, 255).astype(np.uint8)
    g = np.clip(y - 0.344136 * (u_up - 128) - 0.714136 * (v_up - 128), 0, 255).astype(np.uint8)
    b = np.clip(y + 1.772 * (u_up - 128), 0, 255).astype(np.uint8)

    rgb = np.stack([r, g, b], axis=-1)
    return Image.fromarray(rgb)

class YUVPlayerGUI:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.root.title("Trình phát Video YUV - VVC Project (YUV Player)")
        self.root.geometry("850x650")
        self.root.minsize(600, 500)

        self.current_filepath = None
        self.width = 352
        self.height = 288
        self.fps = 30
        self.total_frames = 0
        self.current_frame = 0
        self.is_playing = False
        self.scale = 1.0

        self.build_ui()
        self.scan_sequences()

        if initial_file and os.path.exists(initial_file):
            self.load_video(initial_file)
        elif self.seq_files:
            self.load_video(self.seq_files[0])

    def build_ui(self):
        # Top toolbar
        top_bar = ttk.Frame(self.root, padding=5)
        top_bar.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top_bar, text="Chọn Video:").pack(side=tk.LEFT, padx=5)
        self.video_combo = ttk.Combobox(top_bar, width=35, state="readonly")
        self.video_combo.pack(side=tk.LEFT, padx=5)
        self.video_combo.bind("<<ComboboxSelected>>", self.on_select_video)

        btn_browse = ttk.Button(top_bar, text="Duyệt file...", command=self.browse_file)
        btn_browse.pack(side=tk.LEFT, padx=5)

        ttk.Label(top_bar, text="Thu phóng:").pack(side=tk.LEFT, padx=(15, 5))
        self.scale_combo = ttk.Combobox(top_bar, values=["100%", "150%", "200%", "300%"], width=6, state="readonly")
        self.scale_combo.set("150%")
        self.scale_combo.pack(side=tk.LEFT)
        self.scale_combo.bind("<<ComboboxSelected>>", self.on_scale_change)

        # Video Canvas
        canvas_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas = tk.Canvas(canvas_frame, bg="#1a1a1a")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Bottom Controls
        bottom_frame = ttk.Frame(self.root, padding=10)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)

        # Timeline Slider
        slider_row = ttk.Frame(bottom_frame)
        slider_row.pack(fill=tk.X, pady=(0, 5))

        self.lbl_frame = ttk.Label(slider_row, text="Frame: 0/0")
        self.lbl_frame.pack(side=tk.LEFT, padx=5)

        self.slider = ttk.Scale(slider_row, from_=0, to=100, orient=tk.HORIZONTAL, command=self.on_slider_scroll)
        self.slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.lbl_info = ttk.Label(slider_row, text="Kích thước: 0x0 | 0 fps")
        self.lbl_info.pack(side=tk.RIGHT, padx=5)

        # Buttons
        btn_row = ttk.Frame(bottom_frame)
        btn_row.pack(fill=tk.X)

        self.btn_play = ttk.Button(btn_row, text="▶ Play", command=self.toggle_play, width=10)
        self.btn_play.pack(side=tk.LEFT, padx=5)

        btn_prev = ttk.Button(btn_row, text="⏮ Prev", command=self.prev_frame, width=8)
        btn_prev.pack(side=tk.LEFT, padx=2)

        btn_next = ttk.Button(btn_row, text="⏭ Next", command=self.next_frame, width=8)
        btn_next.pack(side=tk.LEFT, padx=2)

        btn_export = ttk.Button(btn_row, text="📷 Lưu ảnh PNG", command=self.export_current_frame)
        btn_export.pack(side=tk.RIGHT, padx=5)

    def scan_sequences(self):
        self.seq_files = []
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        folder = "VideoSequences" if os.path.isdir("VideoSequences") else os.path.join(root_dir, "VideoSequences")
        if os.path.isdir(folder):
            for dirpath, dirnames, filenames in os.walk(folder):
                dirnames.sort(key=str.lower)
                for f in sorted(filenames, key=str.lower):
                    full = os.path.join(dirpath, f)
                    if f.lower().endswith(".yuv") and os.path.getsize(full) > 0:
                        self.seq_files.append(full)

        display_names = [os.path.relpath(p, folder).replace("\\", "/") for p in self.seq_files]
        self.video_combo['values'] = display_names
        if display_names:
            self.video_combo.current(0)

    def on_select_video(self, event=None):
        idx = self.video_combo.current()
        if idx >= 0 and idx < len(self.seq_files):
            self.load_video(self.seq_files[idx])

    def browse_file(self):
        file = filedialog.askopenfilename(filetypes=[("YUV Video", "*.yuv"), ("All Files", "*.*")])
        if file:
            self.load_video(file)

    def on_scale_change(self, event=None):
        val = self.scale_combo.get()
        if val == "100%": self.scale = 1.0
        elif val == "150%": self.scale = 1.5
        elif val == "200%": self.scale = 2.0
        elif val == "300%": self.scale = 3.0
        self.show_frame(self.current_frame)

    def load_video(self, filepath):
        self.is_playing = False
        self.btn_play.config(text="▶ Play")
        self.current_filepath = filepath
        self.width, self.height, self.fps = parse_yuv_meta(filepath)

        frame_size = self.width * self.height * 3 // 2
        file_size = os.path.getsize(filepath)
        self.total_frames = max(1, file_size // frame_size)
        self.current_frame = 0

        self.slider.config(to=self.total_frames - 1)
        self.slider.set(0)
        self.lbl_info.config(text=f"{self.width}x{self.height} @ {self.fps} fps")
        self.show_frame(0)

    def show_frame(self, frame_idx):
        if not self.current_filepath:
            return
        frame_idx = max(0, min(frame_idx, self.total_frames - 1))
        self.current_frame = frame_idx
        self.lbl_frame.config(text=f"Frame: {frame_idx + 1} / {self.total_frames}")

        img = read_yuv_frame(self.current_filepath, frame_idx, self.width, self.height)
        if img:
            nw = int(self.width * self.scale)
            nh = int(self.height * self.scale)
            if self.scale != 1.0:
                img = img.resize((nw, nh), Image.NEAREST)

            self.tk_img = ImageTk.PhotoImage(img)
            self.canvas.delete("all")

            cw = self.canvas.winfo_width()
            ch = self.canvas.winfo_height()
            x = max(0, (cw - nw) // 2)
            y = max(0, (ch - nh) // 2)

            self.canvas.create_image(x, y, anchor=tk.NW, image=self.tk_img)

    def on_slider_scroll(self, val):
        idx = int(float(val))
        if idx != self.current_frame:
            self.show_frame(idx)

    def toggle_play(self):
        if self.is_playing:
            self.is_playing = False
            self.btn_play.config(text="▶ Play")
        else:
            self.is_playing = True
            self.btn_play.config(text="⏸ Pause")
            self.play_loop()

    def play_loop(self):
        if not self.is_playing:
            return
        next_idx = self.current_frame + 1
        if next_idx >= self.total_frames:
            next_idx = 0  # Lặp lại từ đầu
        self.slider.set(next_idx)
        self.show_frame(next_idx)

        delay = int(1000 / max(1, self.fps))
        self.root.after(delay, self.play_loop)

    def next_frame(self):
        self.is_playing = False
        self.btn_play.config(text="▶ Play")
        if self.current_frame < self.total_frames - 1:
            self.slider.set(self.current_frame + 1)
            self.show_frame(self.current_frame + 1)

    def prev_frame(self):
        self.is_playing = False
        self.btn_play.config(text="▶ Play")
        if self.current_frame > 0:
            self.slider.set(self.current_frame - 1)
            self.show_frame(self.current_frame - 1)

    def export_current_frame(self):
        if not self.current_filepath:
            return
        img = read_yuv_frame(self.current_filepath, self.current_frame, self.width, self.height)
        if img:
            out_name = f"{os.path.splitext(os.path.basename(self.current_filepath))[0]}_f{self.current_frame+1}.png"
            img.save(out_name)
            messagebox.showinfo("Thành công", f"Đã lưu khung hình vào:\n{os.path.abspath(out_name)}")

def main():
    initial = sys.argv[1] if len(sys.argv) > 1 else None
    root = tk.Tk()
    app = YUVPlayerGUI(root, initial_file=initial)
    root.mainloop()

if __name__ == "__main__":
    main()
