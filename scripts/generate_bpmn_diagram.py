# -*- coding: utf-8 -*-
"""
Генератор графической схемы сквозного бизнес-процесса выполнения заказа «Elcho's Pizza»
"""

import os
from PIL import Image, ImageDraw, ImageFont

def draw_arrow(draw, x1, y1, x2, y2, color="#34495E", width=3):
    draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    # Наконечник стрелки
    if abs(x2 - x1) >= abs(y2 - y1):
        # Горизонтальная
        if x2 > x1:
            draw.polygon([(x2, y2), (x2 - 12, y2 - 6), (x2 - 12, y2 + 6)], fill=color)
        else:
            draw.polygon([(x2, y2), (x2 + 12, y2 - 6), (x2 + 12, y2 + 6)], fill=color)
    else:
        # Вертикальная
        if y2 > y1:
            draw.polygon([(x2, y2), (x2 - 6, y2 - 12), (x2 + 6, y2 - 12)], fill=color)
        else:
            draw.polygon([(x2, y2), (x2 - 6, y2 + 12), (x2 + 6, y2 + 12)], fill=color)

def draw_box(draw, x, y, w, h, text, font, fill="#FFFFFF", outline="#2C3E50", text_color="#1A252F"):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=fill, outline=outline, width=3)
    # Центрируем многострочный текст
    lines = text.split("\n")
    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 6
    curr_y = y + (h - total_h) / 2
    for idx, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        draw.text((x + (w - lw) / 2, curr_y), line, font=font, fill=text_color)
        curr_y += line_heights[idx] + 6

def generate_diagram(output_path):
    W, H = 1400, 760
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Шрифты Windows
    font_path = r"C:\Windows\Fonts\arial.ttf"
    font_bold_path = r"C:\Windows\Fonts\arialbd.ttf"
    font = ImageFont.truetype(font_path, 18)
    font_bold = ImageFont.truetype(font_bold_path, 20)
    font_title = ImageFont.truetype(font_bold_path, 24)

    # Заголовок схемы
    title = "Схема сквозного бизнес-процесса выполнения заказа «Elcho's Pizza»"
    tb = draw.textbbox((0, 0), title, font=font_title)
    draw.text(((W - (tb[2] - tb[0])) / 2, 18), title, font=font_title, fill="#1A252F")

    # Дорожки (Swimlanes)
    lanes = [
        ("Клиент", "#F4F7FA"),
        ("Касса / Система", "#FFFFFF"),
        ("Кухня (KDS)", "#F4F7FA"),
        ("Выдача / Курьер", "#FFFFFF"),
    ]
    top_y = 65
    lane_h = 165
    label_w = 180

    for i, (name, bg) in enumerate(lanes):
        ly = top_y + i * lane_h
        draw.rectangle([20, ly, W - 20, ly + lane_h], fill=bg, outline="#CBD5E1", width=2)
        draw.rectangle([20, ly, 20 + label_w, ly + lane_h], fill="#2C3E50", outline="#CBD5E1", width=2)
        nb = draw.textbbox((0, 0), name, font=font_bold)
        draw.text((20 + (label_w - (nb[2] - nb[0])) / 2, ly + (lane_h - (nb[3] - nb[1])) / 2), name, font=font_bold, fill="#FFFFFF")

    # Блоки по дорожкам
    bw, bh = 220, 80

    # Дорожка 0: Клиент
    y0 = top_y + (lane_h - bh) // 2
    draw_box(draw, 240, y0, bw, bh, "1. Выбор пиццы,\nразмера и добавок", font, fill="#EBF5FF", outline="#2563EB")
    draw_box(draw, 540, y0, bw, bh, "2. Оплата заказа\n(Карта / Наличные)", font, fill="#EBF5FF", outline="#2563EB")
    draw_box(draw, 1120, y0, bw, bh, "8. Получение\nготового заказа", font, fill="#DCFCE7", outline="#16A34A")

    # Дорожка 1: Касса / Система
    y1 = top_y + lane_h + (lane_h - bh) // 2
    draw_box(draw, 540, y1, bw, bh, "3. Чек 54-ФЗ и\nпроверка остатков", font, fill="#FEF3C7", outline="#D97706")
    draw_box(draw, 830, y1, bw, bh, "4. Списание сырья\nсо склада (WMS)", font, fill="#FEF3C7", outline="#D97706")

    # Дорожка 2: Кухня (KDS)
    y2 = top_y + 2 * lane_h + (lane_h - bh) // 2
    draw_box(draw, 240, y2, bw, bh, "5. Прием на KDS\n(«В работу»)", font, fill="#FCE7F3", outline="#DB2777")
    draw_box(draw, 540, y2, bw, bh, "6. Выпекание и\nупаковка («В печи»)", font, fill="#FCE7F3", outline="#DB2777")
    draw_box(draw, 830, y2, bw, bh, "7. Статус «Готово»\nна экране KDS", font, fill="#FCE7F3", outline="#DB2777")

    # Дорожка 3: Выдача / Курьер
    y3 = top_y + 3 * lane_h + (lane_h - bh) // 2
    draw_box(draw, 830, y3, 250, bh, "Табло очереди (зал)\nили доставка курьером", font, fill="#DCFCE7", outline="#16A34A")

    # Стрелки переходов
    # 1 -> 2
    draw_arrow(draw, 240 + bw, y0 + bh // 2, 540, y0 + bh // 2)
    # 2 -> 3
    draw_arrow(draw, 540 + bw // 2, y0 + bh, 540 + bw // 2, y1)
    # 3 -> 4
    draw_arrow(draw, 540 + bw, y1 + bh // 2, 830, y1 + bh // 2)
    # 3 -> 5 (на кухню)
    draw.line([(540, y1 + bh // 2), (350, y1 + bh // 2)], fill="#34495E", width=3)
    draw_arrow(draw, 350, y1 + bh // 2, 350, y2)
    # 5 -> 6
    draw_arrow(draw, 240 + bw, y2 + bh // 2, 540, y2 + bh // 2)
    # 6 -> 7
    draw_arrow(draw, 540 + bw, y2 + bh // 2, 830, y2 + bh // 2)
    # 7 -> Выдача
    draw_arrow(draw, 830 + bw // 2, y2 + bh, 830 + bw // 2, y3)
    # Выдача -> 8 (Клиент)
    draw.line([(1080, y3 + bh // 2), (1230, y3 + bh // 2)], fill="#16A34A", width=3)
    draw_arrow(draw, 1230, y3 + bh // 2, 1230, y0 + bh, color="#16A34A")

    img.save(output_path)
    print(f"[OK] Схема сохранена: {output_path}")

if __name__ == "__main__":
    out = r"D:\Dokumente\gemini\Диплом_Пиццерия\bp_diagram.png"
    generate_diagram(out)
