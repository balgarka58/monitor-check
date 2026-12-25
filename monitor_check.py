import tkinter as tk
import subprocess
import platform
import ctypes
import re

class MonitorTester:
    def __init__(self):
        self.os_name = platform.system()
        if self.os_name == "Windows":
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                try:
                    ctypes.windll.user32.SetProcessDPIAware()
                except Exception:
                    pass

        self.root = tk.Tk()
        self.root.title("Monitor Check")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="#111111")

        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()

        self.canvas = tk.Canvas(self.root, width=self.w, height=self.h, highlightthickness=0, bg="#111111")
        self.canvas.pack(fill="both", expand=True)

        self.checker_img = self.build_checker_image()

        self.profiles = {
            "IPS": [
                ("solid", "#000000"),
                ("solid", "#FFFFFF"),
                ("solid", "#FF0000"),
                ("solid", "#00FF00"),
                ("solid", "#0000FF"),
                ("solid", "#808080"),
                ("levels",),
                ("grad_bw",),
                ("grad_rgb",),
                ("pixel_walk",),
                ("sharpness",),
                ("grid",),
                ("motion", "#222222", "#00FF88")
            ],
            "VA": [
                ("solid", "#000000"),
                ("solid", "#FFFFFF"),
                ("solid", "#FF0000"),
                ("solid", "#00FF00"),
                ("solid", "#0000FF"),
                ("solid", "#808080"),
                ("levels",),
                ("grad_bw",),
                ("va_smear",),
                ("pixel_walk",),
                ("sharpness",),
                ("grid",),
                ("motion", "#0D0D0D", "#555555")
            ],
            "TN": [
                ("solid", "#000000"),
                ("solid", "#FFFFFF"),
                ("solid", "#FF0000"),
                ("solid", "#00FF00"),
                ("solid", "#0000FF"),
                ("levels",),
                ("grad_bw",),
                ("grad_rgb",),
                ("angles",),
                ("pixel_walk",),
                ("sharpness",),
                ("grid",),
                ("motion", "#222222", "#00FF88")
            ],
            "OLED": [
                ("solid", "#000000"),
                ("solid", "#0D0D0D"),
                ("solid", "#1A1A1A"),
                ("solid", "#808080"),
                ("solid", "#FFFFFF"),
                ("solid", "#FF0000"),
                ("solid", "#00FF00"),
                ("solid", "#0000FF"),
                ("grad_bw",),
                ("burn_in",),
                ("pixel_walk",),
                ("sharpness",),
                ("grid",),
                ("motion", "#111111", "#FFFFFF")
            ]
        }

        self.in_menu = True
        self.modes = []
        self.idx = 0
        self.anim_id = None
        self.box_x = 0

        self.root.bind("<Return>", self.on_next)
        self.root.bind("<Right>", self.on_next)
        self.root.bind("<Left>", self.on_prev)
        self.root.bind("<BackSpace>", self.on_prev)
        self.root.bind("<space>", self.on_quit)
        self.root.bind("<Escape>", self.on_quit_or_menu)
        self.root.bind("<Button-1>", self.on_click)

        for key, panel in [("1", "IPS"), ("2", "VA"), ("3", "TN"), ("4", "OLED")]:
            self.root.bind(key, lambda e, p=panel: self.start_panel(p))

        self.show_menu()

    def build_checker_image(self):
        row_even = ("#FFFFFF " + "#000000 ") * (self.w // 2 + 1)
        row_odd = ("#000000 " + "#FFFFFF ") * (self.w // 2 + 1)
        row_even = "{" + " ".join(row_even.split()[:self.w]) + "}"
        row_odd = "{" + " ".join(row_odd.split()[:self.w]) + "}"
        img = tk.PhotoImage(width=self.w, height=self.h)
        rows = [row_even if y % 2 == 0 else row_odd for y in range(self.h)]
        img.put(" ".join(rows))
        return img

    def get_windows_display_info(self):
        try:
            class DEVMODEW(ctypes.Structure):
                _fields_ = [
                    ("dmDeviceName", ctypes.c_wchar * 32),
                    ("dmSpecVersion", ctypes.c_ushort),
                    ("dmDriverVersion", ctypes.c_ushort),
                    ("dmSize", ctypes.c_ushort),
                    ("dmDriverExtra", ctypes.c_ushort),
                    ("dmFields", ctypes.c_ulong),
                    ("dmPositionX", ctypes.c_long),
                    ("dmPositionY", ctypes.c_long),
                    ("dmDisplayOrientation", ctypes.c_ulong),
                    ("dmDisplayFixedOutput", ctypes.c_ulong),
                    ("dmColor", ctypes.c_short),
                    ("dmDuplex", ctypes.c_short),
                    ("dmYResolution", ctypes.c_short),
                    ("dmTTOption", ctypes.c_short),
                    ("dmCollate", ctypes.c_short),
                    ("dmFormName", ctypes.c_wchar * 32),
                    ("dmLogPixels", ctypes.c_ushort),
                    ("dmBitsPerPel", ctypes.c_ulong),
                    ("dmPelsWidth", ctypes.c_ulong),
                    ("dmPelsHeight", ctypes.c_ulong),
                    ("dmDisplayFlags", ctypes.c_ulong),
                    ("dmDisplayFrequency", ctypes.c_ulong),
                ]
            dm = DEVMODEW()
            dm.dmSize = ctypes.sizeof(DEVMODEW)
            if ctypes.windll.user32.EnumDisplaySettingsW(None, -1, ctypes.byref(dm)):
                return f"{dm.dmPelsWidth}x{dm.dmPelsHeight}@{dm.dmDisplayFrequency}Hz"
        except Exception:
            pass
        return f"{self.w}x{self.h}"

    def get_display_info(self):
        if self.os_name == "Windows":
            return self.get_windows_display_info()

        if self.os_name == "Linux":
            try:
                out = subprocess.check_output(["kscreen-doctor", "-o"], text=True, stderr=subprocess.DEVNULL)
                clean = re.sub(r'\x1b\[[0-9;]*m', '', out)
                active = re.findall(r'\d+:(\d+x\d+@\d+(?:\.\d+)?)\*!?', clean)
                if active:
                    return " | ".join(active)
            except Exception:
                pass

            try:
                out = subprocess.check_output(["xrandr", "--current"], text=True, stderr=subprocess.DEVNULL)
                active = re.findall(r'(\d+x\d+)\s+(\d+\.\d+)\*', out)
                if active:
                    return " | ".join(f"{res}@{hz}" for res, hz in active)
            except Exception:
                pass

        return f"{self.w}x{self.h}"

    def show_menu(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
            self.anim_id = None

        self.in_menu = True
        self.root.configure(cursor="arrow")
        self.canvas.delete("all")
        self.canvas.configure(bg="#111111")

        info = self.get_display_info()
        self.canvas.create_text(self.w // 2, int(self.h * 0.18), text=info, fill="#888888", font=("Sans", 14))

        items = [("1", "IPS"), ("2", "VA"), ("3", "TN"), ("4", "OLED")]
        bw = 260
        bh = 54
        start_y = int(self.h * 0.28)
        gap = 70

        for i, (num, name) in enumerate(items):
            y1 = start_y + i * gap
            y2 = y1 + bh
            x1 = (self.w - bw) // 2
            x2 = x1 + bw
            tag = f"btn_{name}"

            self.canvas.create_rectangle(x1, y1, x2, y2, fill="#1C1C1C", outline="#383838", width=2, tags=tag)
            self.canvas.create_text(self.w // 2, y1 + bh // 2, text=f"[{num}]  {name}", fill="#EAEAEA", font=("Sans", 16, "bold"), tags=tag)
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, p=name: self.start_panel(p))

        controls = (
            "1-4 / Click: Start   |   Enter / Click: Next   |   "
            "Backspace: Back   |   Esc: Menu   |   Space: Exit"
        )
        self.canvas.create_text(
            self.w // 2, int(self.h * 0.84),
            text=controls, fill="#777777", font=("Sans", 12), width=int(self.w * 0.9)
        )

    def start_panel(self, panel):
        self.in_menu = False
        self.modes = self.profiles[panel]
        self.idx = 0
        self.root.configure(cursor="none")
        self.draw()

    def on_click(self, event=None):
        if not self.in_menu:
            self.on_next()

    def on_next(self, event=None):
        if not self.in_menu:
            self.idx = (self.idx + 1) % len(self.modes)
            self.draw()

    def on_prev(self, event=None):
        if not self.in_menu:
            self.idx = (self.idx - 1) % len(self.modes)
            self.draw()

    def on_quit_or_menu(self, event=None):
        if self.in_menu:
            self.root.destroy()
        else:
            self.show_menu()

    def on_quit(self, event=None):
        self.root.destroy()

    def draw(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
            self.anim_id = None

        self.canvas.delete("all")
        mode = self.modes[self.idx]
        mtype = mode[0]

        if mtype == "solid":
            self.canvas.configure(bg=mode[1])

        elif mtype == "levels":
            cols = 16
            cw = self.w / cols
            hh = self.h / 2
            for i in range(cols):
                d = round(i * 30 / (cols - 1))
                l = round(225 + i * 30 / (cols - 1))
                self.canvas.create_rectangle(i * cw, 0, (i + 1) * cw + 1, hh, fill=f"#{d:02x}{d:02x}{d:02x}", outline="")
                self.canvas.create_rectangle(i * cw, hh, (i + 1) * cw + 1, self.h, fill=f"#{l:02x}{l:02x}{l:02x}", outline="")

        elif mtype == "grad_bw":
            steps = 256
            sw = self.w / steps
            for i in range(steps):
                self.canvas.create_rectangle(i * sw, 0, (i + 1) * sw + 1, self.h, fill=f"#{i:02x}{i:02x}{i:02x}", outline="")

        elif mtype == "grad_rgb":
            steps = 256
            sw = self.w / steps
            rh = self.h / 3
            for i in range(steps):
                self.canvas.create_rectangle(i * sw, 0, (i + 1) * sw + 1, rh, fill=f"#{i:02x}0000", outline="")
                self.canvas.create_rectangle(i * sw, rh, (i + 1) * sw + 1, rh * 2, fill=f"#00{i:02x}00", outline="")
                self.canvas.create_rectangle(i * sw, rh * 2, (i + 1) * sw + 1, self.h, fill=f"#0000{i:02x}", outline="")

        elif mtype == "pixel_walk":
            self.canvas.create_image(0, 0, image=self.checker_img, anchor="nw")

        elif mtype == "va_smear":
            self.canvas.configure(bg="#080808")
            cols = 12
            cw = self.w / cols
            for i in range(0, cols, 2):
                self.canvas.create_rectangle(i * cw, 0, (i + 1) * cw, self.h, fill="#262626", outline="")

        elif mtype == "angles":
            self.canvas.configure(bg="#2B2B2B")
            cols, rows = 3, 3
            cell_w, cell_h = self.w / cols, self.h / rows
            r_max = int(min(cell_w, cell_h) * 0.36)
            steps = 24
            for row in range(rows):
                for col in range(cols):
                    cx = int((col + 0.5) * cell_w)
                    cy = int((row + 0.5) * cell_h)
                    for s in range(steps, 0, -1):
                        ratio = s / steps
                        r = int(r_max * ratio)
                        red = int(35 + 195 * (1 - ratio))
                        green = int(45 + 165 * (1 - ratio))
                        blue = int(75 + 115 * (1 - ratio))
                        color = f"#{red:02x}{green:02x}{blue:02x}"
                        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="")

        elif mtype == "burn_in":
            colors = ["#2A2A2A", "#383838", "#3A2828", "#283A28", "#28283A", "#3A3A28"]
            cw = self.w / len(colors)
            for i, c in enumerate(colors):
                self.canvas.create_rectangle(i * cw, 0, (i + 1) * cw + 1, self.h, fill=c, outline="")

        elif mtype == "sharpness":
            self.canvas.configure(bg="#FFFFFF")
            self.canvas.create_rectangle(0, self.h // 2, self.w, self.h, fill="#000000", outline="")
            sample = "AaBbCcDdEeFfGgHhIiJjKkLlMmNnOoPpQqRrSsTtUuVvWwXxYyZz 0123456789"
            for i, sz in enumerate([8, 10, 12, 15]):
                self.canvas.create_text(self.w // 2, int(self.h * 0.12) + i * 38, text=sample, fill="#000000", font=("TkFixedFont", sz))
                self.canvas.create_text(self.w // 2, int(self.h * 0.62) + i * 38, text=sample, fill="#FFFFFF", font=("TkFixedFont", sz))

        elif mtype == "grid":
            self.canvas.configure(bg="#000000")
            step = 40
            for x in range(0, self.w, step):
                self.canvas.create_line(x, 0, x, self.h, fill="#444444")
            for y in range(0, self.h, step):
                self.canvas.create_line(0, y, self.w, y, fill="#444444")
            self.canvas.create_rectangle(1, 1, self.w - 2, self.h - 2, outline="#FFFFFF", width=2)
            self.canvas.create_line(0, 0, self.w, self.h, fill="#888888")
            self.canvas.create_line(self.w, 0, 0, self.h, fill="#888888")

        elif mtype == "motion":
            bg_c, fg_c = mode[1], mode[2]
            self.canvas.configure(bg=bg_c)
            self.box_x = 0
            self.animate_motion(fg_c)

    def animate_motion(self, fg_c):
        self.canvas.delete("anim")
        speed = max(12, self.w // 100)
        self.box_x = (self.box_x + speed) % self.w
        y1 = self.h // 2 - 60
        y2 = self.h // 2 + 60
        self.canvas.create_rectangle(self.box_x, y1, self.box_x + 80, y2, fill=fg_c, outline="#FFFFFF", width=1, tags="anim")
        self.canvas.create_rectangle(self.box_x + 35, y1, self.box_x + 45, y2, fill="#000000", outline="", tags="anim")
        self.anim_id = self.root.after(8, lambda: self.animate_motion(fg_c))

if __name__ == "__main__":
    app = MonitorTester()
    app.root.mainloop()
