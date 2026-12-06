from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "quotekit.db"
STATUSES = ["Draft", "Sent", "Accepted", "Declined"]
STATUS_LABELS = {
    "en": STATUSES,
    "ru": ["Черновик", "Отправлена", "Принята", "Отклонена"],
}
CURRENCIES = {"EUR": "€ Euro", "USD": "$ US Dollar", "GBP": "£ British Pound", "CAD": "C$ Canadian Dollar", "AUD": "A$ Australian Dollar", "NZD": "NZ$ New Zealand Dollar", "CHF": "CHF Swiss Franc", "JPY": "¥ Japanese Yen"}
CURRENCY_SYMBOLS = {"EUR": "€", "USD": "$", "GBP": "£", "CAD": "C$", "AUD": "A$", "NZD": "NZ$", "CHF": "CHF ", "JPY": "¥"}
INK = "#17211D"
MUTED = "#738078"
GREEN = "#1E6B50"
PALE = "#EFF5F1"

RU = {
    "Language": "Язык", "English": "Английский", "Russian": "Русский",
    "Dashboard": "Обзор", "Create quote": "Создать смету", "All quotes": "Все сметы", "Business details": "Данные компании",
    "Clear quotes. Confident decisions.": "Понятные сметы. Уверенные решения.",
    "A simple quoting tool for small service businesses": "Простой инструмент для смет малого бизнеса",
    "YOUR WORKSPACE": "ВАШЕ РАБОЧЕЕ ПРОСТРАНСТВО", "Your quotes, organised": "Все сметы в порядке",
    "QUOTEKIT · BUILT FOR SMALL BUSINESSES": "QUOTEKIT · ДЛЯ МАЛОГО БИЗНЕСА",
    "Spend less time quoting. More time doing great work.": "Меньше времени на сметы. Больше — на хорошую работу.",
    "Create clear estimates, send a polished PDF, and keep every client proposal moving forward.": "Создавайте понятные сметы, отправляйте готовые PDF и следите за предложениями клиентам.",
    "A clearer way to close": "Понятный путь к сделке", "Design & planning": "Дизайн и планирование",
    "Materials": "Материалы", "Ready to send": "Готово к отправке", "Total quotes": "Всего смет",
    "Created this month": "Создано в этом месяце", "Accepted quotes": "Принятые сметы",
    "Accepted quote totals: ": "Суммы принятых смет: ", "No accepted quotes yet.": "Пока нет принятых смет.",
    "Recent quotes": "Недавние сметы", "Quote #": "№ сметы", "Client": "Клиент", "Date": "Дата",
    "Status": "Статус", "Total": "Итого", "Nothing here yet. Create your first quote to get started.": "Здесь пока пусто. Создайте первую смету.",
    "Quick start": "Быстрый старт", "**1.** Add a client and line items\n\n**2.** Review the totals and validity date\n\n**3.** Download the PDF and send it to your client": "**1.** Добавьте клиента и позиции\n\n**2.** Проверьте сумму и срок действия\n\n**3.** Скачайте PDF и отправьте клиенту",
    "Your data is stored locally in this project.": "Данные хранятся локально в проекте.",
    "New document": "Новый документ", "Enter your client's details and add services or materials. The total updates automatically.": "Укажите данные клиента и добавьте услуги или материалы. Сумма пересчитывается автоматически.",
    "Name or company *": "Имя или компания *", "e.g. Greenleaf Studio": "Например, Greenleaf Studio", "Email": "Электронная почта",
    "Phone": "Телефон", "Valid until": "Действительна до", "VAT, %": "НДС, %", "Currency": "Валюта",
    "Currency is saved with this quote. No exchange-rate conversion is applied.": "Валюта сохраняется в смете. Конвертация валют не выполняется.",
    "Draft": "Черновик", "Sent": "Отправлена", "Accepted": "Принята", "Declined": "Отклонена",
    "Services and materials": "Услуги и материалы", "Description": "Описание", "Quantity": "Количество",
    "Professional service": "Работа специалиста", "e.g. Professional service": "Например, работа специалиста", "Remove this line": "Удалить позицию",
    "＋ Add line item": "＋ Добавить позицию", "Prices are shown in the selected quote currency.": "Цены указаны в выбранной валюте сметы.",
    "Subtotal": "Подытог", "VAT": "НДС", "Notes and terms": "Условия и примечания",
    "e.g. 50% deposit, estimated delivery within 5 business days.": "Например: предоплата 50%, срок выполнения — 5 рабочих дней.",
    "Save quote": "Сохранить смету", "Enter a client or company name.": "Укажите имя клиента или название компании.",
    "Add at least one line item with a description and quantity greater than zero.": "Добавьте хотя бы одну позицию с описанием и количеством больше нуля.",
    "Quote": "Смета", "saved.": "сохранена.", "Download PDF": "Скачать PDF",
    "History and status": "История и статусы", "Search": "Поиск", "Quote number or client name": "Номер сметы или имя клиента",
    "All statuses": "Все статусы", "No matching quotes found.": "Сметы не найдены.", "Select a quote": "Выберите смету",
    "Created {created} · valid until {valid_until}": "Создана {created} · действительна до {valid_until}", "Unit price": "Цена за единицу",
    "Amount": "Сумма", "Notes": "Примечания", "Quote status": "Статус сметы",
    "PDF settings": "Настройки PDF", "These details appear at the top of every quote PDF.": "Эти данные появятся вверху PDF-сметы.",
    "Business name": "Название компании", "Address": "Адрес", "Save details": "Сохранить данные",
    "Business details saved.": "Данные компании сохранены.", "QuoteKit — Business Quotes": "QuoteKit — Сметы для бизнеса",
    "Quote number": "Номер сметы", "Description": "Описание", "Qty": "Кол-во", "Unit price": "Цена за ед.",
    "Subtotal": "Подытог", "TOTAL": "ИТОГО", "Notes and terms": "Условия и примечания",
    "Thank you for your business.": "Спасибо за обращение!", "My Business": "Моя компания",
}


def tr(text: str, language: str) -> str:
    return RU.get(text, text) if language == "ru" else text


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS quotes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL UNIQUE,
                client TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created TEXT NOT NULL,
                valid_until TEXT NOT NULL,
                vat_rate REAL NOT NULL DEFAULT 0,
                currency TEXT NOT NULL DEFAULT 'EUR',
                subtotal REAL NOT NULL,
                vat_amount REAL NOT NULL,
                total REAL NOT NULL,
                notes TEXT,
                status TEXT NOT NULL DEFAULT 'Draft'
            );
            CREATE TABLE IF NOT EXISTS quote_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quote_id INTEGER NOT NULL REFERENCES quotes(id) ON DELETE CASCADE,
                description TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                line_total REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executemany(
            "INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)",
            [("business_name", "My Business"), ("business_email", ""), ("business_phone", ""), ("business_address", "")],
        )
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(quotes)")}
        if "currency" not in columns:
            conn.execute("ALTER TABLE quotes ADD COLUMN currency TEXT NOT NULL DEFAULT 'EUR'")
        conn.execute("UPDATE quotes SET status = 'Draft' WHERE status = 'Черновик'")
        conn.execute("UPDATE quotes SET status = 'Sent' WHERE status = 'Отправлена'")
        conn.execute("UPDATE quotes SET status = 'Accepted' WHERE status = 'Принята'")
        conn.execute("UPDATE quotes SET status = 'Declined' WHERE status = 'Отклонена'")
        conn.execute("UPDATE settings SET value = 'My Business' WHERE key = 'business_name' AND value = 'Моя компания'")


def get_settings() -> dict[str, str]:
    with connect() as conn:
        return {row["key"]: row["value"] for row in conn.execute("SELECT key, value FROM settings")}


def save_settings(values: dict[str, str]) -> None:
    with connect() as conn:
        conn.executemany(
            "INSERT INTO settings(key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            values.items(),
        )


def money(value: float, currency: str = "EUR") -> str:
    decimals = 0 if currency == "JPY" else 2
    formatted = f"{value:,.{decimals}f}".replace(",", " ")
    return f"{CURRENCY_SYMBOLS.get(currency, currency + ' ')}{formatted}"


def create_quote(client: str, email: str, phone: str, valid_until: date, vat_rate: float, currency: str, notes: str, items: list[dict[str, Any]]) -> str:
    subtotal = sum(item["quantity"] * item["unit_price"] for item in items)
    vat_amount = subtotal * vat_rate / 100
    total = subtotal + vat_amount
    now = date.today()
    with connect() as conn:
        next_id = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM quotes").fetchone()[0]
        number = f"QK-{now:%y%m}-{next_id:04d}"
        cursor = conn.execute(
            """INSERT INTO quotes(number, client, email, phone, created, valid_until, vat_rate, currency,
               subtotal, vat_amount, total, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (number, client.strip(), email.strip(), phone.strip(), now.isoformat(), valid_until.isoformat(), vat_rate,
             currency, subtotal, vat_amount, total, notes.strip()),
        )
        quote_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO quote_items(quote_id, description, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?)",
            [(quote_id, item["description"], item["quantity"], item["unit_price"], item["quantity"] * item["unit_price"]) for item in items],
        )
    return number


def quote_rows(search: str = "", status: str | None = None) -> list[sqlite3.Row]:
    query = "SELECT * FROM quotes WHERE (client LIKE ? OR number LIKE ?)"
    params: list[Any] = [f"%{search}%", f"%{search}%"]
    if status is not None:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC"
    with connect() as conn:
        return conn.execute(query, params).fetchall()


def fetch_quote(number: str) -> tuple[sqlite3.Row | None, list[sqlite3.Row]]:
    with connect() as conn:
        quote = conn.execute("SELECT * FROM quotes WHERE number = ?", (number,)).fetchone()
        items = conn.execute("SELECT * FROM quote_items WHERE quote_id = ? ORDER BY id", (quote["id"],)).fetchall() if quote else []
    return quote, items


def update_status(number: str, status: str) -> None:
    with connect() as conn:
        conn.execute("UPDATE quotes SET status = ? WHERE number = ?", (status, number))


def go_to_create_quote() -> None:
    st.session_state.navigation = "new_quote"


def add_quote_item() -> None:
    next_id = st.session_state.get("quote_item_next_id", 3)
    st.session_state.setdefault("quote_item_ids", [1]).append(next_id)
    st.session_state.quote_item_next_id = next_id + 1


def remove_quote_item(item_id: int) -> None:
    item_ids = st.session_state.get("quote_item_ids", [1])
    if len(item_ids) > 1 and item_id in item_ids:
        item_ids.remove(item_id)


def register_pdf_font() -> str:
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"),
        Path("/Library/Fonts/Arial.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            if "QuoteKitSans" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("QuoteKitSans", str(font_path)))
            return "QuoteKitSans"
    return "Helvetica"


def make_pdf(quote: sqlite3.Row, items: list[sqlite3.Row], settings: dict[str, str], language: str = "en") -> bytes:
    font = register_pdf_font()
    stream = BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4, rightMargin=20 * mm, leftMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Brand", parent=styles["Heading1"], fontName=font, fontSize=20, leading=24, textColor=colors.HexColor(GREEN), spaceAfter=3 * mm))
    styles.add(ParagraphStyle(name="BodyEn", parent=styles["BodyText"], fontName=font, fontSize=9, leading=13, textColor=colors.HexColor(INK)))
    styles.add(ParagraphStyle(name="SmallEn", parent=styles["BodyText"], fontName=font, fontSize=8, leading=11, textColor=colors.HexColor(MUTED)))
    styles.add(ParagraphStyle(name="SectionEn", parent=styles["Heading2"], fontName=font, fontSize=15, leading=19, textColor=colors.HexColor(INK), spaceAfter=3 * mm))
    currency = quote["currency"]
    business_name = settings.get("business_name", "My Business")
    if language == "ru" and business_name == "My Business":
        business_name = tr("My Business", language)
    story = [Paragraph(escape(business_name), styles["Brand"])]
    business_lines = [settings.get("business_address", ""), settings.get("business_email", ""), settings.get("business_phone", "")]
    business_info = "<br/>".join(escape(line) for line in business_lines if line)
    if business_info:
        story.append(Paragraph(business_info, styles["SmallEn"]))
    story.extend([Spacer(1, 10 * mm), Paragraph("QUOTE" if language == "en" else "СМЕТА", styles["SectionEn"])])
    meta = [
        [Paragraph(f"<b>{tr('Quote number', language)}</b><br/>{escape(quote['number'])}", styles["BodyEn"]), Paragraph(f"<b>{tr('Date', language)}</b><br/>{escape(quote['created'])}", styles["BodyEn"]), Paragraph(f"<b>{tr('Valid until', language)}</b><br/>{escape(quote['valid_until'])}", styles["BodyEn"])],
        [Paragraph(f"<b>{tr('Client', language)}</b><br/>{escape(quote['client'])}", styles["BodyEn"]), Paragraph(escape(quote["email"] or ""), styles["BodyEn"]), Paragraph(escape(quote["phone"] or ""), styles["BodyEn"])],
    ]
    meta_table = Table(meta, colWidths=[58 * mm, 58 * mm, 54 * mm], rowHeights=[18 * mm, 18 * mm])
    meta_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F6F4")), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E1E8E3")), ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E1E8E3")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9)]))
    story.extend([meta_table, Spacer(1, 8 * mm)])
    rows = [[tr("Description", language), tr("Qty", language), tr("Unit price", language), tr("Amount", language)]]
    rows.extend([[Paragraph(escape(item["description"]), styles["BodyEn"]), f"{item['quantity']:g}", money(item["unit_price"], currency), money(item["line_total"], currency)] for item in items])
    item_table = Table(rows, colWidths=[83 * mm, 23 * mm, 31 * mm, 33 * mm], repeatRows=1)
    item_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(GREEN)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTNAME", (0, 0), (-1, -1), font), ("FONTSIZE", (0, 0), (-1, 0), 9), ("FONTSIZE", (0, 1), (-1, -1), 9), ("ALIGN", (1, 1), (-1, -1), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE4DF")), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAF8")]), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    story.extend([item_table, Spacer(1, 5 * mm)])
    totals = [[tr("Subtotal", language), money(quote["subtotal"], currency)], [f"{tr('VAT', language)} ({quote['vat_rate']:g}%)", money(quote["vat_amount"], currency)], [tr("TOTAL", language), money(quote["total"], currency)]]
    totals_table = Table(totals, colWidths=[35 * mm, 38 * mm], hAlign="RIGHT")
    totals_table.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), font), ("FONTSIZE", (0, 0), (-1, -2), 9), ("FONTSIZE", (0, -1), (-1, -1), 12), ("TEXTCOLOR", (0, -1), (-1, -1), colors.HexColor(GREEN)), ("ALIGN", (1, 0), (1, -1), "RIGHT"), ("LINEABOVE", (0, -1), (-1, -1), 1, colors.HexColor(GREEN)), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story.append(totals_table)
    if quote["notes"]:
        story.extend([Spacer(1, 8 * mm), Paragraph(tr("Notes and terms", language), styles["BodyEn"]), Spacer(1, 2 * mm), Paragraph(escape(quote["notes"]).replace("\n", "<br/>"), styles["SmallEn"])])
    story.extend([Spacer(1, 15 * mm), Paragraph(tr("Thank you for your business.", language), styles["SmallEn"])])
    doc.build(story)
    return stream.getvalue()


def inject_style() -> None:
    palette = {
        "background": "#F7F8F6",
        "surface": "#FFFFFF",
        "input": "#FFFFFF",
        "text": INK,
        "muted": MUTED,
        "border": "#AAB7AF",
        "hero_start": "#123D2E",
        "hero_end": "#1E6B50",
        "hero_text": "#D8E9DF",
        "metric_border": "#E5EAE6",
        "table_alt": "#F8FAF8",
        "table_bg": "#FFFFFF",
        "table_text": INK,
        "widget_menu": "#FFFFFF",
    }
    st.markdown(
        f"""<style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
        html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; color: {palette['text']}; }}
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{ background: {palette['background']} !important; color: {palette['text']} !important; }}
        [data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
        [data-testid="stMain"] p, [data-testid="stMain"] label,
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] {{ color: {palette['text']} !important; }}
        [data-testid="stMain"] [data-testid="stCaptionContainer"] {{ color: {palette['muted']} !important; }}
        [data-testid="stMain"] input, [data-testid="stMain"] textarea {{
            background: {palette['input']} !important; color: {palette['text']} !important;
            border: 1px solid {palette['border']} !important; border-radius: 9px !important;
        }}
        [data-testid="stMain"] input::placeholder, [data-testid="stMain"] textarea::placeholder {{ color: {palette['muted']} !important; opacity: 1 !important; }}
        [data-testid="stMain"] [data-testid="stDateInput"] > div,
        [data-testid="stMain"] [data-testid="stDateInput"] [data-baseweb="input"],
        [data-testid="stMain"] [data-testid="stNumberInput"] [data-baseweb="input"] {{ background: {palette['input']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-testid="stDateInput"] button,
        [data-testid="stMain"] [data-testid="stNumberInput"] button {{ background: {palette['input']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-baseweb="select"] > div {{
            background: {palette['input']} !important; color: {palette['text']} !important;
            border-color: {palette['border']} !important;
        }}
        [data-testid="stMain"] [data-baseweb="select"] * {{ color: {palette['text']} !important; }}
        [data-testid="stMain"] [data-baseweb="select"] button,
        [data-testid="stMain"] [data-baseweb="select"] [role="combobox"] {{ background: {palette['input']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-baseweb="select"] div {{ background-color: {palette['input']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-baseweb="select"] svg {{ color: {palette['text']} !important; fill: {palette['text']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] {{
            background: {palette['surface']} !important; border: 1px solid {palette['border']} !important;
            border-radius: 18px !important; padding: 1.25rem 1.4rem !important;
            box-shadow: 0 10px 28px rgba(20, 48, 34, .06);
        }}
        [data-testid="stMain"] [data-testid="stForm"] h2,
        [data-testid="stMain"] [data-testid="stForm"] h3,
        [data-testid="stMain"] [data-testid="stForm"] p,
        [data-testid="stMain"] [data-testid="stForm"] label,
        [data-testid="stMain"] [data-testid="stForm"] [data-testid="stWidgetLabel"] {{ color: {palette['text']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] [data-testid="stCaptionContainer"] {{ color: {palette['muted']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] input,
        [data-testid="stMain"] [data-testid="stForm"] textarea {{ background: {palette['input']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] [data-baseweb="select"] > div {{ background: {palette['input']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] [data-baseweb="select"] * {{ color: {palette['text']} !important; }}
        [data-testid="stMain"] [data-testid="stForm"] [data-testid="stDataEditor"] {{ background: {palette['surface']} !important; border: 1px solid {palette['border']}; border-radius: 12px; overflow: hidden; }}
        .st-key-quote_items_table {{ background: {palette['table_bg']} !important; border: 1px solid {palette['border']}; border-radius: 16px; padding: 1rem 1.1rem .7rem; margin: .45rem 0 .8rem; }}
        .st-key-quote_items_table div.stButton > button {{ background: {palette['surface']} !important; color: {palette['text']} !important; border: 1px solid {palette['border']} !important; }}
        .quote-table-head {{ color: {palette['table_text']}; font-size: .77rem; font-weight: 700; padding: 0 .2rem .55rem; }}
        .quote-table-empty {{ color: {palette['muted']}; font-size: .85rem; padding: .4rem 0 .75rem; }}
        [data-testid="stMain"] [role="listbox"], [data-testid="stMain"] [role="option"] {{ background: {palette['surface']} !important; color: {palette['text']} !important; }}
        /* BaseWeb select menus and their arrow areas */
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
        [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"],
        [data-testid="stSelectbox"] [data-baseweb="select"] button {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-baseweb="select"] div, [data-baseweb="select"] button {{ background-color: {palette['widget_menu']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stSelectbox"] [data-baseweb="select"] svg {{ color: {palette['text']} !important; fill: {palette['text']} !important; }}
        [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; border: 1px solid {palette['border']} !important; }}
        [data-baseweb="popover"] *, [data-baseweb="menu"] *, [role="listbox"] * {{ color: {palette['text']} !important; }}
        [data-baseweb="popover"] [role="option"], [data-baseweb="menu"] [role="option"], [role="listbox"] [role="option"] {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; }}
        [data-baseweb="popover"] [role="option"]:hover, [data-baseweb="menu"] [role="option"]:hover, [role="listbox"] [role="option"]:hover {{ background: {GREEN} !important; color: #FFFFFF !important; }}
        [data-baseweb="popover"] [aria-selected="true"], [role="listbox"] [aria-selected="true"] {{ background: {GREEN} !important; color: #FFFFFF !important; }}
        /* Date input button and calendar popover */
        [data-testid="stDateInput"] button, [data-testid="stDateInput"] [data-baseweb="input"] > div {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stDateInput"] svg {{ color: {palette['text']} !important; fill: {palette['text']} !important; }}
        [data-baseweb="calendar"], [data-baseweb="calendar"] > div {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-baseweb="calendar"] button {{ background: {palette['widget_menu']} !important; color: {palette['text']} !important; border-color: transparent !important; }}
        [data-baseweb="calendar"] button:hover {{ background: {GREEN} !important; color: #FFFFFF !important; }}
        [data-baseweb="calendar"] button[aria-selected="true"], [data-baseweb="calendar"] button[aria-pressed="true"] {{ background: {GREEN} !important; color: #FFFFFF !important; }}
        header[data-testid="stHeader"] {{ background: {palette['background']} !important; border-bottom: 1px solid {palette['border']}; }}
        [data-testid="stToolbar"] {{ background: transparent !important; }}
        [data-testid="stDecoration"] {{ background-image: linear-gradient(90deg, {GREEN}, #79C394) !important; }}
        [data-testid="stSidebar"] {{ background: linear-gradient(165deg, #123D2E 0%, #17211D 78%) !important; border-right: 1px solid #254A3A; }}
        [data-testid="stSidebar"] * {{ color: #E9EDF1 !important; }}
        [data-testid="stSidebar"] [data-testid="stMetricValue"] {{ color: white !important; }}
        h1, h2, h3 {{ font-family: 'Manrope', sans-serif !important; letter-spacing: -0.035em; }}
        h1 {{ font-size: 2.2rem !important; }}
        .eyebrow {{ color: {GREEN}; font-size: .72rem; text-transform: uppercase; letter-spacing: .14em; font-weight: 800; margin-bottom: .45rem; }}
        .hero {{ position: relative; overflow: hidden; display: grid; grid-template-columns: 1.55fr .8fr; gap: 2rem; align-items: center; background: linear-gradient(118deg, {palette['hero_start']}, {palette['hero_end']}); border: 1px solid #536879; border-radius: 24px; padding: 2.1rem 2.25rem; margin: .7rem 0 1.45rem; box-shadow: 0 18px 45px rgba(26, 39, 52, .18); }}
        .hero:after {{ content: ''; position: absolute; width: 290px; height: 290px; border-radius: 50%; border: 1px solid rgba(255,255,255,.10); right: -95px; top: -150px; box-shadow: 0 0 0 28px rgba(255,255,255,.035), 0 0 0 58px rgba(255,255,255,.025); pointer-events: none; }}
        .hero-copy, .hero-card {{ position: relative; z-index: 1; }}
        .hero .eyebrow {{ color: #B8E5C4; }}
        .hero h2 {{ color: #FFFFFF !important; margin: .25rem 0 .65rem; font-size: clamp(1.7rem, 3vw, 2.25rem); line-height: 1.13; max-width: 590px; }}
        .hero p {{ color: {palette['hero_text']} !important; margin: 0; max-width: 520px; line-height: 1.65; }}
        .hero-card {{ background: rgba(8, 31, 22, .30); border: 1px solid rgba(255,255,255,.2); border-radius: 18px; padding: 1.1rem 1.2rem; backdrop-filter: blur(8px); transform: rotate(2deg); }}
        .hero-card-label {{ font-size: .65rem; color: #B8E5C4; text-transform: uppercase; letter-spacing: .13em; font-weight: 800; }}
        .hero-card-total {{ color: #FFFFFF; font-family: 'Manrope', sans-serif; font-size: 1.8rem; font-weight: 800; letter-spacing: -.05em; margin: .35rem 0 .8rem; }}
        .hero-card-row {{ display: flex; justify-content: space-between; gap: 1rem; border-top: 1px solid rgba(255,255,255,.15); padding: .55rem 0 0; margin-top: .48rem; color: #E4EEE8; font-size: .76rem; }}
        .hero-card-row span:last-child {{ color: #FFFFFF; font-weight: 700; }}
        div[data-testid="stMetric"] {{ background: {palette['surface']}; border: 1px solid {palette['metric_border']}; border-radius: 16px; padding: 1rem 1.1rem; box-shadow: 0 5px 18px rgba(14, 35, 25, .045); transition: transform .18s ease, border-color .18s ease; }}
        div[data-testid="stMetric"]:hover {{ transform: translateY(-2px); border-color: {GREEN}; }}
        div[data-testid="stMetricLabel"] {{ color: {palette['muted']} !important; font-size: .78rem; }}
        div[data-testid="stMetricValue"] {{ color: {palette['text']} !important; font-family: 'Manrope', sans-serif; font-weight: 800; }}
        div.stButton > button {{ background: {palette['surface']}; border: 1px solid {palette['border']}; border-radius: 10px; color: {palette['text']}; font-weight: 600; }}
        div.stButton > button[kind="primary"], div.stDownloadButton > button,
        [data-testid="stButton"] button[kind="primary"], [data-testid="stFormSubmitButton"] button {{ background: {GREEN} !important; border: 0 !important; border-radius: 10px; color: #FFFFFF !important; font-weight: 700 !important; min-height: 2.8rem; box-shadow: 0 5px 14px rgba(30, 107, 80, .18); }}
        div.stButton > button:hover, div.stDownloadButton > button:hover {{ border-color: {GREEN}; filter: brightness(.96); }}
        [data-testid="stSidebar"] [role="radiogroup"] {{ gap: .35rem; margin-top: .6rem; }}
        [data-testid="stSidebar"] [role="radiogroup"] label {{ border: 1px solid transparent; border-radius: 11px; padding: .53rem .62rem; transition: background .15s ease, border-color .15s ease; }}
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background: rgba(89, 167, 121, .22); border-color: rgba(151, 210, 171, .34); box-shadow: inset 3px 0 0 #79C394; }}
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(255,255,255,.09); }}
        [data-testid="stSidebar"] [role="radiogroup"] input {{ accent-color: #8BD3A2; }}
        [data-testid="stSidebar"] [data-testid="stToggle"] {{ padding: .58rem .65rem; margin-top: 1rem; background: rgba(255,255,255,.075); border: 1px solid rgba(255,255,255,.10); border-radius: 11px; }}
        [data-testid="stDataFrame"], [data-testid="stTable"] {{ border: 1px solid {palette['border']}; border-radius: 12px; overflow: hidden; }}
        [data-testid="stTable"] table {{ background: {palette['surface']} !important; color: {palette['text']} !important; }}
        [data-testid="stTable"] th {{ background: {palette['table_bg']} !important; color: {palette['table_text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stTable"] td {{ background: {palette['surface']} !important; color: {palette['text']} !important; border-color: {palette['border']} !important; }}
        [data-testid="stAlert"] {{ background: {palette['surface']}; color: {palette['text']}; }}
        .block-container {{ padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1180px; }}
        @media (max-width: 760px) {{ .hero {{ grid-template-columns: 1fr; padding: 1.5rem; }} .hero-card {{ max-width: 330px; transform: none; }} }}
        </style>""",
        unsafe_allow_html=True,
    )


def render_dashboard(language: str) -> None:
    rows = quote_rows()
    month = date.today().strftime("%Y-%m")
    month_quotes = [row for row in rows if row["created"].startswith(month)]
    accepted = [row for row in rows if row["status"] == "Accepted"]
    st.markdown(f'<div class="eyebrow">{tr("YOUR WORKSPACE", language)}</div><h1>{tr("Your quotes, organised", language)}</h1>', unsafe_allow_html=True)
    st.markdown(f'''<div class="hero">
      <div class="hero-copy"><div class="eyebrow">{tr("QUOTEKIT · BUILT FOR SMALL BUSINESSES", language)}</div>
      <h2>{tr("Spend less time quoting. More time doing great work.", language)}</h2>
      <p>{tr("Create clear estimates, send a polished PDF, and keep every client proposal moving forward.", language)}</p></div>
      <div class="hero-card"><div class="hero-card-label">{tr("A clearer way to close", language)}</div>
      <div class="hero-card-total">€2,450.00</div>
      <div class="hero-card-row"><span>{tr("Design & planning", language)}</span><span>€1,500</span></div>
      <div class="hero-card-row"><span>{tr("Materials", language)}</span><span>€950</span></div>
      <div class="hero-card-row"><span>{tr("Ready to send", language)}</span><span>↗</span></div></div>
    </div>''', unsafe_allow_html=True)
    st.button(f"＋  {tr('Create quote', language)}", type="primary", key="dashboard_create_quote", on_click=go_to_create_quote)
    cols = st.columns(3)
    cols[0].metric(tr("Total quotes", language), len(rows))
    cols[1].metric(tr("Created this month", language), len(month_quotes))
    accepted_currencies = sorted({row["currency"] for row in accepted})
    accepted_help = tr("Accepted quote totals: ", language) + ", ".join(f"{currency} {sum(row['total'] for row in accepted if row['currency'] == currency):,.2f}" for currency in accepted_currencies) if accepted else tr("No accepted quotes yet.", language)
    cols[2].metric(tr("Accepted quotes", language), len(accepted), help=accepted_help)
    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader(tr("Recent quotes", language))
        if rows:
            frame = pd.DataFrame([{tr("Quote #", language): r["number"], tr("Client", language): r["client"], tr("Date", language): r["created"], tr("Status", language): tr(r["status"], language), tr("Total", language): money(r["total"], r["currency"])} for r in rows[:6]])
            st.table(frame)
        else:
            st.info(tr("Nothing here yet. Create your first quote to get started.", language))
    with right:
        st.subheader(tr("Quick start", language))
        st.markdown(tr("**1.** Add a client and line items\n\n**2.** Review the totals and validity date\n\n**3.** Download the PDF and send it to your client", language))
        st.caption(tr("Your data is stored locally in this project.", language))


def render_new_quote(language: str) -> None:
    st.markdown(f'<div class="eyebrow">{tr("New document", language)}</div><h1>{tr("Create a quote", language)}</h1>', unsafe_allow_html=True)
    st.caption(tr("Enter your client's details and add services or materials. The total updates automatically.", language))
    a, b, c = st.columns(3)
    client = a.text_input(tr("Name or company *", language), placeholder=tr("e.g. Greenleaf Studio", language), key="quote_client")
    email = b.text_input(tr("Email", language), placeholder="client@example.com", key="quote_email")
    phone = c.text_input(tr("Phone", language), placeholder="+353 ...", key="quote_phone")
    d, e, f = st.columns([1.15, 1, 1])
    valid_until = d.date_input(tr("Valid until", language), value=date.today() + timedelta(days=14), min_value=date.today(), format="DD/MM/YYYY", key="quote_valid_until")
    vat_rate = e.number_input(tr("VAT, %", language), min_value=0.0, max_value=30.0, value=0.0, step=0.5, key="quote_vat_rate")
    currency_labels = {"EUR": "EUR — евро", "USD": "USD — доллар США", "GBP": "GBP — британский фунт", "CAD": "CAD — канадский доллар", "AUD": "AUD — австралийский доллар", "NZD": "NZD — новозеландский доллар", "CHF": "CHF — швейцарский франк", "JPY": "JPY — японская иена"}
    currency = f.selectbox(tr("Currency", language), list(CURRENCIES), format_func=lambda code: CURRENCIES[code] if language == "en" else currency_labels[code], key="quote_currency", help=tr("Currency is saved with this quote. No exchange-rate conversion is applied.", language))
    currency_symbol = CURRENCY_SYMBOLS[currency].strip()

    st.subheader(tr("Services and materials", language))
    item_ids = st.session_state.setdefault("quote_item_ids", [1])
    if item_ids == [1, 2] and not st.session_state.get("quote_item_description_1") and not st.session_state.get("quote_item_description_2"):
        item_ids[:] = [1]
        st.session_state["quote_item_description_1"] = "Professional service"
    st.session_state.setdefault("quote_item_next_id", max(item_ids, default=0) + 1)
    descriptions: dict[int, str] = {}
    quantities: dict[int, float] = {}
    prices: dict[int, float] = {}
    with st.container(key="quote_items_table"):
        header = st.columns([4.2, 1.25, 1.65, .55])
        for column, label in zip(header, [tr("Description", language), tr("Quantity", language), f"{tr('Unit price', language)} ({currency_symbol})", ""]):
            column.markdown(f'<div class="quote-table-head">{label}</div>', unsafe_allow_html=True)
        for item_id in list(item_ids):
            description_col, quantity_col, price_col, remove_col = st.columns([4.2, 1.25, 1.65, .55], vertical_alignment="center")
            default_description = tr("Professional service", language) if item_id == 1 else ""
            descriptions[item_id] = description_col.text_input(tr("Description", language), value=default_description, placeholder=tr("e.g. Professional service", language), label_visibility="collapsed", key=f"quote_item_description_{item_id}")
            quantities[item_id] = quantity_col.number_input(tr("Quantity", language), min_value=0.0, value=1.0, step=1.0, format="%.2f", label_visibility="collapsed", key=f"quote_item_quantity_{item_id}")
            prices[item_id] = price_col.number_input(f"{tr('Unit price', language)} ({currency_symbol})", min_value=0.0, value=0.0, step=5.0, format="%.0f" if currency == "JPY" else "%.2f", label_visibility="collapsed", key=f"quote_item_price_v2_{item_id}")
            remove_col.button("×", key=f"remove_quote_item_{item_id}", help=tr("Remove this line", language), on_click=remove_quote_item, args=(item_id,), disabled=len(item_ids) <= 1)
        add_col, note_col = st.columns([1, 3])
        add_col.button(tr("＋ Add line item", language), key="add_quote_item", on_click=add_quote_item)
        note_col.markdown(f'<div class="quote-table-empty">{tr("Prices are shown in the selected quote currency.", language)}</div>', unsafe_allow_html=True)

    clean_items = []
    for item_id in item_ids:
        description = descriptions.get(item_id, "").strip()
        quantity = quantities.get(item_id, 0)
        unit_price = prices.get(item_id, 0)
        if description and quantity > 0:
            clean_items.append({"description": description, "quantity": quantity, "unit_price": unit_price})

    subtotal = sum(item["quantity"] * item["unit_price"] for item in clean_items)
    tax = subtotal * vat_rate / 100
    total = subtotal + tax
    st.markdown(f"**{tr('Subtotal', language)}:** {money(subtotal, currency)}　 ·　 **{tr('VAT', language)}:** {money(tax, currency)}　 ·　 **{tr('Total', language)}:** {money(total, currency)}")
    notes = st.text_area(tr("Notes and terms", language), placeholder=tr("e.g. 50% deposit, estimated delivery within 5 business days.", language), height=90, key="quote_notes")
    submitted = st.button(tr("Save quote", language), type="primary", use_container_width=True, key="save_quote")
    if submitted:
        if not client.strip():
            st.error(tr("Enter a client or company name.", language))
        elif not clean_items:
            st.error(tr("Add at least one line item with a description and quantity greater than zero.", language))
        else:
            number = create_quote(client, email, phone, valid_until, vat_rate, currency, notes, clean_items)
            st.success(f"{tr('Quote', language)} {number} {tr('saved.', language)}")
            st.session_state.last_created_quote = number
    if st.session_state.get("last_created_quote"):
        number = st.session_state.last_created_quote
        quote, items = fetch_quote(number)
        if quote:
            st.download_button(tr("Download PDF", language), make_pdf(quote, items, get_settings(), language), file_name=f"{number}.pdf", mime="application/pdf")


def render_quotes(language: str) -> None:
    st.markdown(f'<div class="eyebrow">{tr("History and status", language)}</div><h1>{tr("All quotes", language)}</h1>', unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    search = c1.text_input(tr("Search", language), placeholder=tr("Quote number or client name", language), label_visibility="collapsed")
    status_labels = STATUS_LABELS[language]
    status_label = c2.selectbox(tr("Status", language), [tr("All statuses", language), *status_labels], label_visibility="collapsed")
    status = None if status_label == tr("All statuses", language) else STATUSES[status_labels.index(status_label)]
    rows = quote_rows(search, status)
    if not rows:
        st.info(tr("No matching quotes found.", language))
        return
    selected_number = st.selectbox(tr("Select a quote", language), [row["number"] for row in rows], format_func=lambda n: next(f"{n} · {next(r['client'] for r in rows if r['number'] == n)}" for _ in [0]))
    quote, items = fetch_quote(selected_number)
    if not quote:
        return
    st.divider()
    left, right = st.columns([1.5, 1])
    with left:
        st.subheader(f"{quote['number']} · {quote['client']}")
        st.caption(tr("Created {created} · valid until {valid_until}", language).format(created=quote["created"], valid_until=quote["valid_until"]))
        st.table(pd.DataFrame([{tr("Description", language): item["description"], tr("Quantity", language): item["quantity"], tr("Unit price", language): money(item["unit_price"], quote["currency"]), tr("Amount", language): money(item["line_total"], quote["currency"])} for item in items]))
        if quote["notes"]:
            st.markdown(f"**{tr('Notes', language)}**")
            st.write(quote["notes"])
    with right:
        st.metric(tr("Total", language), money(quote["total"], quote["currency"]))
        new_status = st.selectbox(tr("Quote status", language), STATUSES, format_func=lambda value: tr(value, language), index=STATUSES.index(quote["status"]), key=f"status_{quote['number']}")
        if new_status != quote["status"]:
            update_status(quote["number"], new_status)
            st.rerun()
        pdf = make_pdf(quote, items, get_settings(), language)
        st.download_button(tr("Download PDF", language), pdf, file_name=f"{quote['number']}.pdf", mime="application/pdf", use_container_width=True)


def render_settings(language: str) -> None:
    st.markdown(f'<div class="eyebrow">{tr("PDF settings", language)}</div><h1>{tr("Business details", language)}</h1>', unsafe_allow_html=True)
    st.caption(tr("These details appear at the top of every quote PDF.", language))
    current = get_settings()
    default_business_name = current.get("business_name", "")
    if language == "ru" and default_business_name == "My Business":
        default_business_name = tr("My Business", language)
    with st.form("settings_form"):
        business_name = st.text_input(tr("Business name", language), value=default_business_name)
        business_email = st.text_input(tr("Email", language), value=current.get("business_email", ""))
        business_phone = st.text_input(tr("Phone", language), value=current.get("business_phone", ""))
        business_address = st.text_area(tr("Address", language), value=current.get("business_address", ""), height=85)
        submitted = st.form_submit_button(tr("Save details", language), type="primary")
    if submitted:
        save_settings({"business_name": business_name, "business_email": business_email, "business_phone": business_phone, "business_address": business_address})
        st.success(tr("Business details saved.", language))


def main() -> None:
    language = "ru" if st.session_state.get("language_choice", "English") == "Russian" else "en"
    st.set_page_config(page_title=tr("QuoteKit — Business Quotes", language), page_icon="🧾", layout="wide", initial_sidebar_state="expanded")
    init_db()
    inject_style()
    with st.sidebar:
        st.markdown("<div style='font-family:Manrope,sans-serif;font-size:1.45rem;font-weight:800;letter-spacing:-.05em'>◈ QuoteKit</div>", unsafe_allow_html=True)
        st.caption(tr("Clear quotes. Confident decisions.", language))
        language_choice = st.selectbox(tr("Language", language), ["English", "Russian"], format_func=lambda value: tr(value, language), key="language_choice")
        language = "ru" if language_choice == "Russian" else "en"
        st.write("")
        pages = ["dashboard", "new_quote", "quotes", "settings"]
        page_names = {"dashboard": "Dashboard", "new_quote": "Create quote", "quotes": "All quotes", "settings": "Business details"}
        if st.session_state.get("navigation") not in pages:
            st.session_state.navigation = "dashboard"
        page = st.radio("Navigation", pages, format_func=lambda page_id: tr(page_names[page_id], language), label_visibility="collapsed", key="navigation")
        st.markdown("---")
        st.caption(tr("A simple quoting tool for small service businesses", language))
    if page == "dashboard":
        render_dashboard(language)
    elif page == "new_quote":
        render_new_quote(language)
    elif page == "quotes":
        render_quotes(language)
    else:
        render_settings(language)


if __name__ == "__main__":
    main()
