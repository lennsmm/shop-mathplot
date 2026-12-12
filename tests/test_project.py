"""Проверки разбора CSV и расчётов без запуска интерфейса."""


from calculations import calculate_products, calculate_totals, product_sort_key


from app import money_text, percent_text
from tests.test_boundaries import assert_csv_error
from data import read_demo_csv, read_sales_csv


def test_demo_file_has_six_rows() -> None:
    rows = read_sales_csv(read_demo_csv())
    assert len(rows) == 6


def test_empty_file_is_rejected() -> None:
    assert_csv_error('', 'Загружен пустой файл')


def test_wrong_columns_are_rejected() -> None:
    assert_csv_error('product_name,price\nХлеб,20\n', 'Неверные столбцы')


def test_non_integer_has_line_and_column() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Хлеб,много,0,0,80,45\n"
    )
    assert_csv_error(text, 'Строка 2.*sold.*целое число')


def test_negative_price_is_rejected() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Хлеб,2,0,0,-80,45\n"
    )
    assert_csv_error(text, 'sale_price.*отрицательным')


def test_returns_cannot_exceed_sales() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Хлеб,2,3,1,80,45\n"
    )
    assert_csv_error(text, 'не может быть возвращено товаров больше')


def test_resellable_cannot_exceed_all_returns() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Хлеб,3,1,2,80,45\n"
    )
    assert_csv_error(text, 'не может быть товаров для перепродажи больше')


def test_demo_totals_match_independent_manual_result() -> None:
    rows = read_sales_csv(read_demo_csv())
    products = calculate_products(rows)
    totals = calculate_totals(products)
    assert totals == {'revenue': 21470, 'costs': 16235, 'profit': 5235, 'margin_percent': 24.38}


def test_repeated_products_are_grouped_and_negative_profit_is_kept() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Шоколад,2,1,0,50,40\n"
        "Шоколад,1,0,0,50,40\n"
    )
    products = calculate_products(read_sales_csv(text))
    assert len(products) == 1
    assert products[0]['revenue'] == 100
    assert products[0]['costs'] == 120
    assert products[0]['profit'] == -20
    assert products[0]['margin_percent'] == -20.0


def test_full_return_has_zero_revenue_and_resellable_cost() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Чай,2,2,2,100,60\n"
    )
    products = calculate_products(read_sales_csv(text))
    assert products[0]['revenue'] == 0
    assert products[0]['costs'] == 0
    assert products[0]['profit'] == 0
    assert products[0]['margin_percent'] is None


def test_full_non_resellable_return_is_a_loss() -> None:
    text = (
        "product_name,sold,returned,resellable,"
        "sale_price,purchase_price\n"
        "Чай,2,2,0,100,60\n"
    )
    products = calculate_products(read_sales_csv(text))
    assert products[0]['revenue'] == 0
    assert products[0]['costs'] == 120
    assert products[0]['profit'] == -120
    assert products[0]['margin_percent'] is None


def test_calculation_examples():
    assert(product_sort_key({"product_name": "Чай", "profit": 170, "revenue": 700})) == (-170, "Чай")
    example_1 = [{"product_name": "Чай", "sold": "10", "returned": "2", "resellable": "1", "sale_price": "100", "purchase_price": "60"},
               {"product_name": "Хлеб", "sold": "2", "returned": "2", "resellable": "0", "sale_price": "100", "purchase_price": "60"}]
    assert(calculate_products(example_1)) == [{"product_name": "Чай", "revenue": 800, "costs": 540, "written_off": 60, "profit": 260, "margin_percent": 32.5},
                                            {"product_name": "Хлеб", "revenue": 0, "costs": 120, "written_off": 120, "profit": -120, "margin_percent": None}]
    example_2=calculate_products(example_1)
    assert(calculate_totals(example_2)) == {"revenue": 800, "costs": 660, "profit": 140, "margin_percent": 17.5}


def test_display_examples():
    assert money_text(12) == '12 руб.'
    assert money_text(1250000) == '1 250 000 руб.'
    assert percent_text(12.5) == '12.50%'
    assert percent_text(-3.25) == '-3.25%'
    assert percent_text(None) == '—'


if __name__ == "__main__":
    test_demo_file_has_six_rows()
    test_empty_file_is_rejected()
    test_wrong_columns_are_rejected()
    test_non_integer_has_line_and_column()
    test_negative_price_is_rejected()
    test_returns_cannot_exceed_sales()
    test_resellable_cannot_exceed_all_returns()
    test_demo_totals_match_independent_manual_result()
    test_repeated_products_are_grouped_and_negative_profit_is_kept()
    test_full_return_has_zero_revenue_and_resellable_cost()
    test_full_non_resellable_return_is_a_loss()
    test_calculation_examples()
    test_display_examples()
    print("Все проверки пройдены.")
