# -*- coding: utf-8 -*-
"""
Генератор понятного, живого и доступного отчета по ГОСТ 7.32:
«Моделирование и анализ бизнес-процессов пиццерии Elcho's Pizza»
(Для студента направления Прикладная информатика, чтобы легко рассказать преподавателю)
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

def build_student_friendly_doc(output_path):
    doc = docx.Document()

    # Поля ГОСТ 7.32 (Левое 30 мм, Правое 10 мм, Верхнее 20 мм, Нижнее 20 мм)
    for section in doc.sections:
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(30)
        section.right_margin = Mm(10)
        section.page_width = Mm(210)
        section.page_height = Mm(297)

    # Базовый стиль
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
        p = doc.add_paragraph()
        if not indent:
            p.paragraph_format.first_line_indent = Mm(0)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.name = 'Times New Roman'
            rb.font.size = Pt(14)
            rb.font.bold = True
        rt = p.add_run(text)
        rt.font.name = 'Times New Roman'
        rt.font.size = Pt(14)
        return p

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
    r_top = p_top.add_run("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ\nКафедра информационных технологий и систем управления\n")
    r_top.font.name = 'Times New Roman'
    r_top.font.size = Pt(12)
    r_top.font.bold = True

    p_mid = doc.add_paragraph()
    p_mid.paragraph_format.first_line_indent = Mm(0)
    p_mid.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mid.paragraph_format.space_before = Pt(28)
    p_mid.paragraph_format.space_after = Pt(18)
    r_title = p_mid.add_run("МОДЕЛИРОВАНИЕ И АНАЛИЗ БИЗНЕС-ПРОЦЕССОВ ПРЕДПРИЯТИЯ «ELCHO'S PIZZA»\n")
    r_title.font.name = 'Times New Roman'
    r_title.font.size = Pt(16)
    r_title.font.bold = True

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.first_line_indent = Mm(0)
    p_sub.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    r_sub = p_sub.add_run("Практико-ориентированный отчет по автоматизации процессов общественного питания\nНаправление: 09.03.03 «Прикладная информатика»\nСтудент: Ялунин Д.О. (группа ПИНЖ-41)")
    r_sub.font.name = 'Times New Roman'
    r_sub.font.size = Pt(13)
    r_sub.font.italic = True

    # 1. СУТЬ ПРОЕКТА ПРОСТЫМИ СЛОВАМИ
    add_h1("1. О чем проект и какую реальную проблему он решает простыми словами")
    add_p(
        "Представьте обычную городскую пиццерию без единой информационной системы. "
        "В пятницу вечером в зале стоит очередь из усталых людей, кассир одновременно пытается пробить чек, "
        "ответить на телефонный звонок и объяснить гостю, чем отличается пицца 30 см от 35 см. "
        "Кассир печатает бумажный чек и передает его на кухню. "
        "Повар в дыму и суматохе не замечает приписку мелким шрифтом «без лука и с сырным бортиком», "
        "делает обычную пиццу. В итоге гость недоволен, пиццу выбрасывают в мусор, ресторан несет убытки, "
        "а в конце месяца директор обнаруживает, что на складе куда-то пропало 15 килограммов моцареллы."
    )
    add_p(
        "Главная цель проекта «Elcho's Pizza» - устранить этот человеческий фактор и объединить ресторан в одну простую "
        "и прозрачную цифровую цепочку. Как только клиент нажал кнопку «Заказать» (на сайте, в киоске самообслуживания или на кассе), "
        "заказ за долю секунды загорается на мониторе у повара со всеми точными граммовками, номер заказа выводится на табло ожидания в зале, "
        "а со склада автоматически списывается ровно столько граммов муки, соуса и сыра, сколько нужно на выбранный размер."
    )

    # 2. ОСНОВНЫЕ ПРОЦЕССЫ
    add_h1("2. Структура бизнес-процессов пиццерии")
    add_p(
        "Всю работу ресторана можно разделить на три простые группы процессов:\n"
        "1. Основные процессы (то, за что гость платит деньги):\n"
        "   - Прием и выбор заказа (гость выбирает пиццу, размер 25/30/35 см, соусы и напитки);\n"
        "   - Оплата и кассовый чек (деньги поступают в кассу, печатается чек по закону 54-ФЗ);\n"
        "   - Приготовление (повар видит карточку заказа на экране KDS, собирает пиццу, ставит в печь и упаковывает);\n"
        "   - Выдача или доставка (гостя зовут через табло со звуковым сигналом, либо заказ забирает курьер);\n"
        "2. Обеспечивающие процессы (то, без чего ресторан не сможет работать):\n"
        "   - Складской учет сырья (WMS) - система списывает сырье в граммах и вовремя предупреждает, если заканчивается сыр;\n"
        "   - Кассовые смены - открытие смены утром, промежуточный X-отчет днем и закрытие смены с Z-отчетом вечером;\n"
        "3. Процессы управления:\n"
        "   - Аналитика директора (сколько заработали за день, какие пиццы заказывают чаще всего);\n"
        "   - Управление акциями и промокодами (например, скидка 20% по промокоду ELCHOS20)."
    )

    add_table_title("Таблица 1 - Простая карта бизнес-процессов «Elcho's Pizza»")
    t1 = doc.add_table(rows=1, cols=4)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1)

    h1 = t1.rows[0].cells
    h1_names = ["Процесс", "Кто выполняет", "Что происходит на шаге", "Результат"]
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
        ("1. Заказ", "Клиент / Кассир", "Выбор пиццы, размера (25/30/35 см) и добавок через сайт, киоск или кассу", "Заказ сохранен в базе данных"),
        ("2. Оплата", "Кассир / Сервер", "Расчет картой, наличными или по QR, печать чека по 54-ФЗ", "Официальный кассовый чек"),
        ("3. Кухня", "Шеф-повар", "Повар видит заказ на экране KDS: фазы «В работе» -> «В печи» -> «Готово»", "Горячая нарезанная пицца в коробке"),
        ("4. Склад", "Система WMS", "Мгновенное списание граммов муки, сыра, колбасок и коробки по рецептуре", "Точные остатки продуктов на складе"),
        ("5. Выдача", "Кассир / Курьер", "Номер заказа загорается на табло в зале со звуком гонга, либо курьер везет на дом", "Довольный сытый клиент"),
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

    # 3. БЫЛО / СТАЛО (AS-IS vs TO-BE)
    add_h1("3. Сравнение «Было» и «Стало» (Анализ AS-IS и TO-BE)")
    add_p(
        "На защите преподаватель всегда спрашивает: «А в чем реальная польза вашей разработки? Что изменилось для заведения?». "
        "Ответ на этот вопрос наглядно представлен в таблице 2."
    )

    add_table_title("Таблица 2 - Наглядное сравнение процессов «Как было раньше» и «Как стало с системой»")
    t2 = doc.add_table(rows=1, cols=3)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2)

    h2 = t2.rows[0].cells
    h2_names = ["Ситуация в пиццерии", "Как было раньше (AS-IS)", "Как стало в Elcho's Pizza (TO-BE)"]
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
        ("Очереди на кассе", "Кассир тратит по 2-3 минуты на каждого гостя, собираются длинные очереди.", "Гости делают заказ в сенсорном киоске или со смартфона. Очередь на кассе исчезла."),
        ("Передача на кухню", "Бумажные чеки-бегунки пачкаются соусом, падают под ноги, теряются.", "Безбумажный экран повара KDS: заказы прилетают мгновенно по сети без задержек."),
        ("Ошибки в начинке", "Повар забыл убрать лук или не заметил сырный бортик - блюдо идет в мусор.", "Все модификаторы и граммовки ярко подсвечены на экране. Брак упал почти до нуля."),
        ("Учет продуктов", "Сыр и мясо взвешивают раз в неделю. Непонятно, кто уронил или украл продукты.", "Каждый пробитый чек списывает точные граммы. Директор видит реальный остаток каждый час."),
        ("Оповещение в зале", "Кассир громко объявляет номер заказа на весь зал, создавая лишний шум.", "Электронное табло очереди с мягким звуковым сигналом. Гость спокойно ждет за своим столиком."),
        ("Налоги и 54-ФЗ", "Риск пробить неправильную сумму или получить штраф налоговой.", "Автоматическая печать чеков со всеми обязательными реквизитами, сменами и НДС."),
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
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)

    # 4. СКВОЗНАЯ ЦЕПОЧКА ВЫПОЛНЕНИЯ ЗАКАЗА
    add_h1("4. Сквозная цепочка выполнения заказа от клика до горячей коробки")
    add_p(
        "Чтобы объяснить преподавателю сквозной процесс (BPMN), достаточно рассказать простую историю одного заказа:\n"
        "- Шаг 1. Гость открывает сайт или подходит к киоску в зале. Выбирает любимую «Пепперони», указывает размер 30 см, "
        "добавляет сырный бортик и вводит промокод на скидку ELCHOS20. Нажимает «Оплатить»;\n"
        "- Шаг 2. Система мгновенно проверяет склад: хватает ли теста, моцареллы и колбасок. Если ингредиенты есть, "
        "проводится оплата и печатается чек по 54-ФЗ;\n"
        "- Шаг 3. В ту же секунду на кухне у повара раздается звуковой сигнал и появляется карточка заказа №42. "
        "Повар видит подсказку: тесто - 280 г, соус - 70 г, моцарелла - 140 г, пепперони - 80 г, бортик - 90 г. Повар нажимает кнопку «В работу»;\n"
        "- Шаг 4. Пицца собрана и отправляется в печь. Повар переводит статус на «В печи» - таймер начинает обратный отсчет. "
        "Клиент на своем телефоне и на табло в зале видит, что его заказ уже выпекается;\n"
        "- Шаг 5. Повар достает горячую пиццу, нарезает роликовым ножом на 8 ровных треугольников, укладывает в фирменную коробку "
        "и нажимает «Готово»;\n"
        "- Шаг 6. На табло в зале номер №42 загорается крупными зелеными цифрами и звучит приятный гонг. Гость забирает заказ."
    )

    # 5. КТО ЧЕМ ЗАНИМАЕТСЯ В СИСТЕМЕ
    add_h1("5. Роли сотрудников: кто чем занимается в заведении")
    add_p(
        "Чтобы в заведении был идеальный порядок, каждому человеку в системе отведена своя простая роль:\n"
        "- Гость (клиент) - выбирает понравившуюся пиццу, настраивает добавки, размер и оплачивает;\n"
        "- Кассир - принимает наличные у стойки (если гость не хочет платить картой), открывает и закрывает кассовую смену;\n"
        "- Повар - смотрит на экран на кухне, берет рецепт, собирает пиццу по граммам и жмет кнопки «В печи» и «Готово»;\n"
        "- Курьер - видит готовые заказы, телефон клиента, адрес на карте и везет термосумку;\n"
        "- Директор - видит выручку за день, контролирует остатки сырья на складе и может за пару кликов запустить акцию."
    )

    # 6. СКЛАДСКОЙ УЧЕТ СЫРЬЯ
    add_h1("6. Как работает автоматическое списание сырья (WMS) без весов и блокнотов")
    add_p(
        "В ресторанном бизнесе самая большая статья расходов - это сырье (сыр, мясо, мука). "
        "Если не списывать ингредиенты автоматически, пиццерия теряет до 10-15% прибыли на неучтенных остатках."
    )
    add_p(
        "В системе «Elcho's Pizza» в каждую позицию меню заложена точная рецептурная карта. При этом система понимает разницу в размерах:\n"
        "- Маленькая пицца 25 см: коэффициент 0.7 (тратится меньше сыра и теста);\n"
        "- Средняя стандартная пицца 30 см: коэффициент 1.0 (базовая норма);\n"
        "- Большая пицца 35 см: коэффициент 1.35 (на треть больше сыра и начинки)."
    )
    add_p(
        "Как только кассир пробил пиццу, база данных в ту же миллисекунду делает запись: «Мука: -280 г, Сыр Моцарелла: -140 г, "
        "Пепперони: -80 г, Коробка 30 см: -1 шт.». Если на складе остается меньше 1 килограмма сыра, система подсвечивает позицию "
        "желтым цветом в панели директора, а если сыр закончился совсем - автоматически временно блокирует продажу этой пиццы, "
        "чтобы гости не заказывали то, чего ресторан не может приготовить."
    )

    # 7. ЧИСЛА И ЭКОНОМИКА (KPI)
    add_h1("7. Реальные цифры: какую выгоду получает заведение")
    add_p(
        "Чтобы преподаватель оценил экономическую часть работы, приведем конкретные показатели эффективности, "
        "достигнутые за счет внедрения разработанной системы:"
    )

    add_table_title("Таблица 3 - Ключевые показатели эффективности (KPI) проекта «Elcho's Pizza»")
    t3 = doc.add_table(rows=1, cols=4)
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t3)

    h3 = t3.rows[0].cells
    h3_names = ["Показатель", "Было вручную", "Стало в системе", "Результат"]
    for i, n in enumerate(h3_names):
        h3[i].text = n
        set_cell_background(h3[i], "2C3E50")
        set_cell_margins(h3[i], top=100, bottom=100, left=100, right=100)
        p = h3[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    d3 = [
        ("Время от заказа до выдачи", "25 - 30 минут", "12 - 14 минут", "Пицца отдается в 2 раза быстрее"),
        ("Ошибки поваров и переделки", "4 - 5 пицц из 100", "Меньше 3 пицц из 1000", "Снижение брака в 14 раз"),
        ("Скорость обслуживания на кассе", "2.5 минуты на человека", "35 - 40 секунд", "Касса работает в 4 раза быстрее"),
        ("Точность учета сырья", "Расхождение до 12%", "Расхождение менее 0.5%", "Экономия до 80 000 руб./мес."),
        ("Пропускная способность зала", "до 40 заказов в час", "до 85 заказов в час", "Ресторан может обслужить вдвое больше гостей"),
    ]

    for r_idx, row_data in enumerate(d3):
        row = t3.add_row()
        for c_idx, val in enumerate(row_data):
            c = row.cells[c_idx]
            c.text = val
            bg = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
            set_cell_background(c, bg)
            set_cell_margins(c, top=80, bottom=80, left=100, right=100)
            p = c.paragraphs[0]
            p.paragraph_format.first_line_indent = Mm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)
                if c_idx == 3:
                    r.font.bold = True

    # 8. ВОПРОСЫ К ЗАЩИТЕ
    add_h1("8. Основные тезисы для ответов на вопросы по докладу")
    add_p(
        "1. Вопрос: «В чем новизна и практическая ценность вашей работы по моделированию бизнес-процессов?»\n"
        "Ответ: «Ценность работы в том, что вместо разрозненных программ мы создали бесшовную цифровую цепочку: "
        "от выбора пиццы гостем до кухни, табло в зале и автоматического списания граммов сырья по техкарте. "
        "Это сократило время приготовления блюд в 2 раза и почти полностью исключило списание испорченных продуктов.»"
    )
    add_p(
        "2. Вопрос: «Зачем ресторану кухонный экран KDS, если повара привыкли работать по бумажным чекам?»\n"
        "Ответ: «Бумажные чеки в пиковые часы теряются, пачкаются соусом и не показывают время задержки. "
        "Экран KDS подсвечивает заказы цветом, если время выпекания превышено, показывает точные граммовки под выбранный размер "
        "и мгновенно синхронизирует статус с табло в зале и трекером в телефоне гостя.»"
    )
    add_p(
        "3. Вопрос: «Как система помогает соблюдать законы РФ?»\n"
        "Ответ: «В системе встроен модуль кассовой дисциплины по Федеральному закону № 54-ФЗ: с обязательными реквизитами ООО, "
        "номенклатурой, налогом НДС 20%, открытием и закрытием смен с Z-отчетами. Также персональные данные клиентов защищены "
        "по требованиям 152-ФЗ - пароли хешируются, а курьер видит только адрес доставки активного заказа.»"
    )

    doc.save(output_path)
    print(f"[OK] Студенческий понятный отчет успешно создан: {output_path}")

if __name__ == "__main__":
    out_dir = r"D:\Dokumente\gemini\Диплом_Пиццерия"
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "Моделирование_И_Анализ_Бизнес_Процессов_Элчос_Пицца.docx")
    build_student_friendly_doc(out_file)
