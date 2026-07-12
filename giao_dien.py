import serial
import serial.tools.list_ports
import tkinter as tk
from tkinter import ttk
import threading
import time

# --- CẤU HÌNH ---
SERIAL_PORT = 'COM10'
BAUD_RATE = 9600


class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HỆ THỐNG GIÁM SÁT GẠT MƯA - TRAMPOLINE OS")
        self.root.geometry("700x450")
        self.root.configure(bg="#2c3e50")

        # Variables (Lưu trữ giá trị hiển thị)
        self.setpoint_var = tk.StringVar(value="0 %")
        self.current_var = tk.StringVar(value="0 %")
        self.pwm_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Đang chờ dữ liệu...")

        self.setup_ui()

        # Serial Thread
        self.running = True
        self.thread = threading.Thread(target=self.read_serial)
        self.thread.daemon = True
        self.thread.start()

    def setup_ui(self):
        # Header (Tiêu đề hệ thống)
        lbl_title = tk.Label(self.root, text="ENGINE COOLING SYSTEM",
                             font=("Segoe UI", 22, "bold"), bg="#2c3e50", fg="#ecf0f1")
        lbl_title.pack(pady=(30, 10))

        lbl_subtitle = tk.Label(self.root, text="Real-time Monitoring via CAN Bus",
                                font=("Segoe UI", 10), bg="#2c3e50", fg="#bdc3c7")
        lbl_subtitle.pack(pady=(0, 20))

        # Frame chứa 3 đồng hồ số (Cards)
        frame_data = tk.Frame(self.root, bg="#2c3e50")
        frame_data.pack(expand=True, fill="both")

        # Cấu hình 3 cột cho Card
        frame_data.columnconfigure(0, weight=1)
        frame_data.columnconfigure(1, weight=1)
        frame_data.columnconfigure(2, weight=1)

        # 1. Card Setpoint (Màu Cam)
        self.create_card(frame_data, "SETPOINT", self.setpoint_var, "#e67e22", 0)

        # 2. Card Current Temp (Màu Đỏ)
        self.create_card(frame_data, "CURRENT TEMP", self.current_var, "#e74c3c", 1)

        # 3. Card PWM Duty (Màu Xanh Dương)
        self.create_card(frame_data, "FAN PWM", self.pwm_var, "#3498db", 2)

        # Status Bar (Thanh trạng thái dưới cùng)
        lbl_status = tk.Label(self.root, textvariable=self.status_var,
                              bg="#34495e", fg="#bdc3c7", font=("Consolas", 9), anchor="w")
        lbl_status.pack(side="bottom", fill="x", ipady=5)

    def create_card(self, parent, title, variable, color, col_index):
        # Tạo khung bo góc nhẹ cho Card
        card = tk.Frame(parent, bg="white", highlightbackground="#34495e", highlightthickness=1)
        card.grid(row=0, column=col_index, padx=15, pady=10, sticky="nsew")

        # Tiêu đề Card
        tk.Label(card, text=title, font=("Segoe UI", 11, "bold"),
                 fg="#7f8c8d", bg="white").pack(pady=(25, 5))

        # Giá trị hiển thị chính
        tk.Label(card, textvariable=variable, font=("Helvetica", 32, "bold"),
                 fg=color, bg="white").pack(pady=(5, 15))

        # Trang trí thêm một đường gạch dưới màu tương ứng
        line = tk.Frame(card, bg=color, height=4)
        line.pack(side="bottom", fill="x")

    def read_serial(self):
        while self.running:
            try:
                # Thử mở cổng Serial nếu chưa mở
                ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
                self.status_var.set(f"Đã kết nối: {SERIAL_PORT}")

                while self.running:
                    if ser.in_waiting > 0:
                        try:
                            line = ser.readline().decode('utf-8').strip()
                            # Xử lý định dạng: "S:xx,C:xx,P:xxx"
                            if line.startswith("S:") and "," in line:
                                parts = line.split(',')
                                if len(parts) == 3:
                                    # Tách lấy phần số sau dấu ":"
                                    sp = parts[0].split(':')[1]
                                    cur = parts[1].split(':')[1]
                                    pwm = parts[2].split(':')[1]

                                    # Cập nhật vào các biến Stringvar để UI tự đổi màu
                                    self.setpoint_var.set(f"{sp}")
                                    self.current_var.set(f"{cur}")
                                    self.pwm_var.set(f"{pwm}")
                        except Exception:
                            continue
                    time.sleep(0.01)  # Tránh chiếm dụng CPU
            except serial.SerialException:
                self.status_var.set(f"Lỗi: Không tìm thấy {SERIAL_PORT}. Đang thử lại...")
                time.sleep(2)  # Đợi 2 giây rồi thử lại

    def on_closing(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    # Xử lý khi nhấn nút thoát
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()