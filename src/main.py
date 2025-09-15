import tkinter as tk
from tkinter import ttk, Label
from threading import Thread
import cv2
from PIL import Image, ImageTk
import time

class PlayerWindow(ttk.Frame):
    def __init__(self, parent):
        ttk.Frame.__init__(self, parent)
        self.parent = parent

        self.stream1_var = tk.StringVar(value="rtsp://username:password@ip_address:port/stream1")
        self.stream2_var = tk.StringVar(value="rtsp://username:password@ip_address:port/stream2")

        self.create_widgets()
        self.stop_flag = False
        self.panel1.bind("<Configure>", self.on_panel_resize)
        self.panel_width = 640
        self.panel_height = 360

    def create_widgets(self):
        stream1_label = ttk.Label(self, text="Stream 1:")
        stream1_label.pack(anchor=tk.W, padx=10, pady=5)
        stream1_url_entry = ttk.Entry(self, textvariable=self.stream1_var, width=50)
        stream1_url_entry.pack(anchor=tk.W, padx=10, pady=5)
        stream2_label = ttk.Label(self, text="Stream 2:")
        stream2_label.pack(anchor=tk.W, padx=10, pady=5)
        stream2_url_entry = ttk.Entry(self, textvariable=self.stream2_var, width=50)
        stream2_url_entry.pack(anchor=tk.W, padx=10, pady=5)
        play_button = ttk.Button(self, text="Play Picture-in-Picture", command=self.play_pip)
        play_button.pack(anchor=tk.W, padx=10, pady=5)
        self.panel1 = Label(self)
        self.panel1.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)

    def on_panel_resize(self, event):
        self.panel_width = max(event.width, 100)
        self.panel_height = max(event.height, 100)

    def play_pip(self):
        self.stop_flag = False
        Thread(target=self._start_pip_stream, daemon=True).start()

    def _start_pip_stream(self):
        cap1 = cv2.VideoCapture(self.stream1_var.get())
        cap2 = cv2.VideoCapture(self.stream2_var.get())
        if hasattr(cv2, 'CAP_PROP_BUFFERSIZE'):
            cap1.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap2.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if not cap1.isOpened() or not cap2.isOpened():
            print("无法打开流")
            return
        while not self.stop_flag:
            start_time = time.time()
            # 丢弃缓冲区旧帧，只取最新帧
            for _ in range(5):
                ret1, frame1 = cap1.read()
                ret2, frame2 = cap2.read()
            if not ret1 or not ret2:
                break
            frame1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2RGB)
            frame1 = cv2.resize(frame1, (self.panel_width, self.panel_height))
            h, w, _ = frame1.shape
            pip_w, pip_h = w // 3, h // 3
            frame2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2RGB)
            frame2 = cv2.resize(frame2, (pip_w, pip_h))
            x_offset = w - pip_w - 10
            y_offset = h - pip_h - 10
            frame1[y_offset:y_offset+pip_h, x_offset:x_offset+pip_w] = frame2
            img = Image.fromarray(frame1)
            imgtk = ImageTk.PhotoImage(image=img)
            self.panel1.after(0, self._update_panel, imgtk)
            # 控制最大帧率
            elapsed = time.time() - start_time
            delay = max(0, 1/25 - elapsed)  # 25fps
            time.sleep(delay)
        cap1.release()
        cap2.release()

    def _update_panel(self, imgtk):
        self.panel1.imgtk = imgtk
        self.panel1.config(image=imgtk)

if __name__ == "__main__":
    def main():
        root = tk.Tk()
        root.title("RTSP Player App")
        player_window = PlayerWindow(root)
        player_window.pack(fill=tk.BOTH, expand=True)
        root.mainloop()
    main()