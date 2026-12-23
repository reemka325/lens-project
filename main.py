"""
main.py — интерактивная демонстрация: лупа для поиска скрытых деталей.

Запуск:  python3 main.py
Нужен только стандартный Python (tkinter). Интернет не нужен.

Что можно двигать:
    f  — фокусное расстояние линзы (см);
    do — расстояние от предмета до линзы (см);
    h  — высота предмета (см).

Кнопки внизу ставят случаи из расчётов при f = 10 см:
    do = 30, 20, 15, 10 (фокус), 6 (режим лупы).

Вся физика считается в lens_physics.py, здесь только рисунок.
"""

import tkinter as tk

from lens_physics import calculate_image, is_magnifier_mode

# --- Настройки окна и рисунка (все числа названы, «магических» нет) ---
WINDOW_WIDTH_PX = 1150
WINDOW_HEIGHT_PX = 800
CANVAS_HEIGHT_PX = 560
CANVAS_PADDING_PX = 45

# Диапазоны ползунков.
MIN_FOCAL_LENGTH_CM = 5.0
MAX_FOCAL_LENGTH_CM = 20.0
DEFAULT_FOCAL_LENGTH_CM = 10.0
MIN_OBJECT_DISTANCE_CM = 3.0
MAX_OBJECT_DISTANCE_CM = 40.0
DEFAULT_OBJECT_DISTANCE_CM = 6.0  # старт сразу в режиме лупы
MIN_OBJECT_HEIGHT_CM = 1.0
MAX_OBJECT_HEIGHT_CM = 5.0
DEFAULT_OBJECT_HEIGHT_CM = 3.0
SLIDER_STEP_CM = 0.5

# Масштаб рисунка: половина ширины сцены в сантиметрах.
MIN_HALF_WIDTH_CM = 34.0
MAX_HALF_WIDTH_CM = 72.0   # дальше стрелку изображения рисуем у края
SCENE_MARGIN_CM = 8.0
MIN_HALF_HEIGHT_CM = 9.0
MAX_IMAGE_HALF_HEIGHT_CM = 20.0

# Случаи из расчётов для кнопок (при f = 10 см).
PRESET_OBJECT_DISTANCES_CM = (30.0, 20.0, 15.0, 10.0, 6.0)

# Цвета.
COLOR_BACKGROUND = "white"
COLOR_AXIS = "#888888"
COLOR_GRID = "#e3e3e3"
COLOR_LENS = "#1f6fb2"
COLOR_OBJECT = "#1a9850"
COLOR_IMAGE = "#d64541"
COLOR_RAY_1 = "#7d3c98"
COLOR_RAY_2 = "#e67e22"
COLOR_RAY_3 = "#2471a3"
COLOR_TEXT = "#222222"
COLOR_WARNING = "#c0392b"

FONT_TITLE = ("Arial", 15, "bold")
FONT_LABEL = ("Arial", 11)
FONT_INFO = ("Arial", 13, "bold")
FONT_WARNING = ("Arial", 16, "bold")

ARROW_WIDTH_PX = 4
RAY_WIDTH_PX = 2
DASH_PATTERN = (6, 4)


class LensDemo:
    """Окно демонстрации линзы."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Оптическая линза: лупа для поиска скрытых деталей")
        root.geometry(f"{WINDOW_WIDTH_PX}x{WINDOW_HEIGHT_PX}")

        self.f_var = tk.DoubleVar(value=DEFAULT_FOCAL_LENGTH_CM)
        self.do_var = tk.DoubleVar(value=DEFAULT_OBJECT_DISTANCE_CM)
        self.h_var = tk.DoubleVar(value=DEFAULT_OBJECT_HEIGHT_CM)

        self._build_controls()
        self.canvas = tk.Canvas(
            root, height=CANVAS_HEIGHT_PX, bg=COLOR_BACKGROUND, highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _event: self.draw())

        self.info_label = tk.Label(root, font=FONT_INFO, fg=COLOR_TEXT, pady=8)
        self.info_label.pack()

        self.draw()

    # ---------- элементы управления ----------
    def _build_controls(self) -> None:
        title = tk.Label(
            self.root,
            text="Лупа для поиска скрытых деталей — двигайте ползунки",
            font=FONT_TITLE,
        )
        title.pack(pady=6)

        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=16)

        self._add_slider(
            controls, 0, "f — фокусное расстояние, см",
            self.f_var, MIN_FOCAL_LENGTH_CM, MAX_FOCAL_LENGTH_CM,
        )
        self._add_slider(
            controls, 1, "do — расстояние до предмета, см",
            self.do_var, MIN_OBJECT_DISTANCE_CM, MAX_OBJECT_DISTANCE_CM,
        )
        self._add_slider(
            controls, 2, "h — высота предмета, см",
            self.h_var, MIN_OBJECT_HEIGHT_CM, MAX_OBJECT_HEIGHT_CM,
        )
        for column in range(3):
            controls.columnconfigure(column, weight=1)

        presets = tk.Frame(self.root)
        presets.pack(pady=4)
        tk.Label(
            presets, text="Случаи из расчётов (f = 10 см):", font=FONT_LABEL
        ).pack(side="left", padx=6)
        for do_value in PRESET_OBJECT_DISTANCES_CM:
            label = f"do = {do_value:.0f}"
            if do_value == DEFAULT_FOCAL_LENGTH_CM:
                label += " (фокус)"
            if do_value < DEFAULT_FOCAL_LENGTH_CM:
                label += " (лупа)"
            button = tk.Button(
                presets, text=label,
                command=lambda value=do_value: self._set_preset(value),
            )
            button.pack(side="left", padx=3)

    def _add_slider(self, parent, column, text, variable, minimum, maximum) -> None:
        frame = tk.Frame(parent)
        frame.grid(row=0, column=column, sticky="ew", padx=10)
        tk.Label(frame, text=text, font=FONT_LABEL).pack()
        slider = tk.Scale(
            frame, from_=minimum, to=maximum, resolution=SLIDER_STEP_CM,
            orient="horizontal", variable=variable,
            command=lambda _value: self.draw(),
        )
        slider.pack(fill="x")

    def _set_preset(self, do_value: float) -> None:
        self.f_var.set(DEFAULT_FOCAL_LENGTH_CM)
        self.do_var.set(do_value)
        self.draw()

    # ---------- рисунок ----------
    def draw(self) -> None:
        f = self.f_var.get()
        do = self.do_var.get()
        h = self.h_var.get()
        result = calculate_image(f, do)

        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), WINDOW_WIDTH_PX // 2)
        height = max(canvas.winfo_height(), CANVAS_HEIGHT_PX // 2)

        # Масштаб: сцена должна вместить предмет, фокусы и изображение.
        # Если изображение очень далеко (|di| большое), не ужимаем всё
        # в точку, а рисуем стрелку у края и пишем об этом текстом.
        half_width = max(
            MIN_HALF_WIDTH_CM, do + SCENE_MARGIN_CM, 2 * f + SCENE_MARGIN_CM
        )
        image_height = None
        if result.has_image:
            half_width = max(
                half_width,
                min(abs(result.image_distance_cm) + SCENE_MARGIN_CM,
                    MAX_HALF_WIDTH_CM),
            )
            image_height = result.magnification * h
        half_height = max(MIN_HALF_HEIGHT_CM, h * 2.2)
        if image_height is not None:
            half_height = max(
                half_height,
                min(abs(image_height) * 1.25, MAX_IMAGE_HALF_HEIGHT_CM),
            )

        scale = min(
            (width - 2 * CANVAS_PADDING_PX) / (2 * half_width),
            (height - 2 * CANVAS_PADDING_PX) / (2 * half_height),
        )
        center_x = width / 2
        axis_y = height / 2

        def to_screen(x_cm: float, y_cm: float):
            """Сантиметры сцены -> пиксели окна. Линза стоит в точке x=0."""
            return center_x + x_cm * scale, axis_y - y_cm * scale

        self._draw_grid_and_axis(to_screen, half_width, half_height)
        self._draw_lens(to_screen, half_height)
        self._draw_focal_points(to_screen, f)

        object_tip = (-do, h)
        self._draw_rays(to_screen, f, do, h, result, half_width)
        self._draw_arrow(to_screen, -do, h, COLOR_OBJECT, dashed=False)
        self._draw_label(to_screen, -do, h, "предмет", COLOR_OBJECT, above=True)

        if result.has_image:
            # Стрелка изображения; при очень большом |di| — у края сцены.
            image_x = max(
                -half_width + 2.0,
                min(result.image_distance_cm, half_width - 2.0),
            )
            drawn_image_height = max(
                -half_height + 1.0, min(image_height, half_height - 1.0)
            )
            self._draw_arrow(
                to_screen, image_x, drawn_image_height, COLOR_IMAGE,
                dashed=result.is_virtual,
            )
            self._draw_label(
                to_screen, image_x, drawn_image_height, "изображение",
                COLOR_IMAGE, above=drawn_image_height >= 0,
            )
        else:
            canvas.create_text(
                center_x, CANVAS_PADDING_PX,
                text="Предмет в фокусе: лучи идут параллельно, "
                     "изображения нет",
                font=FONT_WARNING, fill=COLOR_WARNING,
            )

        self._update_info(f, do, result)

    def _draw_grid_and_axis(self, to_screen, half_width, half_height) -> None:
        grid_step_cm = 10.0
        x = -int(half_width // grid_step_cm) * grid_step_cm
        while x <= half_width:
            x1, y1 = to_screen(x, -half_height)
            x2, y2 = to_screen(x, half_height)
            self.canvas.create_line(x1, y1, x2, y2, fill=COLOR_GRID)
            x += grid_step_cm
        x1, y1 = to_screen(-half_width, 0)
        x2, y2 = to_screen(half_width, 0)
        self.canvas.create_line(
            x1, y1, x2, y2, fill=COLOR_AXIS, dash=DASH_PATTERN, width=1
        )
        self.canvas.create_text(
            x2 - 70, y1 - 14, text="оптическая ось",
            font=FONT_LABEL, fill=COLOR_AXIS,
        )

    def _draw_lens(self, to_screen, half_height) -> None:
        lens_half_height = half_height * 0.85
        lens_half_width_cm = 0.7
        x1, y1 = to_screen(-lens_half_width_cm, lens_half_height)
        x2, y2 = to_screen(lens_half_width_cm, -lens_half_height)
        self.canvas.create_oval(x1, y1, x2, y2, outline=COLOR_LENS, width=3)
        top_x, top_y = to_screen(0, lens_half_height)
        bottom_x, bottom_y = to_screen(0, -lens_half_height)
        self.canvas.create_line(
            top_x, top_y, bottom_x, bottom_y, fill=COLOR_LENS, width=2
        )
        # Стрелки на концах: так рисуют собирающую линзу.
        arrow_size_px = 10
        self.canvas.create_line(
            top_x, top_y, top_x - arrow_size_px, top_y + arrow_size_px,
            fill=COLOR_LENS, width=3,
        )
        self.canvas.create_line(
            top_x, top_y, top_x + arrow_size_px, top_y + arrow_size_px,
            fill=COLOR_LENS, width=3,
        )
        self.canvas.create_line(
            bottom_x, bottom_y, bottom_x - arrow_size_px,
            bottom_y - arrow_size_px, fill=COLOR_LENS, width=3,
        )
        self.canvas.create_line(
            bottom_x, bottom_y, bottom_x + arrow_size_px,
            bottom_y - arrow_size_px, fill=COLOR_LENS, width=3,
        )
        label_x, label_y = to_screen(0, -lens_half_height)
        self.canvas.create_text(
            label_x, label_y + 18, text="линза",
            font=FONT_LABEL, fill=COLOR_LENS,
        )

    def _draw_focal_points(self, to_screen, f) -> None:
        point_radius_px = 4
        for x_cm, text in ((-2 * f, "2F"), (-f, "F"), (f, "F"), (2 * f, "2F")):
            x, y = to_screen(x_cm, 0)
            self.canvas.create_oval(
                x - point_radius_px, y - point_radius_px,
                x + point_radius_px, y + point_radius_px,
                fill=COLOR_TEXT, outline=COLOR_TEXT,
            )
            self.canvas.create_text(
                x, y + 16, text=text, font=FONT_LABEL, fill=COLOR_TEXT
            )

    def _draw_line_cm(self, to_screen, start, end, color, dashed=False) -> None:
        x1, y1 = to_screen(*start)
        x2, y2 = to_screen(*end)
        self.canvas.create_line(
            x1, y1, x2, y2, fill=color, width=RAY_WIDTH_PX,
            dash=DASH_PATTERN if dashed else (),
        )

    def _draw_rays(self, to_screen, f, do, h, result, half_width) -> None:
        """
        Три характерных луча из вершины предмета:
        1) параллельно оси -> после линзы через дальний фокус F;
        2) через центр линзы -> идёт прямо, без отклонения;
        3) через ближний фокус F -> после линзы параллельно оси.
        Для мнимого изображения продолжения лучей слева — пунктиром.
        """
        tip = (-do, h)
        right_edge = half_width

        # Луч 1: параллельно оси, потом через дальний фокус (f, 0).
        lens_point_1 = (0.0, h)
        self._draw_line_cm(to_screen, tip, lens_point_1, COLOR_RAY_1)
        # Прямая через (0, h) и (f, 0): y = h * (1 - x / f).
        end_1 = (right_edge, h * (1.0 - right_edge / f))
        self._draw_line_cm(to_screen, lens_point_1, end_1, COLOR_RAY_1)

        # Луч 2: через центр линзы (0, 0), прямо.
        # Прямая через (-do, h) и (0, 0): y = -(h / do) * x.
        end_2 = (right_edge, -(h / do) * right_edge)
        self._draw_line_cm(to_screen, tip, end_2, COLOR_RAY_2)

        # Луч 3: через ближний фокус (-f, 0), потом параллельно оси.
        # В точке фокуса (do == f) этот луч не попадает в линзу,
        # поэтому там рисуем только лучи 1 и 2 — они параллельны.
        if result.has_image:
            lens_point_3_y = h * f / (f - do)
            lens_point_3 = (0.0, lens_point_3_y)
            self._draw_line_cm(to_screen, tip, lens_point_3, COLOR_RAY_3)
            self._draw_line_cm(
                to_screen, lens_point_3, (right_edge, lens_point_3_y),
                COLOR_RAY_3,
            )

        # Мнимое изображение: пунктирные продолжения лучей влево.
        if result.has_image and result.is_virtual:
            image_tip = (result.image_distance_cm, result.magnification * h)
            self._draw_line_cm(
                to_screen, lens_point_1, image_tip, COLOR_RAY_1, dashed=True
            )
            self._draw_line_cm(
                to_screen, (0.0, 0.0), image_tip, COLOR_RAY_2, dashed=True
            )
            if result.has_image:
                self._draw_line_cm(
                    to_screen, lens_point_3, image_tip, COLOR_RAY_3,
                    dashed=True,
                )

    def _draw_arrow(self, to_screen, x_cm, height_cm, color, dashed) -> None:
        x1, y1 = to_screen(x_cm, 0)
        x2, y2 = to_screen(x_cm, height_cm)
        self.canvas.create_line(
            x1, y1, x2, y2, fill=color, width=ARROW_WIDTH_PX,
            arrow=tk.LAST, dash=DASH_PATTERN if dashed else (),
        )

    def _draw_label(self, to_screen, x_cm, y_cm, text, color, above) -> None:
        x, y = to_screen(x_cm, y_cm)
        offset_px = -16 if above else 16
        self.canvas.create_text(
            x, y + offset_px, text=text, font=FONT_LABEL, fill=color
        )

    def _update_info(self, f, do, result) -> None:
        if not result.has_image:
            text = (
                f"f = {f:.1f} см   do = {do:.1f} см   "
                "предмет в фокусе: изображения нет"
            )
            self.info_label.config(text=text, fg=COLOR_WARNING)
            return

        text = (
            f"f = {f:.1f} см   do = {do:.1f} см   "
            f"di = {result.image_distance_cm:.1f} см   "
            f"M = {result.magnification:+.2f}   "
            f"изображение: {result.description_ru()}"
        )
        if is_magnifier_mode(f, do):
            text += "   |   РЕЖИМ ЛУПЫ"
        if abs(result.image_distance_cm) > MAX_HALF_WIDTH_CM:
            text += "   |   изображение очень далеко, стрелка у края"
        self.info_label.config(text=text, fg=COLOR_TEXT)


def main() -> None:
    root = tk.Tk()
    LensDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
