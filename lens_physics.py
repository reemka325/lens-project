"""
lens_physics.py — физика тонкой собирающей линзы.

Это ядро проекта: здесь нет графики, только формулы.
Графика (main.py) берёт числа отсюда.

Формулы:
    1/f = 1/do + 1/di        (формула тонкой линзы)
    M   = -di / do           (линейное увеличение)

Обозначения (все расстояния — в сантиметрах):
    f  — фокусное расстояние линзы, f > 0;
    do — расстояние от предмета до линзы, do > 0;
    di — расстояние от изображения до линзы;
         di > 0: изображение действительное (справа от линзы);
         di < 0: изображение мнимое (слева от линзы, как в лупе);
    M  — увеличение;
         M > 0: изображение прямое;
         M < 0: изображение перевёрнутое;
         |M| > 1: изображение увеличенное;
         |M| < 1: изображение уменьшенное.
"""

import math
from dataclasses import dataclass
from typing import Optional

# Маленькое число для сравнения с нулём.
# Нужно, чтобы не делить на почти ноль, когда предмет стоит в фокусе.
EPSILON = 1e-9


@dataclass
class LensResult:
    """Результат одного расчёта линзы."""

    focal_length_cm: float          # f
    object_distance_cm: float       # do
    image_distance_cm: Optional[float]  # di; None, если изображения нет
    magnification: Optional[float]      # M;  None, если изображения нет
    has_image: bool                 # False только когда предмет точно в фокусе
    is_real: bool                   # действительное изображение
    is_virtual: bool                # мнимое изображение
    is_upright: bool                # прямое изображение
    is_inverted: bool               # перевёрнутое изображение
    size_type: str                  # "увеличенное" / "уменьшенное" / "такого же размера" / "нет изображения"

    def description_ru(self) -> str:
        """Короткое описание изображения простыми русскими словами."""
        if not self.has_image:
            return "нет изображения на конечном расстоянии"
        kind = "действительное" if self.is_real else "мнимое"
        orientation = "прямое" if self.is_upright else "перевёрнутое"
        return f"{kind}, {orientation}, {self.size_type}"


def _check_positive(name: str, value: float) -> None:
    """Проверяет, что расстояние — положительное конечное число."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{name} должно быть числом")
    if not math.isfinite(value):
        raise ValueError(f"{name} должно быть конечным числом")
    if value <= 0:
        raise ValueError(f"{name} должно быть больше нуля")


def calculate_image(focal_length_cm: float, object_distance_cm: float) -> LensResult:
    """
    Считает положение и увеличение изображения.

    Из формулы 1/f = 1/do + 1/di получаем:
        1/di = 1/f - 1/do = (do - f) / (f * do)
        di   = f * do / (do - f)

    Особый случай: do == f (предмет точно в фокусе).
    Тогда знаменатель равен нулю, лучи после линзы идут параллельно,
    и изображения на конечном расстоянии нет.
    """
    _check_positive("f (фокусное расстояние)", focal_length_cm)
    _check_positive("do (расстояние до предмета)", object_distance_cm)

    f = float(focal_length_cm)
    do = float(object_distance_cm)

    # Предмет точно в фокусе: изображения нет.
    if abs(do - f) <= EPSILON:
        return LensResult(
            focal_length_cm=f,
            object_distance_cm=do,
            image_distance_cm=None,
            magnification=None,
            has_image=False,
            is_real=False,
            is_virtual=False,
            is_upright=False,
            is_inverted=False,
            size_type="нет изображения",
        )

    # Главная формула проекта.
    di = f * do / (do - f)
    magnification = -di / do

    # Классификация изображения.
    is_real = di > 0
    is_virtual = di < 0
    is_upright = magnification > 0
    is_inverted = magnification < 0

    if abs(abs(magnification) - 1.0) <= EPSILON:
        size_type = "такого же размера"
    elif abs(magnification) > 1.0:
        size_type = "увеличенное"
    else:
        size_type = "уменьшенное"

    return LensResult(
        focal_length_cm=f,
        object_distance_cm=do,
        image_distance_cm=di,
        magnification=magnification,
        has_image=True,
        is_real=is_real,
        is_virtual=is_virtual,
        is_upright=is_upright,
        is_inverted=is_inverted,
        size_type=size_type,
    )


def is_magnifier_mode(focal_length_cm: float, object_distance_cm: float) -> bool:
    """
    Режим лупы: предмет между линзой и её фокусом (do < f).

    Тогда изображение мнимое, прямое и увеличенное —
    игрок видит мелкую деталь крупно и не вверх ногами.
    """
    _check_positive("f (фокусное расстояние)", focal_length_cm)
    _check_positive("do (расстояние до предмета)", object_distance_cm)
    return object_distance_cm < focal_length_cm


if __name__ == "__main__":
    # Быстрая проверка в терминале: python3 lens_physics.py
    DEMO_FOCAL_LENGTH_CM = 10.0
    DEMO_OBJECT_DISTANCES_CM = [30.0, 20.0, 15.0, 10.0, 6.0]
    for do_value in DEMO_OBJECT_DISTANCES_CM:
        result = calculate_image(DEMO_FOCAL_LENGTH_CM, do_value)
        print(
            f"f={result.focal_length_cm:.0f} см, do={do_value:.0f} см -> "
            f"di={result.image_distance_cm}, M={result.magnification}, "
            f"{result.description_ru()}"
        )
