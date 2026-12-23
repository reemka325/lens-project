"""
make_demo_gif.py — делает demo.gif и картинки для презентации.

Запуск:  python3 make_demo_gif.py
Нужны matplotlib и Pillow (только для генерации картинок;
сама демонстрация main.py работает без них).

Все числа и лучи берутся из lens_physics.py — той же физики,
что и в интерактивной демонстрации. Это не скриншоты, а рисунок
по формулам проекта.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Ellipse

from lens_physics import calculate_image

FOCAL_LENGTH_CM = 10.0
OBJECT_HEIGHT_CM = 3.0

# Фиксированный масштаб: так случаи удобно сравнивать между собой.
X_LIMIT_CM = 38.0
Y_LIMIT_CM = 10.5
LENS_HALF_HEIGHT_CM = 8.5
LENS_WIDTH_CM = 1.4

COLOR_OBJECT = "#1a9850"
COLOR_IMAGE = "#d64541"
COLOR_LENS = "#1f6fb2"
COLOR_RAY_1 = "#7d3c98"
COLOR_RAY_2 = "#e67e22"
COLOR_RAY_3 = "#2471a3"

GIF_FPS = 8
GIF_FILENAME = "demo.gif"
IMAGES_DIR = "images"


def draw_scene(ax, object_distance_cm, caption):
    """Рисует одну сцену: предмет, линзу, три луча и изображение."""
    f = FOCAL_LENGTH_CM
    do = object_distance_cm
    h = OBJECT_HEIGHT_CM
    result = calculate_image(f, do)

    ax.clear()
    ax.set_xlim(-X_LIMIT_CM, X_LIMIT_CM)
    ax.set_ylim(-Y_LIMIT_CM, Y_LIMIT_CM)
    ax.set_aspect("equal")
    ax.axis("off")

    # Оптическая ось.
    ax.plot([-X_LIMIT_CM, X_LIMIT_CM], [0, 0], color="#888888",
            linestyle="--", linewidth=1, zorder=1)
    ax.text(X_LIMIT_CM - 1, 0.7, "оптическая ось", ha="right",
            fontsize=10, color="#888888")

    # Линза: узкий эллипс и вертикальная линия со стрелками.
    lens = Ellipse((0, 0), LENS_WIDTH_CM, 2 * LENS_HALF_HEIGHT_CM,
                   fill=False, edgecolor=COLOR_LENS, linewidth=2.5, zorder=5)
    ax.add_patch(lens)
    ax.plot([0, 0], [-LENS_HALF_HEIGHT_CM, LENS_HALF_HEIGHT_CM],
            color=COLOR_LENS, linewidth=1.5, zorder=5)
    for sign in (1, -1):
        ax.annotate(
            "", xy=(0, sign * (LENS_HALF_HEIGHT_CM + 0.8)),
            xytext=(0, sign * LENS_HALF_HEIGHT_CM),
            arrowprops=dict(arrowstyle="->", color=COLOR_LENS, linewidth=2),
        )
    ax.text(2.2, LENS_HALF_HEIGHT_CM - 0.5, "линза", ha="left",
            fontsize=11, color=COLOR_LENS)

    # Фокусы F и двойные фокусы 2F.
    for x_cm, text in ((-2 * f, "2F"), (-f, "F"), (f, "F"), (2 * f, "2F")):
        ax.plot([x_cm], [0], marker="o", color="#222222", markersize=4,
                zorder=6)
        ax.text(x_cm, -1.8, text, ha="center", fontsize=11)

    tip = (-do, h)

    # Луч 1: параллельно оси, после линзы через дальний фокус.
    ax.plot([tip[0], 0], [h, h], color=COLOR_RAY_1, linewidth=1.8)
    ax.plot([0, X_LIMIT_CM], [h, h * (1 - X_LIMIT_CM / f)],
            color=COLOR_RAY_1, linewidth=1.8)

    # Луч 2: через центр линзы, прямо.
    ax.plot([tip[0], X_LIMIT_CM], [h, -(h / do) * X_LIMIT_CM],
            color=COLOR_RAY_2, linewidth=1.8)

    # Луч 3: через ближний фокус, после линзы параллельно оси.
    # При do == f этот луч в линзу не попадает — не рисуем его.
    lens_point_3 = None
    if result.has_image:
        lens_point_3 = (0.0, h * f / (f - do))
        ax.plot([tip[0], 0], [h, lens_point_3[1]],
                color=COLOR_RAY_3, linewidth=1.8)
        ax.plot([0, X_LIMIT_CM], [lens_point_3[1], lens_point_3[1]],
                color=COLOR_RAY_3, linewidth=1.8)

    # Предмет — зелёная стрелка.
    ax.annotate("", xy=tip, xytext=(-do, 0),
                arrowprops=dict(arrowstyle="->", color=COLOR_OBJECT,
                                linewidth=3.5, mutation_scale=18))
    ax.text(-do, h + 0.9, "предмет", ha="center", fontsize=11,
            color=COLOR_OBJECT)

    if result.has_image:
        image_x = result.image_distance_cm
        image_h = result.magnification * h
        # Очень далёкое изображение рисуем стрелкой у края.
        drawn_x = max(-X_LIMIT_CM + 2, min(image_x, X_LIMIT_CM - 2))
        drawn_h = max(-Y_LIMIT_CM + 1.5, min(image_h, Y_LIMIT_CM - 1.5))
        style = "--" if result.is_virtual else "-"
        ax.annotate("", xy=(drawn_x, drawn_h), xytext=(drawn_x, 0),
                    arrowprops=dict(arrowstyle="->", color=COLOR_IMAGE,
                                    linewidth=3.5, linestyle=style, mutation_scale=18))
        label_y = drawn_h + (0.9 if drawn_h >= 0 else -1.7)
        ax.text(drawn_x, label_y, "изображение", ha="center", fontsize=11,
                color=COLOR_IMAGE)
        # Пунктирные продолжения лучей для мнимого изображения.
        if result.is_virtual:
            for start, color in (((0, h), COLOR_RAY_1),
                                 ((0, 0), COLOR_RAY_2),
                                 (lens_point_3, COLOR_RAY_3)):
                ax.plot([start[0], image_x], [start[1], image_h],
                        color=color, linewidth=1.5, linestyle="--")
        info = (
            f"f = {f:.0f} см    do = {do:.1f} см    "
            f"di = {result.image_distance_cm:.1f} см    "
            f"M = {result.magnification:+.2f}\n"
            f"изображение: {result.description_ru()}"
        )
    else:
        info = (
            f"f = {f:.0f} см    do = {do:.1f} см    "
            "предмет в фокусе\n"
            "лучи идут параллельно, изображения нет"
        )

    ax.set_title(info, fontsize=14, fontweight="bold", pad=12)
    ax.text(0, -Y_LIMIT_CM + 0.4, caption, ha="center", fontsize=13,
            style="italic", color="#333333")


def build_timeline():
    """
    Список кадров: (do, подпись). Длительность = кадры / GIF_FPS.
    Случаи идут в том же порядке, что и в расчётах и презентации.
    """
    frames = []

    def hold(do, seconds, caption):
        frames.extend([(do, caption)] * round(seconds * GIF_FPS))

    def move(do_from, do_to, seconds, caption):
        steps = round(seconds * GIF_FPS)
        for i in range(1, steps + 1):
            do = do_from + (do_to - do_from) * i / steps
            frames.append((do, caption))

    hold(30.0, 4.0, "Случай 1: предмет далеко (do > 2F)")
    move(30.0, 20.0, 2.0, "Предмет движется ближе к линзе")
    hold(20.0, 3.5, "Случай 2: предмет в точке 2F")
    move(20.0, 15.0, 1.5, "Предмет движется ближе к линзе")
    hold(15.0, 3.5, "Случай 3: предмет между F и 2F")
    move(15.0, 10.0, 2.0, "Изображение уходит далеко...")
    hold(10.0, 4.0, "Случай 4: предмет точно в фокусе F")
    hold(8.0, 1.0, "Предмет ближе фокуса: теперь это лупа")
    move(8.0, 6.0, 2.0, "Режим лупы: деталь видна крупно")
    hold(6.0, 6.0, "Случай 5: режим лупы (do < F)")
    hold(6.0, 4.0, "Лупа: изображение мнимое, прямое, увеличенное")
    return frames


def save_diagram(object_distance_cm, caption, filename):
    """Одна картинка-схема для презентации."""
    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=130)
    draw_scene(ax, object_distance_cm, caption)
    fig.tight_layout()
    path = os.path.join(IMAGES_DIR, filename)
    fig.savefig(path)
    plt.close(fig)
    return path


def main():
    os.makedirs(IMAGES_DIR, exist_ok=True)
    diagrams = [
        (30.0, "Случай 1: предмет далеко (do > 2F)", "case_do30.png"),
        (20.0, "Случай 2: предмет в точке 2F", "case_do20.png"),
        (15.0, "Случай 3: предмет между F и 2F", "case_do15.png"),
        (10.0, "Случай 4: предмет точно в фокусе F", "case_do10_focus.png"),
        (6.0, "Случай 5: режим лупы (do < F)", "case_do6_magnifier.png"),
    ]
    for do, caption, filename in diagrams:
        print("diagram:", save_diagram(do, caption, filename))

    frames = build_timeline()
    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=100)

    def animate(frame_index):
        do, caption = frames[frame_index]
        draw_scene(ax, do, caption)
        fig.tight_layout()
        return []

    animation = FuncAnimation(
        fig, animate, frames=len(frames), interval=1000 / GIF_FPS, blit=False
    )
    animation.save(GIF_FILENAME, writer=PillowWriter(fps=GIF_FPS))
    plt.close(fig)
    print(f"gif: {GIF_FILENAME}, frames={len(frames)}, "
          f"duration={len(frames) / GIF_FPS:.1f} s")


if __name__ == "__main__":
    main()
