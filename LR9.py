import tkinter as tk
from tkinter import ttk

class Point:
    def __init__(self, x, y, z=0):
        self.x = x
        self.y = y
        self.z = z

class Line:
    def __init__(self, start, end):
        self.start = start
        self.end = end

class CohenSutherlandClipper:
    def __init__(self, xmin, ymin, xmax, ymax):
        self.xmin = xmin
        self.ymin = ymin
        self.xmax = xmax
        self.ymax = ymax

        self.INSIDE = 0
        self.LEFT = 1
        self.RIGHT = 2
        self.BOTTOM = 4
        self.TOP = 8

    def compute_code(self, point):
        code = self.INSIDE

        if point.x < self.xmin:
            code |= self.LEFT
        elif point.x > self.xmax:
            code |= self.RIGHT

        if point.y < self.ymin:
            code |= self.BOTTOM
        elif point.y > self.ymax:
            code |= self.TOP

        return code

    def clip_line(self, line):
        start = Point(line.start.x, line.start.y)
        end = Point(line.end.x, line.end.y)

        code1 = self.compute_code(start)
        code2 = self.compute_code(end)
        accept = False

        while True:
            if code1 == 0 and code2 == 0:
                accept = True
                break
            elif (code1 & code2) != 0:
                break
            else:
                code_out = code1 if code1 != 0 else code2
                x, y = 0, 0

                if code_out & self.TOP:
                    x = start.x + (end.x - start.x) * (self.ymax - start.y) / (end.y - start.y)
                    y = self.ymax
                elif code_out & self.BOTTOM:
                    x = start.x + (end.x - start.x) * (self.ymin - start.y) / (end.y - start.y)
                    y = self.ymin
                elif code_out & self.RIGHT:
                    y = start.y + (end.y - start.y) * (self.xmax - start.x) / (end.x - start.x)
                    x = self.xmax
                elif code_out & self.LEFT:
                    y = start.y + (end.y - start.y) * (self.xmin - start.x) / (end.x - start.x)
                    x = self.xmin

                if code_out == code1:
                    start.x = x
                    start.y = y
                    code1 = self.compute_code(start)
                else:
                    end.x = x
                    end.y = y
                    code2 = self.compute_code(end)

        if accept:
            return Line(Point(start.x, start.y), Point(end.x, end.y))
        else:
            return None


class MidpointClipper:
    def __init__(self, xmin, ymin, xmax, ymax):
        self.xmin = xmin
        self.ymin = ymin
        self.xmax = xmax
        self.ymax = ymax

    def compute_code(self, point):
        code = 0

        if point.x < self.xmin:
            code |= 1
        elif point.x > self.xmax:
            code |= 2

        if point.y < self.ymin:
            code |= 4
        elif point.y > self.ymax:
            code |= 8

        return code

    def clip_line(self, line):
        def midpoint(p1, p2):
            return Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)

        def is_inside(point):
            return (self.xmin <= point.x <= self.xmax and
                    self.ymin <= point.y <= self.ymax)

        start = Point(line.start.x, line.start.y)
        end = Point(line.end.x, line.end.y)

        start_code = self.compute_code(start)
        end_code = self.compute_code(end)

        if start_code == 0 and end_code == 0:
            return Line(start, end)

        if (start_code & end_code) != 0:
            return None

        max_iterations = 100
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            if (abs(start.x - end.x) < 1e-6 and abs(start.y - end.y) < 1e-6):
                if is_inside(start) and is_inside(end):
                    return Line(start, end)
                else:
                    return None

            if start_code == 0 and end_code != 0:
                temp_start = Point(start.x, start.y)
                temp_end = Point(end.x, end.y)

                for _ in range(20):
                    mid = midpoint(temp_start, temp_end)
                    mid_code = self.compute_code(mid)

                    if mid_code == 0:
                        temp_start = mid
                    else:
                        temp_end = mid

                return Line(start, temp_start)

            elif end_code == 0 and start_code != 0:
                temp_start = Point(start.x, start.y)
                temp_end = Point(end.x, end.y)

                for _ in range(20):
                    mid = midpoint(temp_start, temp_end)
                    mid_code = self.compute_code(mid)

                    if mid_code == 0:
                        temp_end = mid
                    else:
                        temp_start = mid

                return Line(temp_end, end)

            mid = midpoint(start, end)
            mid_code = self.compute_code(mid)

            if mid_code == 0:
                first_half = self.clip_line(Line(start, mid))
                second_half = self.clip_line(Line(mid, end))

                if first_half and second_half:
                    return Line(first_half.start, second_half.end)
                elif first_half:
                    return first_half
                elif second_half:
                    return second_half
                else:
                    return None
            else:
                if mid_code & start_code:
                    start = mid
                    start_code = mid_code
                else:
                    end = mid
                    end_code = mid_code

        return None

class ThreeDClipper:
    def __init__(self, xmin, ymin, zmin, xmax, ymax, zmax):
        self.xmin = xmin
        self.ymin = ymin
        self.zmin = zmin
        self.xmax = xmax
        self.ymax = ymax
        self.zmax = zmax

    def compute_code_3d(self, point):
        code = 0

        if point.x < self.xmin:
            code |= 1
        elif point.x > self.xmax:
            code |= 2

        if point.y < self.ymin:
            code |= 4
        elif point.y > self.ymax:
            code |= 8

        if point.z < self.zmin:
            code |= 16
        elif point.z > self.zmax:
            code |= 32

        return code

    def clip_line_3d(self, line):
        start = Point(line.start.x, line.start.y, line.start.z)
        end = Point(line.end.x, line.end.y, line.end.z)

        code1 = self.compute_code_3d(start)
        code2 = self.compute_code_3d(end)
        accept = False

        while True:
            if code1 == 0 and code2 == 0:
                accept = True
                break
            elif (code1 & code2) != 0:
                break
            else:
                code_out = code1 if code1 != 0 else code2
                x, y, z = 0, 0, 0

                if code_out & 32:
                    t = (self.zmax - start.z) / (end.z - start.z)
                    x = start.x + t * (end.x - start.x)
                    y = start.y + t * (end.y - start.y)
                    z = self.zmax
                elif code_out & 16:
                    t = (self.zmin - start.z) / (end.z - start.z)
                    x = start.x + t * (end.x - start.x)
                    y = start.y + t * (end.y - start.y)
                    z = self.zmin
                elif code_out & 8:
                    t = (self.ymax - start.y) / (end.y - start.y)
                    x = start.x + t * (end.x - start.x)
                    y = self.ymax
                    z = start.z + t * (end.z - start.z)
                elif code_out & 4:
                    t = (self.ymin - start.y) / (end.y - start.y)
                    x = start.x + t * (end.x - start.x)
                    y = self.ymin
                    z = start.z + t * (end.z - start.z)
                elif code_out & 2:
                    t = (self.xmax - start.x) / (end.x - start.x)
                    x = self.xmax
                    y = start.y + t * (end.y - start.y)
                    z = start.z + t * (end.z - start.z)
                elif code_out & 1:
                    t = (self.xmin - start.x) / (end.x - start.x)
                    x = self.xmin
                    y = start.y + t * (end.y - start.y)
                    z = start.z + t * (end.z - start.z)

                if code_out == code1:
                    start.x, start.y, start.z = x, y, z
                    code1 = self.compute_code_3d(start)
                else:
                    end.x, end.y, end.z = x, y, z
                    code2 = self.compute_code_3d(end)

        if accept:
            return Line(Point(start.x, start.y, start.z), Point(end.x, end.y, end.z))
        else:
            return None

class LineClippingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Алгоритмы отсечения отрезков")
        self.root.geometry("700x700")

        self.lines = []
        self.clipped_lines = []
        self.window = None
        self.is_drawing_window = False
        self.temp_window_points = []
        self.current_algorithm = "Сазерленд-Коэн"
        self.is_3d_mode = False
        self.z_range = 100

        self.create_widgets()

        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Motion>", self.on_canvas_motion)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)

    def create_widgets(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        control_frame = tk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))

        algo_frame = tk.Frame(control_frame)
        algo_frame.pack(fill=tk.X, pady=5)

        tk.Label(algo_frame, text="Алгоритм:").pack(side=tk.LEFT)

        self.algo_var = tk.StringVar(value="Сазерленд-Коэн")
        algorithms = ["Сазерленд-Коэн", "Разбиение средней точкой", "Трехмерное отсечение"]
        algo_combo = ttk.Combobox(algo_frame, textvariable=self.algo_var, values=algorithms, state="readonly")
        algo_combo.pack(side=tk.LEFT, padx=5)
        algo_combo.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        btn_frame = tk.Frame(control_frame)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="Задать окно", command=self.set_window_mode).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Добавить отрезок", command=self.set_line_mode).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Выполнить отсечение", command=self.perform_clipping).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Очистить всё", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        self.info_label = tk.Label(control_frame, text="Нажмите 'Задать окно' чтобы определить область отсечения",
                                   font=("Arial", 10))
        self.info_label.pack(pady=5)

        self.canvas = tk.Canvas(main_frame, bg="white", width=880, height=550)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.stats_label = tk.Label(main_frame, text="", font=("Arial", 9))
        self.stats_label.pack()

    def on_algorithm_change(self, event):
        self.current_algorithm = self.algo_var.get()
        self.is_3d_mode = (self.current_algorithm == "Трехмерное отсечение")

        if self.is_3d_mode:
            self.info_label.config(text="Трехмерный режим: используйте колесо мыши для изменения Z-координаты")
        else:
            self.info_label.config(text="Двухмерный режим: кликните чтобы задать отрезки")

        self.redraw_canvas()

    def set_window_mode(self):
        self.is_drawing_window = True
        self.temp_window_points = []
        if self.is_3d_mode:
            self.info_label.config(text="Трехмерный: кликните дважды для окна в XY-плоскости (Z=0)")
        else:
            self.info_label.config(text="Кликните дважды чтобы задать противоположные углы окна")

    def set_line_mode(self):
        self.is_drawing_window = False
        if self.is_3d_mode:
            self.info_label.config(text="Трехмерный: кликните дважды для отрезка (используйте колесо мыши для Z)")
        else:
            self.info_label.config(text="Кликните дважды чтобы задать начало и конец отрезка")

    def on_canvas_click(self, event):
        if self.is_drawing_window:
            z = getattr(self, 'current_z', 0)
            self.temp_window_points.append(Point(event.x, event.y, z))

            if len(self.temp_window_points) == 2:
                x1, y1 = self.temp_window_points[0].x, self.temp_window_points[0].y
                x2, y2 = self.temp_window_points[1].x, self.temp_window_points[1].y

                self.window = {
                    'xmin': min(x1, x2),
                    'ymin': min(y1, y2),
                    'xmax': max(x1, x2),
                    'ymax': max(y1, y2),
                    'zmin': -self.z_range,
                    'zmax': self.z_range
                }

                self.redraw_canvas()
                self.info_label.config(text="Окно задано. Теперь можно добавлять отрезки")
                self.is_drawing_window = False
        else:
            if not hasattr(self, 'temp_line_points'):
                self.temp_line_points = []

            z = getattr(self, 'current_z', 0)
            self.temp_line_points.append(Point(event.x, event.y, z))

            if len(self.temp_line_points) == 2:
                self.lines.append(Line(self.temp_line_points[0], self.temp_line_points[1]))
                self.temp_line_points = []
                self.redraw_canvas()
                self.info_label.config(text=f"Отрезок добавлен. Всего отрезков: {len(self.lines)}")

    def on_canvas_motion(self, event):
        if self.is_drawing_window and self.temp_window_points:
            self.redraw_canvas()
            points = self.temp_window_points + [Point(event.x, event.y, 0)]
            if len(points) >= 1:
                x1, y1 = points[0].x, points[0].y
                x2, y2 = event.x, event.y
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="blue", width=2, dash=(4, 2))
        elif hasattr(self, 'temp_line_points') and self.temp_line_points:
            self.redraw_canvas()
            start = self.temp_line_points[0]
            z_info = f" Z={getattr(self, 'current_z', 0):.1f}" if self.is_3d_mode else ""
            self.canvas.create_line(start.x, start.y, event.x, event.y, fill="red", width=2, dash=(4, 2))

            if self.is_3d_mode:
                self.canvas.create_text(event.x, event.y - 10, text=f"Z={getattr(self, 'current_z', 0):.1f}",
                                        fill="blue", font=("Arial", 8))

    def on_mouse_wheel(self, event):
        if self.is_3d_mode:
            delta = 1 if event.delta > 0 else -1
            if not hasattr(self, 'current_z'):
                self.current_z = 0
            self.current_z = max(-self.z_range, min(self.z_range, self.current_z + delta * 5))
            self.info_label.config(text=f"Трехмерный режим: текущая Z-координата = {self.current_z:.1f}")

    def perform_clipping(self):
        if not self.window:
            self.info_label.config(text="Сначала задайте окно отсечения!")
            return

        if not self.lines:
            self.info_label.config(text="Нет отрезков для отсечения!")
            return

        self.clipped_lines = []

        if self.current_algorithm == "Сазерленд-Коэн":
            clipper = CohenSutherlandClipper(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line(line)
                if clipped_line:
                    self.clipped_lines.append(clipped_line)

        elif self.current_algorithm == "Разбиение средней точкой":
            clipper = MidpointClipper(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line(line)
                if clipped_line:
                    self.clipped_lines.append(clipped_line)

        elif self.current_algorithm == "Трехмерное отсечение":
            clipper = ThreeDClipper(
                self.window['xmin'], self.window['ymin'], self.window['zmin'],
                self.window['xmax'], self.window['ymax'], self.window['zmax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line_3d(line)
                if clipped_line:
                    self.clipped_lines.append(self.project_3d_to_2d(clipped_line))

        self.redraw_canvas()
        self.update_stats()

    def project_3d_to_2d(self, line_3d):
        return Line(
            Point(line_3d.start.x, line_3d.start.y),
            Point(line_3d.end.x, line_3d.end.y)
        )

    def redraw_canvas(self):
        self.canvas.delete("all")

        if self.window:
            self.canvas.create_rectangle(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax'],
                outline="blue", width=3
            )

            if self.is_3d_mode:
                self.canvas.create_text(
                    self.window['xmin'], self.window['ymin'] - 15,
                    text=f"Z-диапазон: [{self.window['zmin']}, {self.window['zmax']}]",
                    fill="blue", font=("Arial", 9), anchor="w"
                )

        for i, line in enumerate(self.lines):
            color = "gray"
            width = 2
            dash = (2, 2)

            if self.is_3d_mode and hasattr(line.start, 'z'):
                mid_x = (line.start.x + line.end.x) / 2
                mid_y = (line.start.y + line.end.y) / 2
                z_start = getattr(line.start, 'z', 0)
                z_end = getattr(line.end, 'z', 0)
                self.canvas.create_text(mid_x, mid_y, text=f"Z:{z_start:.0f}-{z_end:.0f}",
                                        fill="green", font=("Arial", 7))

            self.canvas.create_line(
                line.start.x, line.start.y,
                line.end.x, line.end.y,
                fill=color, width=width, dash=dash
            )

        for line in self.clipped_lines:
            self.canvas.create_line(
                line.start.x, line.start.y,
                line.end.x, line.end.y,
                fill="red", width=3
            )

    def update_stats(self):
        total_lines = len(self.lines)
        visible_lines = len(self.clipped_lines)
        clipped_lines = total_lines - visible_lines

        stats_text = (f"Всего отрезков: {total_lines} | "
                      f"Видимых: {visible_lines} | "
                      f"Отсечено: {clipped_lines} | "
                      f"Алгоритм: {self.current_algorithm}")

        self.stats_label.config(text=stats_text)
        self.info_label.config(text=f"Отсечение выполнено. Видимых отрезков: {visible_lines}")

    def clear_all(self):
        self.lines = []
        self.clipped_lines = []
        self.window = None
        self.is_drawing_window = False
        self.temp_window_points = []
        if hasattr(self, 'temp_line_points'):
            self.temp_line_points = []
        if hasattr(self, 'current_z'):
            self.current_z = 0

        self.canvas.delete("all")
        self.stats_label.config(text="")
        self.info_label.config(text="Нажмите 'Задать окно' чтобы определить область отсечения")

def main():
    root = tk.Tk()
    app = LineClippingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()