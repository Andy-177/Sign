import tkinter as tk
from tkinter import ttk
import hashlib
from tkinter import messagebox

class DrawingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sign")  # 修改窗口标题为 "Sign"

        # 设置窗口大小
        self.root.geometry("600x350")

        # 创建文本框
        self.label_frame = ttk.Frame(root)
        self.label_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        self.label = ttk.Label(self.label_frame, text="Please sign the artboard below", font=("Arial", 12))
        self.label.pack()

        # 创建画布
        self.canvas = tk.Canvas(root, width=400, height=200, bg='white', highlightthickness=1, highlightbackground="black")
        self.canvas.pack(side=tk.TOP, padx=10, pady=10)

        # 绑定鼠标事件
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<Button-1>", self.start_draw)

        # 创建按钮
        self.button_frame = ttk.Frame(root)
        self.button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        self.print_button = ttk.Button(self.button_frame, text="Sign", command=self.generate_hash, style="TButton")
        self.print_button.pack(pady=20)

        # 用于存储黑色像素点
        self.black_pixels = set()
        self.drawing = False
        self.last_x = None
        self.last_y = None

        # 用于存储最终哈希值
        self.final_hash = None

    def start_draw(self, event):
        self.drawing = True
        self.last_x = event.x
        self.last_y = event.y

    def draw(self, event):
        if not self.drawing:
            return
        x, y = event.x, event.y
        self.canvas.create_line(self.last_x, self.last_y, x, y, fill='black', width=2, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self.add_pixels_to_set(self.last_x, self.last_y, x, y)
        self.last_x = x
        self.last_y = y

    def add_pixels_to_set(self, x1, y1, x2, y2):
        # Bresenham's line algorithm to get all pixels between two points
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        while True:
            self.black_pixels.add((x1, y1))
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy

    def generate_hash(self):
        if not self.black_pixels:
            # 如果没有绘制任何内容，弹出提示框
            messagebox.showwarning("Warning", "You didn't sign the artboard.")
            return

        x_values = []
        y_values = []
        for pixel in self.black_pixels:
            x_values.append(str(pixel[0]))
            y_values.append(str(pixel[1]))
        
        x_str = ''.join(x_values)
        y_str = ''.join(y_values)
        
        # 计算 SHA-256 哈希值
        x_hash = hashlib.sha256(x_str.encode()).hexdigest()
        y_hash = hashlib.sha256(y_str.encode()).hexdigest()
        
        # 取哈希值的首位相连
        combined_hash = x_hash[0] + y_hash[0]
        
        # 对新字符串再次进行 SHA-256 哈希运算
        self.final_hash = hashlib.sha256(combined_hash.encode()).hexdigest()
        
        self.root.destroy()

def signer():
    root = tk.Tk()
    app = DrawingApp(root)
    root.mainloop()
    return app.final_hash
