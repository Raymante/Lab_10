import tkinter as tk
from tkinter import ttk
import numpy as np


class CurveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Алгоритмы построения кривых и поверхностей - Вариант 10")
        self.root.geometry("1000x700")

        self.control_points = []
        self.bezier_points = []
        self.surface_points = []
        self.current_step = 0
        self.subdivisions = 5
        self.current_method = "Безье 2-й степени"
        self.t_value = 0.5
        self.surface_u = 0.5
        self.surface_v = 0.5

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # Вариант 10: пункты 1, 2, 4
        method_frame = ttk.LabelFrame(left_frame, text="Метод построения (Вариант 10)")
        method_frame.pack(fill=tk.X, pady=(0, 10))

        self.method_var = tk.StringVar(value="Безье 2-й степени")
        methods = [
            ("1. Квадратичная кривая Безье", "Безье 2-й степени"),
            ("2. Кубическая кривая Безье", "Безье 3-й степени"),
            ("4. Поверхность Безье", "Поверхность Безье")
        ]

        for text, value in methods:
            ttk.Radiobutton(method_frame, text=text, variable=self.method_var,
                            value=value, command=self.method_changed).pack(anchor=tk.W, pady=2)

        points_frame = ttk.LabelFrame(left_frame, text="Управление точками")
        points_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(points_frame, text="Добавить точку",
                   command=self.add_point_mode).pack(fill=tk.X, pady=2)
        ttk.Button(points_frame, text="Очистить все точки",
                   command=self.clear_points).pack(fill=tk.X, pady=2)

        # Параметры для кривых Безье
        bezier_params_frame = ttk.LabelFrame(left_frame, text="Параметры кривых Безье")
        bezier_params_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(bezier_params_frame, text="Параметр t (0-1):").pack(anchor=tk.W)
        self.t_var = tk.StringVar(value="0.5")
        t_entry = ttk.Entry(bezier_params_frame, textvariable=self.t_var)
        t_entry.pack(fill=tk.X, pady=(0, 5))
        ttk.Button(bezier_params_frame, text="Применить t",
                   command=self.update_t_value).pack(fill=tk.X)

        # Параметры для поверхности Безье
        surface_params_frame = ttk.LabelFrame(left_frame, text="Параметры поверхности")
        surface_params_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(surface_params_frame, text="u (0-1):").pack(anchor=tk.W)
        self.u_var = tk.StringVar(value="0.5")
        u_entry = ttk.Entry(surface_params_frame, textvariable=self.u_var)
        u_entry.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(surface_params_frame, text="v (0-1):").pack(anchor=tk.W)
        self.v_var = tk.StringVar(value="0.5")
        v_entry = ttk.Entry(surface_params_frame, textvariable=self.v_var)
        v_entry.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(surface_params_frame, text="Применить u,v",
                   command=self.update_uv_values).pack(fill=tk.X)

        params_frame = ttk.LabelFrame(left_frame, text="Параметры построения")
        params_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(params_frame, text="Количество разбиений:").pack(anchor=tk.W)
        self.subdivisions_var = tk.StringVar(value="5")
        subdivisions_entry = ttk.Entry(params_frame, textvariable=self.subdivisions_var)
        subdivisions_entry.pack(fill=tk.X)

        control_frame = ttk.LabelFrame(left_frame, text="Управление построением")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(control_frame, text="Построить полностью",
                   command=self.build_full).pack(fill=tk.X, pady=2)
        ttk.Button(control_frame, text="Следующий шаг",
                   command=self.next_step).pack(fill=tk.X, pady=2)
        ttk.Button(control_frame, text="Сбросить шаги",
                   command=self.reset_steps).pack(fill=tk.X, pady=2)

        display_frame = ttk.LabelFrame(left_frame, text="Отображение (п.6)")
        display_frame.pack(fill=tk.X)

        self.show_control_var = tk.BooleanVar(value=True)
        self.show_refined_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(display_frame, text="Исходные точки контрольного полигона",
                        variable=self.show_control_var,
                        command=self.redraw).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(display_frame, text="Вершины уточненного полигона",
                        variable=self.show_refined_var,
                        command=self.redraw).pack(anchor=tk.W, pady=2)

        info_frame = ttk.LabelFrame(left_frame, text="Информация")
        info_frame.pack(fill=tk.X, pady=(10, 0))

        self.info_text = tk.Text(info_frame, height=10, width=35)
        self.info_text.pack(fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right_frame, bg="white", width=600, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<Button-1>", self.canvas_click)
        self.canvas.bind("<B1-Motion>", self.canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.canvas_release)

        self.dragging_point = None
        self.update_info()

    def method_changed(self):
        self.current_method = self.method_var.get()
        self.reset_steps()
        self.update_info()
        self.redraw()

    def update_t_value(self):
        try:
            self.t_value = float(self.t_var.get())
            self.t_value = max(0.0, min(1.0, self.t_value))
            self.t_var.set(str(self.t_value))
            if self.current_method in ["Безье 2-й степени", "Безье 3-й степени"]:
                self.redraw()
        except ValueError:
            pass

    def update_uv_values(self):
        try:
            self.surface_u = float(self.u_var.get())
            self.surface_v = float(self.v_var.get())
            self.surface_u = max(0.0, min(1.0, self.surface_u))
            self.surface_v = max(0.0, min(1.0, self.surface_v))
            self.u_var.set(str(self.surface_u))
            self.v_var.set(str(self.surface_v))
            if self.current_method == "Поверхность Безье":
                self.redraw()
        except ValueError:
            pass

    def add_point_mode(self):
        self.info_text.insert(tk.END, "Режим добавления точек: кликните на холсте\n")
        self.info_text.see(tk.END)

    def clear_points(self):
        self.control_points.clear()
        self.bezier_points.clear()
        self.surface_points.clear()
        self.current_step = 0
        self.dragging_point = None
        self.redraw()
        self.update_info()

    def canvas_click(self, event):
        self.dragging_point = None
        for i, (x, y) in enumerate(self.control_points):
            if abs(x - event.x) < 10 and abs(y - event.y) < 10:
                self.dragging_point = i
                return

        if len(self.control_points) < 16:
            point = (event.x, event.y)
            self.control_points.append(point)
            self.reset_steps()
            self.redraw()
            self.update_info()

    def canvas_drag(self, event):
        if self.dragging_point is not None:
            x, y = event.x, event.y
            # Ограничение в пределах холста
            x = max(10, min(790, x))
            y = max(10, min(590, y))
            self.control_points[self.dragging_point] = (x, y)
            self.reset_steps()
            self.redraw()
            self.update_info()

    def canvas_release(self, event):
        self.dragging_point = None

    def update_info(self):
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, f"Метод: {self.current_method}\n")
        self.info_text.insert(tk.END, f"Точек: {len(self.control_points)}\n")

        if self.current_method in ["Безье 2-й степени", "Безье 3-й степени"]:
            required = 3 if self.current_method == "Безье 2-й степени" else 4
            self.info_text.insert(tk.END, f"Требуется точек: {required}\n")
            self.info_text.insert(tk.END, f"Параметр t: {self.t_value:.2f}\n")
        elif self.current_method == "Поверхность Безье":
            self.info_text.insert(tk.END, "Требуется: n×m точек (минимум 3×3)\n")
            self.info_text.insert(tk.END, f"u: {self.surface_u:.2f}, v: {self.surface_v:.2f}\n")

        self.info_text.insert(tk.END, f"Шаг: {self.current_step}/{self.subdivisions}\n")
        self.info_text.insert(tk.END, f"Разбиений: {self.subdivisions}\n\n")

        if self.control_points:
            self.info_text.insert(tk.END, "Точки контроля:\n")
            for i, point in enumerate(self.control_points):
                self.info_text.insert(tk.END, f"{i}: ({point[0]:.0f}, {point[1]:.0f})\n")

    def get_subdivisions(self):
        try:
            self.subdivisions = max(1, min(10, int(self.subdivisions_var.get())))
        except ValueError:
            self.subdivisions = 5
            self.subdivisions_var.set("5")

    def build_full(self):
        self.get_subdivisions()
        self.current_step = self.subdivisions
        self.redraw()

    def next_step(self):
        self.get_subdivisions()
        if self.current_step < self.subdivisions:
            self.current_step += 1
        self.redraw()

    def reset_steps(self):
        self.current_step = 0
        self.redraw()

    def quadratic_bezier_point(self, p0, p1, p2, t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1])

    def quadratic_bezier_subdivision(self, points, t):
        if len(points) != 3:
            return [], []

        p0, p1, p2 = points

        p1_1 = ((1 - t) * p0[0] + t * p1[0], (1 - t) * p0[1] + t * p1[1])
        p2_1 = ((1 - t) * p1[0] + t * p2[0], (1 - t) * p1[1] + t * p2[1])

        p1_2 = ((1 - t) * p1_1[0] + t * p2_1[0], (1 - t) * p1_1[1] + t * p2_1[1])

        left_set = [p0, p1_1, p1_2]
        right_set = [p1_2, p2_1, p2]

        return left_set, right_set, p1_2

    def draw_quadratic_bezier(self):
        if len(self.control_points) < 3:
            return


        points = self.control_points[:3]

        if self.current_step == 0:
            return

        curve_points = []
        for i in range(101):
            t = i / 100
            point = self.quadratic_bezier_point(points[0], points[1], points[2], t)
            curve_points.append(point)

        for i in range(len(curve_points) - 1):
            x1, y1 = curve_points[i]
            x2, y2 = curve_points[i + 1]
            self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=2)

        if self.show_refined_var.get():
            self.draw_bezier_subdivision_steps(points, self.current_step)

    def draw_bezier_subdivision_steps(self, points, steps, x_offset=0, y_offset=0):

        if steps == 0 or len(points) != 3:
            return

        t = self.t_value
        left_set, right_set, curve_point = self.quadratic_bezier_subdivision(points, t)

        for point in left_set[1:]:
            x, y = point
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="green", outline="darkgreen")

        for point in right_set[:-1]:
            x, y = point
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="orange", outline="darkorange")

        x, y = curve_point
        self.canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="red", outline="darkred", width=2)

        if steps > 1:
            self.draw_bezier_subdivision_steps(left_set, steps - 1)
            self.draw_bezier_subdivision_steps(right_set, steps - 1)

    def cubic_bezier_point(self, p0, p1, p2, p3, t):
        return ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0],
                (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])

    def cubic_bezier_subdivision(self, points, t):
        if len(points) != 4:
            return [], [], None

        p0, p1, p2, p3 = points

        p1_1 = ((1 - t) * p0[0] + t * p1[0], (1 - t) * p0[1] + t * p1[1])
        p2_1 = ((1 - t) * p1[0] + t * p2[0], (1 - t) * p1[1] + t * p2[1])
        p3_1 = ((1 - t) * p2[0] + t * p3[0], (1 - t) * p2[1] + t * p3[1])

        p1_2 = ((1 - t) * p1_1[0] + t * p2_1[0], (1 - t) * p1_1[1] + t * p2_1[1])
        p2_2 = ((1 - t) * p2_1[0] + t * p3_1[0], (1 - t) * p2_1[1] + t * p3_1[1])

        p1_3 = ((1 - t) * p1_2[0] + t * p2_2[0], (1 - t) * p1_2[1] + t * p2_2[1])

        left_set = [p0, p1_1, p1_2, p1_3]
        right_set = [p1_3, p2_2, p3_1, p3]

        return left_set, right_set, p1_3

    def draw_cubic_bezier(self):
        if len(self.control_points) < 4:
            return

        points = self.control_points[:4]

        if self.current_step == 0:
            return

        curve_points = []
        for i in range(101):
            t = i / 100
            point = self.cubic_bezier_point(points[0], points[1], points[2], points[3], t)
            curve_points.append(point)

        for i in range(len(curve_points) - 1):
            x1, y1 = curve_points[i]
            x2, y2 = curve_points[i + 1]
            self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=2)

        if self.show_refined_var.get():
            self.draw_cubic_subdivision_steps(points, self.current_step)

    def draw_cubic_subdivision_steps(self, points, steps):
        if steps == 0 or len(points) != 4:
            return

        t = self.t_value
        left_set, right_set, curve_point = self.cubic_bezier_subdivision(points, t)

        colors = ["green", "lightgreen", "darkgreen"]
        for i, point in enumerate(left_set[1:3]):  # пропускаем p0 и p1_3
            x, y = point
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=colors[i], outline="darkgreen")

        for i, point in enumerate(right_set[1:3]):  # пропускаем p1_3 и p3
            x, y = point
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="orange", outline="darkorange")

        x, y = curve_point
        self.canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="red", outline="darkred", width=2)

        if steps > 1:
            self.draw_cubic_subdivision_steps(left_set, steps - 1)
            self.draw_cubic_subdivision_steps(right_set, steps - 1)

    def bezier_surface_point(self, points, n, m, u, v):
        def binomial(n, k):
            if k < 0 or k > n:
                return 0
            return np.math.factorial(n) // (np.math.factorial(k) * np.math.factorial(n - k))

        point = [0, 0]
        for i in range(n + 1):
            for j in range(m + 1):
                if i < len(points) and j < len(points[i]):
                    bern_u = binomial(n, i) * (u ** i) * ((1 - u) ** (n - i))
                    bern_v = binomial(m, j) * (v ** j) * ((1 - v) ** (m - j))
                    coef = bern_u * bern_v
                    point[0] += points[i][j][0] * coef
                    point[1] += points[i][j][1] * coef
        return (point[0], point[1])

    def draw_bezier_surface(self):
        points = self.control_points
        total = len(points)

        n = int(np.sqrt(total))
        m = total // n
        if n * m < total:
            n += 1
            m = total // n

        n = min(n, m)
        m = n

        if n < 2 or m < 2:
            self.canvas.create_text(300, 300, text="Для поверхности нужно больше точек (минимум 3×3)",
                                    fill="gray", font=("Arial", 12))
            return

        grid = []
        for i in range(min(n, len(points))):
            row = []
            for j in range(min(m, len(points) - i * m)):
                idx = i * m + j
                if idx < len(points):
                    row.append(points[idx])
                else:
                    row.append(points[-1])
            grid.append(row)

        n = len(grid) - 1
        m = len(grid[0]) - 1

        if self.current_step == 0:
            return

        steps = 20 * self.current_step

        for j in range(m + 1):
            curve_points = []
            for i in range(steps + 1):
                u = i / steps
                point = self.bezier_surface_point(grid, n, m, u, grid[0][j][1] / 600)  # упрощение
                if j < len(grid[0]):
                    point = self.bezier_surface_point(grid, n, m, u, 0.5)  # для демо
                curve_points.append(point)

            for i in range(len(curve_points) - 1):
                x1, y1 = curve_points[i]
                x2, y2 = curve_points[i + 1]
                self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=1)

        for i in range(n + 1):
            curve_points = []
            for j in range(steps + 1):
                v = j / steps
                point = self.bezier_surface_point(grid, n, m, 0.5, v)  # для демо
                curve_points.append(point)

            for j in range(len(curve_points) - 1):
                x1, y1 = curve_points[j]
                x2, y2 = curve_points[j + 1]
                self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=1)

        if self.show_refined_var.get():
            point = self.bezier_surface_point(grid, n, m, self.surface_u, self.surface_v)
            x, y = point
            self.canvas.create_oval(x - 6, y - 6, x + 6, y + 6, fill="red", outline="darkred", width=2)
            self.canvas.create_text(x, y - 15, text=f"u={self.surface_u:.2f}, v={self.surface_v:.2f}",
                                    fill="darkred", font=("Arial", 8))

    def redraw(self):
        self.canvas.delete("all")

        if not self.control_points:
            self.canvas.create_text(300, 300, text="Кликните на холсте для добавления точек",
                                    fill="gray", font=("Arial", 12))
            return

        if self.show_control_var.get():
            for i, point in enumerate(self.control_points):
                x, y = point
                # Разным цветом для разных методов
                if self.current_method == "Безье 2-й степени" and i < 3:
                    color = "red" if i == 1 else "darkred"
                elif self.current_method == "Безье 3-й степени" and i < 4:
                    color = "red" if i in [1, 2] else "darkred"
                else:
                    color = "red"

                self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=color, outline="black")
                self.canvas.create_text(x, y - 10, text=f"P{i}", fill="black", font=("Arial", 8))

            for i in range(len(self.control_points) - 1):
                x1, y1 = self.control_points[i]
                x2, y2 = self.control_points[i + 1]
                self.canvas.create_line(x1, y1, x2, y2, fill="gray", dash=(4, 2))

        # Построение выбранным методом
        if self.current_method == "Безье 2-й степени" and len(self.control_points) >= 3:
            self.draw_quadratic_bezier()
        elif self.current_method == "Безье 3-й степени" and len(self.control_points) >= 4:
            self.draw_cubic_bezier()
        elif self.current_method == "Поверхность Безье" and len(self.control_points) >= 9:
            self.draw_bezier_surface()
        elif len(self.control_points) < self.get_required_points():
            required = self.get_required_points()
            self.canvas.create_text(300, 300, text=f"Нужно минимум {required} точек",
                                    fill="orange", font=("Arial", 14))

    def get_required_points(self):
        if self.current_method == "Безье 2-й степени":
            return 3
        elif self.current_method == "Безье 3-й степени":
            return 4
        elif self.current_method == "Поверхность Безье":
            return 9
        return 1


def main():
    root = tk.Tk()
    app = CurveApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()