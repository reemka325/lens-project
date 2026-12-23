"""
make_presentation.py — собирает presentation.pptx (10 слайдов).

Запуск:  python3 make_presentation.py
Нужен пакет python-pptx и картинки из папки images/
(их делает make_demo_gif.py из той же физики, что и демо).

Текст на слайдах — очень простой русский, короткие строки:
так легче читать и защищать вслух.
"""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

OUTPUT_FILENAME = "presentation.pptx"

SLIDE_WIDTH_IN = 13.333
SLIDE_HEIGHT_IN = 7.5
TITLE_LEFT_IN = 0.6
TITLE_TOP_IN = 0.35
TITLE_WIDTH_IN = 12.1
TITLE_HEIGHT_IN = 0.9
BODY_LEFT_IN = 0.7
BODY_TOP_IN = 1.55
BODY_WIDTH_IN = 11.9
BODY_HEIGHT_IN = 5.4

COLOR_TITLE = RGBColor(0x1F, 0x6F, 0xB2)
COLOR_TEXT = RGBColor(0x22, 0x22, 0x22)
COLOR_ACCENT = RGBColor(0xD6, 0x45, 0x41)
COLOR_TABLE_HEADER_BG = RGBColor(0x1F, 0x6F, 0xB2)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_NAME = "Arial"
TITLE_FONT_SIZE_PT = 36
BODY_FONT_SIZE_PT = 26
SMALL_FONT_SIZE_PT = 20
TABLE_FONT_SIZE_PT = 20


def add_slide(prs, title):
    """Пустой слайд с заголовком и номером слайда внизу."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # пустой макет
    box = slide.shapes.add_textbox(
        Inches(TITLE_LEFT_IN), Inches(TITLE_TOP_IN),
        Inches(TITLE_WIDTH_IN), Inches(TITLE_HEIGHT_IN),
    )
    paragraph = box.text_frame.paragraphs[0]
    paragraph.text = title
    paragraph.font.size = Pt(TITLE_FONT_SIZE_PT)
    paragraph.font.bold = True
    paragraph.font.name = FONT_NAME
    paragraph.font.color.rgb = COLOR_TITLE

    number = len(prs.slides.__iter__.__self__._sldIdLst)
    footer = slide.shapes.add_textbox(
        Inches(SLIDE_WIDTH_IN - 1.1), Inches(SLIDE_HEIGHT_IN - 0.55),
        Inches(0.7), Inches(0.4),
    )
    footer.text_frame.paragraphs[0].text = str(number)
    footer.text_frame.paragraphs[0].font.size = Pt(14)
    footer.text_frame.paragraphs[0].font.name = FONT_NAME
    return slide


def add_bullets(slide, lines, left=BODY_LEFT_IN, top=BODY_TOP_IN,
                width=BODY_WIDTH_IN, font_size=BODY_FONT_SIZE_PT):
    """Список коротких строк; строка, начинающаяся с '!', — красная."""
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(BODY_HEIGHT_IN)
    )
    text_frame = box.text_frame
    text_frame.word_wrap = True
    for index, line in enumerate(lines):
        paragraph = text_frame.paragraphs[0] if index == 0 \
            else text_frame.add_paragraph()
        accent = line.startswith("!")
        paragraph.text = ("• " + line[1:]) if accent else ("• " + line)
        paragraph.font.size = Pt(font_size)
        paragraph.font.name = FONT_NAME
        paragraph.font.color.rgb = COLOR_ACCENT if accent else COLOR_TEXT
        paragraph.space_after = Pt(14)
    return box


def add_picture(slide, path, left, top, width):
    return slide.shapes.add_picture(
        path, Inches(left), Inches(top), width=Inches(width)
    )


def add_caption(slide, text, left, top, width):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(0.5)
    )
    paragraph = box.text_frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.size = Pt(SMALL_FONT_SIZE_PT)
    paragraph.font.name = FONT_NAME
    paragraph.font.color.rgb = COLOR_TEXT


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_WIDTH_IN)
    prs.slide_height = Inches(SLIDE_HEIGHT_IN)

    # 1. Титульный слайд.
    slide = add_slide(prs, "Оптическая линза")
    add_bullets(slide, [
        "Лупа: поиск скрытых деталей",
        "Моделирование физических процессов",
        "Мелхем Рим, группа j3203",
    ], width=5.7, font_size=24)
    add_picture(slide, "images/case_do6_magnifier.png", 6.6, 1.7, 6.3)

    # 2. Сцена в игре.
    slide = add_slide(prs, "Сцена в игре")
    add_bullets(slide, [
        "Игрок ищет мелкую деталь.",
        "На столе старая карта.",
        "На карте маленький знак.",
        "Игрок берёт лупу.",
        "Знак виден крупно.",
    ], width=5.4)
    add_picture(slide, "images/case_do6_magnifier.png", 6.3, 1.7, 6.6)

    # 3. Физическая модель и формулы.
    slide = add_slide(prs, "Физическая модель")
    add_bullets(slide, [
        "Линза тонкая и собирающая.",
        "Фокусное расстояние: f = 10 см.",
        "Формула линзы: 1/f = 1/do + 1/di.",
        "Увеличение: M = −di/do.",
        "do — расстояние до предмета.",
        "di — расстояние до изображения.",
    ])

    # 4. Допущения.
    slide = add_slide(prs, "Допущения модели")
    add_bullets(slide, [
        "Линза тонкая.",
        "Лучи близко к оптической оси.",
        "Аберраций нет.",
        "Предмет — простая стрелка.",
        "Сцена простая, поэтому так можно.",
        "Главное: место и размер изображения.",
    ])

    # 5. Таблица расчётов при f = 10 см.
    slide = add_slide(prs, "Расчёты при f = 10 см")
    rows = [
        ("do, см", "di, см", "M", "Изображение"),
        ("30", "15", "−0,5", "действительное, перевёрнутое, уменьшенное"),
        ("20", "20", "−1", "действительное, перевёрнутое, такого же размера"),
        ("15", "30", "−2", "действительное, перевёрнутое, увеличенное"),
        ("10", "нет", "нет", "предмет в фокусе, изображения нет"),
        ("6", "−15", "+2,5", "мнимое, прямое, увеличенное (лупа)"),
    ]
    table_shape = slide.shapes.add_table(
        len(rows), len(rows[0]),
        Inches(0.7), Inches(1.7), Inches(11.9), Inches(4.4),
    )
    table = table_shape.table
    column_widths_in = (1.6, 1.6, 1.4, 7.3)
    for column_index, width in enumerate(column_widths_in):
        table.columns[column_index].width = Inches(width)
    for row_index, row in enumerate(rows):
        for column_index, value in enumerate(row):
            cell = table.cell(row_index, column_index)
            cell.text = value
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(TABLE_FONT_SIZE_PT)
                paragraph.font.name = FONT_NAME
                if row_index == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_WHITE
            if row_index == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_TABLE_HEADER_BG

    # 6. Структура кода.
    slide = add_slide(prs, "Код проекта")
    add_bullets(slide, [
        "lens_physics.py — формулы линзы.",
        "main.py — окно, ползунки и лучи.",
        "test_lens_physics.py — проверка: 7 тестов.",
        "Физика отдельно от рисунка.",
        "Демо: только стандартный Python.",
        "Готовый физический движок не использовала.",
    ])

    # 7. Действительное изображение: два случая.
    slide = add_slide(prs, "Действительное изображение")
    add_picture(slide, "images/case_do30.png", 0.4, 1.6, 6.2)
    add_picture(slide, "images/case_do15.png", 6.75, 1.6, 6.2)
    add_caption(slide, "do = 30 см: изображение уменьшенное.",
                0.4, 5.35, 6.2)
    add_caption(slide, "do = 15 см: изображение увеличенное.",
                6.75, 5.35, 6.2)
    add_caption(slide, "Оба изображения перевёрнутые: M < 0.",
                0.4, 6.05, 12.0)

    # 8. Режим лупы.
    slide = add_slide(prs, "Режим лупы")
    add_bullets(slide, [
        "Предмет ближе фокуса: do < f.",
        "do = 6 см, di = −15 см.",
        "M = +2,5.",
        "Изображение мнимое.",
        "Оно прямое и увеличенное.",
        "Так игрок видит деталь.",
    ], width=4.3, font_size=24)
    add_picture(slide, "images/case_do6_magnifier.png", 4.9, 1.8, 8.1)

    # 9. Фокус и самая трудная задача.
    slide = add_slide(prs, "Предмет в фокусе")
    add_bullets(slide, [
        "Здесь do = f = 10 см.",
        "Лучи после линзы параллельны.",
        "Изображения нет.",
        "Трудно: в формуле деление на ноль.",
        "Решение: отдельный случай в коде.",
        "Программа пишет понятное сообщение.",
    ], width=4.6, font_size=24)
    add_picture(slide, "images/case_do10_focus.png", 5.2, 1.8, 7.8)

    # 10. Выводы и роли.
    slide = add_slide(prs, "Выводы")
    add_bullets(slide, [
        "Модель считает по формуле тонкой линзы.",
        "Лупа даёт прямое увеличенное изображение.",
        "Код проверен тестами.",
        "Демонстрация показывает все случаи.",
        "Работу выполнила Мелхем Рим.",
        "Моя часть: модель, код и демонстрация.",
    ], font_size=24)

    prs.save(OUTPUT_FILENAME)
    print(f"saved {OUTPUT_FILENAME}: {len(prs.slides._sldIdLst)} slides")


if __name__ == "__main__":
    build_presentation()
