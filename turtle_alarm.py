import tkinter as tk
import threading
import time
from PIL import Image, ImageDraw
import pystray

INTERVAL_MINUTES = 30
TURTLE_COLOR = "#4CAF50"
SHELL_COLOR = "#2E7D32"
BUBBLE_COLOR = "#FFFDE7"
MESSAGE = "거북목 피세요!\n목을 뒤로 당기세요 🐢"


def draw_turtle(canvas, cx, cy):
    """캔버스에 거북이 그리기"""
    # 몸통
    canvas.create_oval(cx - 40, cy - 25, cx + 40, cy + 25,
                       fill=TURTLE_COLOR, outline=SHELL_COLOR, width=2, tags="turtle")
    # 등껍질 무늬
    canvas.create_oval(cx - 25, cy - 18, cx + 25, cy + 18,
                       fill=SHELL_COLOR, outline="", tags="turtle")
    canvas.create_line(cx, cy - 18, cx, cy + 18, fill=TURTLE_COLOR, width=2, tags="turtle")
    canvas.create_line(cx - 25, cy, cx + 25, cy, fill=TURTLE_COLOR, width=2, tags="turtle")
    canvas.create_line(cx - 18, cy - 13, cx + 18, cy + 13, fill=TURTLE_COLOR, width=2, tags="turtle")
    canvas.create_line(cx + 18, cy - 13, cx - 18, cy + 13, fill=TURTLE_COLOR, width=2, tags="turtle")
    # 머리
    canvas.create_oval(cx + 30, cy - 12, cx + 58, cy + 12,
                       fill=TURTLE_COLOR, outline=SHELL_COLOR, width=2, tags="turtle")
    # 눈
    canvas.create_oval(cx + 47, cy - 8, cx + 53, cy - 2,
                       fill="white", outline="", tags="turtle")
    canvas.create_oval(cx + 49, cy - 6, cx + 52, cy - 3,
                       fill="black", outline="", tags="turtle")
    # 다리 4개
    for lx, ly, lx2, ly2 in [
        (cx - 30, cy + 18, cx - 48, cy + 38),
        (cx - 10, cy + 22, cx - 18, cy + 42),
        (cx + 10, cy + 22, cx + 18, cy + 42),
        (cx + 28, cy + 18, cx + 45, cy + 38),
    ]:
        canvas.create_oval(lx - 8, ly - 6, lx2 + 8, ly2 + 6,
                           fill=TURTLE_COLOR, outline=SHELL_COLOR, width=1, tags="turtle")
    # 꼬리
    canvas.create_oval(cx - 52, cy - 5, cx - 38, cy + 5,
                       fill=TURTLE_COLOR, outline=SHELL_COLOR, width=1, tags="turtle")


def show_alarm():
    """거북이 알림 창 표시"""
    win = tk.Toplevel()
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.attributes("-transparentcolor", "white")
    win.configure(bg="white")

    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()

    win_w = 340
    win_h = 200
    x = screen_w - win_w - 20

    win.geometry(f"{win_w}x{win_h}+{x}+{screen_h}")

    canvas = tk.Canvas(win, width=win_w, height=win_h,
                       bg="white", highlightthickness=0)
    canvas.pack()

    # 말풍선
    bx1, by1, bx2, by2 = 10, 10, 260, 90
    r = 15
    canvas.create_polygon(
        bx1 + r, by1,
        bx2 - r, by1,
        bx2, by1 + r,
        bx2, by2 - r,
        bx2 - r, by2,
        180, by2,
        170, by2 + 20,
        155, by2,
        bx1 + r, by2,
        bx1, by2 - r,
        bx1, by1 + r,
        fill=BUBBLE_COLOR, outline="#FFA000", width=2, smooth=True, tags="bubble"
    )
    canvas.create_text(135, 50, text=MESSAGE, font=("맑은 고딕", 13, "bold"),
                       fill="#E65100", justify="center", tags="bubble")

    # 거북이
    draw_turtle(canvas, 80, 150)

    # 슬라이드 업 애니메이션
    steps = 30
    target_y = screen_h - win_h - 50

    def slide_up():
        current_y = screen_h
        step_size = (current_y - target_y) / steps
        for i in range(steps):
            current_y -= step_size
            win.geometry(f"{win_w}x{win_h}+{x}+{int(current_y)}")
            win.update()
            time.sleep(0.02)

        time.sleep(4)
        slide_down()

    def slide_down():
        current_y = target_y
        bottom_y = screen_h + win_h
        step_size = (bottom_y - current_y) / steps
        for i in range(steps):
            current_y += step_size
            win.geometry(f"{win_w}x{win_h}+{x}+{int(current_y)}")
            win.update()
            time.sleep(0.02)
        win.destroy()

    threading.Thread(target=slide_up, daemon=True).start()


class TurtleNeckApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()  # 메인 창 숨기기
        self.running = True
        self._start_tray()
        self._schedule_alarm()

    def _schedule_alarm(self):
        def timer_loop():
            while self.running:
                time.sleep(INTERVAL_MINUTES * 60)
                if self.running:
                    self.root.after(0, show_alarm)

        threading.Thread(target=timer_loop, daemon=True).start()

    def _make_tray_icon(self):
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # 간단한 거북이 모양 아이콘
        d.ellipse([8, 16, 56, 48], fill="#4CAF50")
        d.ellipse([16, 20, 48, 44], fill="#2E7D32")
        d.ellipse([48, 22, 62, 38], fill="#4CAF50")  # 머리
        return img

    def _start_tray(self):
        icon_img = self._make_tray_icon()

        menu = pystray.Menu(
            pystray.MenuItem("지금 알림 보기", lambda: self.root.after(0, show_alarm)),
            pystray.MenuItem("종료", self._quit),
        )
        self.tray = pystray.Icon("거북목알리미", icon_img, "거북목 알리미", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def _quit(self):
        self.running = False
        self.tray.stop()
        self.root.after(0, self.root.destroy)

    def run(self):
        # 시작하자마자 한 번 알림
        self.root.after(2000, show_alarm)
        self.root.mainloop()


if __name__ == "__main__":
    app = TurtleNeckApp()
    app.run()
