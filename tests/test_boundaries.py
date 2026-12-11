import unittest
from pathlib import Path
from calculations import calculate_products, calculate_totals
from data import CSV_COLUMNS, read_sales_csv

HEADER = ",".join(CSV_COLUMNS) + "\n"


class Boundaries(unittest.TestCase):
    def test_file_shape_and_location(self) -> None:
        for record, reason in [
            ("", "нет строк"),
            ("\n", "Строка 2.*пустая строка"),
            ("Хлеб,2,1", "Строка 2.*6 полей"),
            ("Хлеб,2,0,0,1,1,1", "Строка 2.*6 полей"),
            (",2,0,0,1,1", "Строка 2.*название"),
            ('"Чай,2,0,0,1,1', "Строка 2.*кавычки"),
            ("Чай,1000000001,0,0,1,1", "Строка 2.*максимум"),
            ('"Чай\nчёрный",2,0,0,1,1\nХлеб,два,0,0,1,1', "Строка 4.*sold"),
        ]:
            with self.subTest(record=record), self.assertRaisesRegex(ValueError, reason):
                read_sales_csv(HEADER + record)

    def test_repeated_header(self) -> None:
        with self.assertRaisesRegex(ValueError, "повторяющиеся"):
            read_sales_csv(HEADER.replace("sale_price", "product_name"))

    def test_ties_prices_and_sort(self) -> None:
        rows = read_sales_csv(HEADER + "Б,3,1,1,20,10\n А ,1,0,0,22,10\nА,1,0,0,18,10")
        products = calculate_products(rows)
        self.assertEqual([(p["product_name"], p["profit"]) for p in products], [("А", 20), ("Б", 20)])
        self.assertEqual(calculate_totals(products)["margin_percent"], 50)

    def test_valid_and_invalid_examples(self) -> None:
        folder = Path(__file__).resolve().parents[1] / "data"
        for filename, expected in [("tea.csv", (800, 540, 260, 32.5)), ("full_refund.csv", (0, 120, -120, None))]:
            rows = read_sales_csv((folder / filename).read_text(encoding="utf-8"))
            totals = calculate_totals(calculate_products(rows))
            self.assertEqual(tuple(totals.values()), expected)
        with self.assertRaisesRegex(ValueError, "Строка 3.*sold"):
            read_sales_csv((folder / "invalid_sales.csv").read_text(encoding="utf-8"))
