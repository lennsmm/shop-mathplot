import csv
from io import StringIO
from pathlib import Path
CSV_COLUMNS = [
    "product_name",
    "sold",
    "returned",
    "resellable",
    "sale_price",
    "purchase_price",
]
#проверка что все ок с заголовками при вводе 
def check_header(header: list) -> None:
    if len(header) != len(set(header)):
        raise ValueError("В заголовке CSV есть повторяющиеся столбцы.")

    for column in CSV_COLUMNS:
        if column not in header:
            raise ValueError("Неверные столбцы CSV. Не хватает столбца «" + column + "».")
    for column in header:
        if column not in CSV_COLUMNS:
            raise ValueError("Неверные столбцы CSV. Лишний столбец «" + column + "».")

#проверяем все ли норм со значениями переменных (что цены реальные, товары назвываются как надо и тд)
def check_row(row: dict, line: int) -> None:
    if row["product_name"].strip() == "":
        raise ValueError("Строка " + str(line) + ": название товара не должно быть пустым.")

    for column in CSV_COLUMNS[1:]:
        try:
            number = int(row[column])
        except ValueError:
            raise ValueError("Строка " + str(line) + ", столбец «" + column + "»: нужно целое число.")
        if number < 0:
            raise ValueError("Строка " + str(line) + ", столбец «" + column + "»: число не может быть отрицательным.")
        if number > 1000000000:
            raise ValueError("Строка " + str(line) + ", столбец «" + column + "»: максимум 1 000 000 000.")
# проверяем логику мат вычислений 
    sold = int(row["sold"])
    returned = int(row["returned"])
    resellable = int(row["resellable"])
    if returned > sold:
        raise ValueError("Строка " + str(line) + ": не может быть возвращено товаров больше, чем было продано.")
    if resellable > returned:
        raise ValueError("Строка " + str(line) + ": не может быть товаров для перепродажи больше, чем было возвращено.")


def read_sales_csv(csv_text: str) -> list[dict]:
    if csv_text.strip() == "":
        raise ValueError("Загружен пустой файл, нужно добавить данные.")

    csv_file = StringIO(csv_text, newline="") #преобразовываем для ридера, потому что он должен читать файл (но это не новый файл)
    reader = csv.reader(csv_file, strict=True)
    rows = []
    line = 1
    try:
        try:
            header = next(reader)
        except StopIteration: 
            raise ValueError("В CSV нет заголовка.")
        check_header(header)
        line = reader.line_num + 1 # чтобы отслеживать в какой строке ошибка 
        # тут все проверки связанные со значениями в строках данных 
        for values in reader:
            if len(values) == 0:
                raise ValueError("Строка " + str(line) + ": пустая строка внутри таблицы.")
            if len(values) != len(header):
                raise ValueError("Строка " + str(line) + ": ожидается " + str(len(header)) + " полей, которые разделены запятой.")
            row = {}
            for i in range(len(header)):
                column = header[i]
                row[column] = values[i].strip()

            check_row(row, line)
            #добавляем проверенную строку
            rows.append(row)
            line = reader.line_num + 1
    #для проверки неправильного ввода csv
    except csv.Error:
        raise ValueError("Строка " + str(line) + ": проверьте кавычки и разделители в CSV.")

    if not rows:
        raise ValueError("В CSV есть заголовок, но нет строк с данными.")
    return rows
def read_demo_csv() -> str:
    path = Path(__file__).parent / "data" / "demo_sales.csv" #заходит в папку проекта там в папку с данными и оттуда берет файлик 
    with path.open(encoding="utf-8-sig", newline="") as file:
        return file.read() # читает полученный файл и возвращает как текст 
