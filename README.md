# QuoteKit

QuoteKit is a small business quoting app. Create estimates, save them locally in SQLite, track their status, and export polished PDFs. The interface and generated PDFs are available in English and Russian.

## Run locally

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

Choose **English** or **Русский** from the language selector in the sidebar. The app creates `quotekit.db` beside `app.py` on first launch; the database is excluded from Git.

## Features

- Create quotes with line items, quantities, unit prices, and VAT.
- Choose a currency per quote: EUR, USD, GBP, CAD, AUD, NZD, CHF, or JPY. No currency conversion is performed.
- Save quotes to SQLite, search by client or quote number, filter by status, and track outcomes.
- Export quote PDFs in the selected interface language.
- Add business name and contact details to exported PDFs.

## QuoteKit

QuoteKit — приложение для создания смет для малого бизнеса. Создавайте предложения, храните их локально в SQLite, отслеживайте статусы и выгружайте PDF. Интерфейс и PDF доступны на русском и английском языках.

### Локальный запуск

Требуется Python 3.10 или новее.

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

Выберите **English** или **Русский** в переключателе языка на боковой панели. При первом запуске приложение создаст рядом с `app.py` файл базы данных `quotekit.db`; он исключён из Git.

### Возможности

- Создание смет с позициями, количеством, ценой и НДС.
- Выбор валюты для каждой сметы: EUR, USD, GBP, CAD, AUD, NZD, CHF или JPY. Конвертация валют не выполняется.
- Сохранение в SQLite, поиск по клиенту или номеру сметы, фильтр по статусам.
- Экспорт PDF на выбранном языке интерфейса.
- Добавление названия и контактных данных компании в PDF.
