"""
test_lens_physics.py — тесты физики линзы.

Запуск:  python3 test_lens_physics.py
     или: python3 -m unittest test_lens_physics -v

Все случаи посчитаны вручную при f = 10 см:
    do=30 -> di=15,  M=-0.5  (действительное, перевёрнутое, уменьшенное)
    do=20 -> di=20,  M=-1    (действительное, перевёрнутое, такого же размера)
    do=15 -> di=30,  M=-2    (действительное, перевёрнутое, увеличенное)
    do=10 -> изображения нет (предмет в фокусе)
    do=6  -> di=-15, M=+2.5  (мнимое, прямое, увеличенное — режим лупы)
"""

import unittest

from lens_physics import calculate_image, is_magnifier_mode

FOCAL_LENGTH_CM = 10.0


class TestThinLens(unittest.TestCase):
    def test_object_far_reduced_real_image(self):
        result = calculate_image(FOCAL_LENGTH_CM, 30.0)
        self.assertTrue(result.has_image)
        self.assertAlmostEqual(result.image_distance_cm, 15.0)
        self.assertAlmostEqual(result.magnification, -0.5)
        self.assertTrue(result.is_real)
        self.assertTrue(result.is_inverted)
        self.assertEqual(result.size_type, "уменьшенное")

    def test_object_at_double_focus_same_size(self):
        result = calculate_image(FOCAL_LENGTH_CM, 20.0)
        self.assertAlmostEqual(result.image_distance_cm, 20.0)
        self.assertAlmostEqual(result.magnification, -1.0)
        self.assertTrue(result.is_real)
        self.assertTrue(result.is_inverted)
        self.assertEqual(result.size_type, "такого же размера")

    def test_object_between_focus_and_double_focus_magnified_real(self):
        result = calculate_image(FOCAL_LENGTH_CM, 15.0)
        self.assertAlmostEqual(result.image_distance_cm, 30.0)
        self.assertAlmostEqual(result.magnification, -2.0)
        self.assertTrue(result.is_real)
        self.assertTrue(result.is_inverted)
        self.assertEqual(result.size_type, "увеличенное")

    def test_object_at_focus_no_image(self):
        result = calculate_image(FOCAL_LENGTH_CM, 10.0)
        self.assertFalse(result.has_image)
        self.assertIsNone(result.image_distance_cm)
        self.assertIsNone(result.magnification)
        self.assertFalse(result.is_real)
        self.assertFalse(result.is_virtual)

    def test_magnifier_mode_virtual_upright_magnified(self):
        result = calculate_image(FOCAL_LENGTH_CM, 6.0)
        self.assertAlmostEqual(result.image_distance_cm, -15.0)
        self.assertAlmostEqual(result.magnification, 2.5)
        self.assertTrue(result.is_virtual)
        self.assertTrue(result.is_upright)
        self.assertEqual(result.size_type, "увеличенное")
        self.assertTrue(is_magnifier_mode(FOCAL_LENGTH_CM, 6.0))
        self.assertFalse(is_magnifier_mode(FOCAL_LENGTH_CM, 30.0))

    def test_thin_lens_formula_holds(self):
        # Проверка самой формулы 1/f = 1/do + 1/di для нескольких do.
        for do in (12.0, 15.0, 20.0, 30.0, 50.0, 6.0, 8.0):
            result = calculate_image(FOCAL_LENGTH_CM, do)
            left = 1.0 / FOCAL_LENGTH_CM
            right = 1.0 / do + 1.0 / result.image_distance_cm
            self.assertAlmostEqual(left, right, places=9)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            calculate_image(0.0, 30.0)       # f = 0 нельзя
        with self.assertRaises(ValueError):
            calculate_image(-10.0, 30.0)     # f < 0 — не собирающая линза
        with self.assertRaises(ValueError):
            calculate_image(FOCAL_LENGTH_CM, 0.0)   # do = 0 нельзя
        with self.assertRaises(ValueError):
            calculate_image(FOCAL_LENGTH_CM, -5.0)  # do < 0 нельзя
        with self.assertRaises(ValueError):
            calculate_image(float("inf"), 30.0)
        with self.assertRaises(ValueError):
            calculate_image(FOCAL_LENGTH_CM, float("nan"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
