# -*- coding: utf-8 -*-
"""
Генератор отчета по ГОСТ 7.32:
«Моделирование и анализ бизнес-процессов предприятия Elcho's Pizza»
"""

import os
import docx
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_table_borders(table, color="D0D5DD"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def build_doc(output_path):
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(30)
        section.right_margin = Mm(10)
        section.page_width = Mm(210)
        section.page_height = Mm(297)

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.first_line_indent = Mm(12.5)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def add_p(text, bold_prefix="", indent=True):
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        last_p = None
        for idx, line in enumerate(lines):
            p = doc.add_paragraph()
            if not indent:
                p.paragraph_format.first_line_indent = Mm(0)
            if idx == 0 and bold_prefix:
                rb = p.add_run(bold_prefix)
                rb.font.name = 'Times New Roman'
                rb.font.size = Pt(14)
                rb.font.bold = True
            rt = p.add_run(line)
            rt.font.name = 'Times New Roman'
            rt.font.size = Pt(14)
            last_p = p
        return last_p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Mm(0)
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(15)
        run.font.bold = True
        return p

    def add_table_title(title):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Mm(0)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        return p

    # ТИТУЛ
    p_top = doc.add_paragraph()
    p_top.paragraph_format.first_line_indent = Mm(0)
    p_top.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_top = p_top.add_run("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ\nКафедра информационных технологий и систем управления")
    r_top.font.name = 'Times New Roman'
    r_top.font.size = Pt(12)
    r_top.font.bold = True

    p_mid = doc.add_paragraph()
    p_mid.paragraph_format.first_line_indent = Mm(0)
    p_mid.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mid.paragraph_format.space_before = Pt(28)
    p_mid.paragraph_format.space_after = Pt(18)
    r_title = p_mid.add_run("МОДЕЛИРОВАНИЕ И АНАЛИЗ БИЗНЕС-ПРОЦЕССОВ ПРЕДПРИЯТИЯ «ELCHO'S PIZZA»")
    r_title.font.name = 'Times New Roman'
    r_title.font.size = Pt(16)
    r_title.font.bold = True

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.first_line_indent = Mm(0)
    p_sub.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    r_sub = p_sub.add_run("Домашнее задание по дисциплине «Моделирование и анализ бизнес-процессов»\nНаправление: 09.03.03 «Прикладная информатика»\nСтудент: Ялунин Д.О. (группа ПИНЖ-41)")
    r_sub.font.name = 'Times New Roman'
    r_sub.font.size = Pt(13)
    r_sub.font.italic = True

    # 1. ОБЩАЯ ХАРАКТЕРИСТИКА ОБЪЕКТА ИССЛЕДОВАНИЯ
    add_h1("1. Общая характеристика объекта исследования")
    add_p(
        "Объектом исследования является предприятие общественного питания «Elcho's Pizza», "
        "специализирующееся на приготовлении пиццы, закусок и напитков с обслуживанием гостей в зале, "
        "навынос и через собственную службу доставки."
    )
    add_p(
        "Целью моделирования бизнес-процессов является формализация всех этапов работы пиццерии "
        "в единой цифровой среде: от оформления заказа клиентом до приготовления на кухне, выдачи и "
        "автоматического учета расхода ингредиентов на складе."
    )

    # 2. КЛАССИФИКАЦИЯ БИЗНЕС-ПРОЦЕССОВ
    add_h1("2. Классификация бизнес-процессов предприятия")
    add_p(
        "Деятельность предприятия «Elcho's Pizza» разделена на три основные группы бизнес-процессов:\n"
        "1. Основные процессы (создают ценность для клиента):\n"
        "• Прием и регистрация заказа (через сайт, киоск самообслуживания или кассу POS);\n"
        "• Оплата и фискализация чека (наличными, картой или по QR-коду согласно 54-ФЗ);\n"
        "• Приготовление блюд на кухне (контроль этапов через кухонный дисплей KDS);\n"
        "• Выдача заказа в зале (через электронное табло очереди) или доставка курьером.\n"
        "2. Обеспечивающие процессы (поддерживают работу предприятия):\n"
        "• Складской учет сырья (автоматическое списание ингредиентов в граммах по рецептуре);\n"
        "• Управление стоп-листами (скрытие позиций из меню при нехватке продуктов);\n"
        "• Кассовая дисциплина (открытие смены, формирование X-отчетов - промежуточных отчетов без гашения для контроля текущей выручки, и Z-отчетов - итоговых отчетов с гашением и обнулением счетчика при закрытии смены).\n"
        "3. Процессы управления (контроль и развитие):\n"
        "• Аналитика продаж и выручки (контроль среднего чека и спроса);\n"
        "• Управление меню, ценами и промокодами."
    )

    add_table_title("Таблица 1 - Карта бизнес-процессов предприятия «Elcho's Pizza»")
    t1 = doc.add_table(rows=1, cols=4)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1)

    h1 = t1.rows[0].cells
    h1_names = ["Процесс", "Исполнитель", "Содержание процесса", "Результат"]
    for i, n in enumerate(h1_names):
        h1[i].text = n
        set_cell_background(h1[i], "2C3E50")
        set_cell_margins(h1[i], top=100, bottom=100, left=100, right=100)
        p = h1[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    d1 = [
        ("1. Прием заказа", "Клиент / Кассир", "Выбор пиццы, диаметра (25/30/35 см) и добавок через сайт, киоск или кассу", "Зарегистрированный заказ в базе данных"),
        ("2. Оплата", "Кассир / Система", "Расчет и формирование фискального чека по 54-ФЗ", "Оплаченный заказ и чек"),
        ("3. Приготовление", "Шеф-повар", "Выполнение заказа на экране KDS: «В работу» -> «В печи» -> «Готово»", "Готовая упакованная пицца"),
        ("4. Списание сырья", "Система WMS", "Автоматический вычет граммов муки, сыра, соуса и упаковки по техкарте", "Актуальные остатки на складе"),
        ("5. Выдача / Доставка", "Кассир / Курьер", "Вызов гостя через табло зала со звуковым сигналом или доставка по адресу", "Заказ передан клиенту"),
    ]

    for r_idx, row_data in enumerate(d1):
        row = t1.add_row()
        for c_idx, val in enumerate(row_data):
            c = row.cells[c_idx]
            c.text = val
            bg = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
            set_cell_background(c, bg)
            set_cell_margins(c, top=80, bottom=80, left=100, right=100)
            p = c.paragraphs[0]
            p.paragraph_format.first_line_indent = Mm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)

    # 3. СКВОЗНАЯ ЦЕПОЧКА ВЫПОЛНЕНИЯ ЗАКАЗА
    add_h1("3. Модель сквозного процесса выполнения заказа")
    add_p(
        "Сквозной бизнес-процесс выполнения заказа в системе «Elcho's Pizza» включает пять последовательных этапов:\n"
        "• Этап 1. Оформление заказа: клиент выбирает блюдо, указывает размер (25, 30 или 35 см), "
        "добавки и способ получения (в зале, самовывоз или доставка), при необходимости применяет промокод.\n"
        "• Этап 2. Валидация и оплата: система проверяет наличие ингредиентов на складе, рассчитывает итоговую сумму "
        "с учетом скидки и формирует кассовый чек.\n"
        "• Этап 3. Передача на кухню и списание сырья: заказ мгновенно отображается на кухонном дисплее KDS "
        "с указанием точных граммовок, а со склада списываются необходимые продукты.\n"
        "• Этап 4. Производство: повар последовательно переводит заказ по статусам «В работу», «В печи» и «Готово». "
        "Обновление статуса синхронизируется с табло в зале и экраном отслеживания клиента.\n"
        "• Этап 5. Выдача или доставка: при самовывозе номер заказа загорается на табло зала со звуковым сигналом; "
        "при доставке заказ передается курьеру с адресом и контактами клиента."
    )

    diagram_path = r"D:\Dokumente\gemini\Диплом_Пиццерия\bp_diagram.png"
    if os.path.exists(diagram_path):
        img_p = doc.add_paragraph()
        img_p.paragraph_format.first_line_indent = Mm(0)
        img_p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_p.paragraph_format.space_before = Pt(10)
        img_p.paragraph_format.space_after = Pt(4)
        run_img = img_p.add_run()
        run_img.add_picture(diagram_path, width=Mm(165))

        cap_p = doc.add_paragraph()
        cap_p.paragraph_format.first_line_indent = Mm(0)
        cap_p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_after = Pt(10)
        r_cap = cap_p.add_run("Рисунок 1 - Схема сквозного бизнес-процесса выполнения заказа «Elcho's Pizza»")
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(12)
        r_cap.font.italic = True

        add_p(
            "На рисунке 1 представлена схема взаимодействия четырех функциональных зон (дорожек): "
            "клиента, кассовой системы, кухни (KDS) и зоны выдачи/доставки. "
            "После оплаты заказа система одновременно формирует чек 54-ФЗ, списывает ингредиенты со склада (WMS) "
            "и передает карточку заказа на кухонный экран, что исключает задержки между этапами."
        )

    # 4. РОЛИ УЧАСТНИКОВ
    add_h1("4. Роли участников в бизнес-процессах")
    add_p(
        "В системе четко разграничены функции каждого участника:\n"
        "• Клиент - формирует корзину, выбирает параметры блюда и оплачивает заказ;\n"
        "• Кассир - принимает наличную оплату, работает с кассовой сменой (X/Z-отчеты) и выдает заказы в зале;\n"
        "• Повар - контролирует очередь на кухонном дисплее KDS, готовит блюда по нормам и обновляет статусы;\n"
        "• Курьер - получает готовые заказы на доставку, видит адрес и подтверждает вручение;\n"
        "• Администратор (директор) - управляет меню, ценами, промокодами и контролирует складские остатки."
    )

    # 5. СКЛАДСКОЙ УЧЕТ СЫРЬЯ
    add_h1("5. Моделирование процесса складского учета сырья (WMS)")
    add_p(
        "Каждое блюдо в системе привязано к технологической карте. При продаже пиццы списание ингредиентов "
        "происходит автоматически с учетом коэффициента диаметра: 0.70 для пиццы 25 см, 1.00 для 30 см и 1.35 для 35 см."
    )
    add_p(
        "Например, при продаже пиццы «Пепперони 30 см» со склада списывается 280 г теста, 70 г томатного соуса, "
        "140 г сыра Моцарелла, 80 г пепперони и 1 коробка. Если остаток ключевого ингредиента падает ниже порогового значения, "
        "система уведомляет администратора и переводит позицию в стоп-лист."
    )

    # 6. АНАЛИЗ УЗКИХ МЕСТ И ПОКАЗАТЕЛИ ЭФФЕКТИВНОСТИ
    add_h1("6. Анализ узких мест и показатели эффективности процессов")
    add_p(
        "В ходе анализа бизнес-процессов пиццерии были выделены ключевые узкие места и способы их решения в проекте:\n"
        "• Нагрузка на кассовую зону в пиковые часы: решается за счет киоска самообслуживания и онлайн-витрины;\n"
        "• Ошибки при передаче модификаций заказа на кухню: исключаются благодаря визуальному отображению добавок на экране KDS;\n"
        "• Расхождения в остатках сырья: устраняются автоматическим списанием ингредиентов в граммах при каждой продаже."
    )

    add_table_title("Таблица 2 - Ключевые показатели эффективности (KPI) процессов «Elcho's Pizza»")
    t2 = doc.add_table(rows=1, cols=3)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2)

    h2 = t2.rows[0].cells
    h2_names = ["Показатель эффективности", "Значение в системе", "Значение для бизнеса"]
    for i, n in enumerate(h2_names):
        h2[i].text = n
        set_cell_background(h2[i], "2C3E50")
        set_cell_margins(h2[i], top=100, bottom=100, left=100, right=100)
        p = h2[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    d2 = [
        ("Время выполнения заказа", "12 - 14 минут", "Высокая скорость обслуживания гостей"),
        ("Доля брака при сборке", "менее 0.3%", "Минимизация списаний испорченных блюд"),
        ("Скорость оформления на кассе", "35 - 40 секунд", "Отсутствие очередей в час пик"),
        ("Точность учета сырья", "расхождение менее 0.5%", "Прозрачный контроль себестоимости"),
        ("Пропускная способность зала", "до 85 заказов в час", "Увеличение выручки в пиковые нагрузки"),
    ]

    for r_idx, row_data in enumerate(d2):
        row = t2.add_row()
        for c_idx, val in enumerate(row_data):
            c = row.cells[c_idx]
            c.text = val
            bg = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
            set_cell_background(c, bg)
            set_cell_margins(c, top=80, bottom=80, left=100, right=100)
            p = c.paragraphs[0]
            p.paragraph_format.first_line_indent = Mm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx != 1 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)
                if c_idx == 1:
                    r.font.bold = True

    # 7. ЗАКЛЮЧЕНИЕ
    add_h1("7. Заключение")
    add_p(
        "Проведенный анализ и моделирование бизнес-процессов «Elcho's Pizza» показывают, что объединение "
        "каналов приема заказов, кухонного дисплея KDS, электронного табло выдачи и складского учета WMS "
        "в единой системе позволяет автоматизировать полный цикл обслуживания клиентов, снизить количество ошибок персонала "
        "и обеспечить точный контроль расхода сырья."
    )

    doc.save(output_path)
    print(f"[OK] Документ успешно обновлен: {output_path}")

if __name__ == "__main__":
    out_dir = r"D:\Dokumente\gemini\Диплом_Пиццерия"
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "Моделирование_И_Анализ_Бизнес_Процессов_Элчос_Пицца.docx")
    build_doc(out_file)
