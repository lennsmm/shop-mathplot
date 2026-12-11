
"""Проверки разбора CSV и расчётов без запуска интерфейса."""

import unittest

from calculations import calculate_products, calculate_totals
from data import read_demo_csv, read_sales_csv


class DataTests(unittest.TestCase):
    def test_demo_file_has_six_rows(self) -> None:
        rows = read_sales_csv(read_demo_csv())
        self.assertEqual(len(rows), 6)

    def test_empty_file_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Загружен пустой файл"):
            read_sales_csv("")

    def test_wrong_columns_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Неверные столбцы"):
            read_sales_csv("product_name,price\nХлеб,20\n")

    def test_non_integer_has_line_and_column(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Хлеб,много,0,0,80,45\n"
        )
        with self.assertRaisesRegex(ValueError, "Строка 2.*sold.*целое число"):
            read_sales_csv(text)

    def test_negative_price_is_rejected(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Хлеб,2,0,0,-80,45\n"
        )
        with self.assertRaisesRegex(ValueError, "sale_price.*отрицательным"):
            read_sales_csv(text)

    def test_returns_cannot_exceed_sales(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Хлеб,2,3,1,80,45\n"
        )
        with self.assertRaisesRegex(
            ValueError,
            "не может быть возвращено товаров больше"
        ):
            read_sales_csv(text)

    def test_resellable_cannot_exceed_all_returns(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Хлеб,3,1,2,80,45\n"
        )
        with self.assertRaisesRegex(
            ValueError,
            "не может быть товаров для перепродажи больше"
        ):
            read_sales_csv(text)


class CalculationTests(unittest.TestCase):
    def test_demo_totals_match_independent_manual_result(self) -> None:
        rows = read_sales_csv(read_demo_csv())
        products = calculate_products(rows)
        totals = calculate_totals(products)
        self.assertEqual(
            totals,
            {
                "revenue": 21470,
                "costs": 16235,
                "profit": 5235,
                "margin_percent": 24.38,
            },
        )

    def test_repeated_products_are_grouped_and_negative_profit_is_kept(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Шоколад,2,1,0,50,40\n"
            "Шоколад,1,0,0,50,40\n"
        )
        products = calculate_products(read_sales_csv(text))
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["revenue"], 100)
        self.assertEqual(products[0]["costs"], 120)
        self.assertEqual(products[0]["profit"], -20)
        self.assertEqual(products[0]["margin_percent"], -20.0)

    def test_full_return_has_zero_revenue_and_resellable_cost(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Чай,2,2,2,100,60\n"
        )
        products = calculate_products(read_sales_csv(text))
        self.assertEqual(products[0]["revenue"], 0)
        self.assertEqual(products[0]["costs"], 0)
        self.assertEqual(products[0]["profit"], 0)
        self.assertIsNone(products[0]["margin_percent"])

    def test_full_non_resellable_return_is_a_loss(self) -> None:
        text = (
            "product_name,sold,returned,resellable,"
            "sale_price,purchase_price\n"
            "Чай,2,2,0,100,60\n"
        )
        products = calculate_products(read_sales_csv(text))
        self.assertEqual(products[0]["revenue"], 0)
        self.assertEqual(products[0]["costs"], 120)
        self.assertEqual(products[0]["profit"], -120)
        self.assertIsNone(products[0]["margin_percent"])


if __name__ == "__main__":
    unittest.main()
