from matplotlib.figure import Figure

def product_sort_key(product: dict) -> tuple:
    return -product["profit"], product["product_name"]


# список словарей с метриками для каждого товара
def calculate_products(rows: list[dict]) -> list[dict]:
    all_products = {}
    for row in rows:
        name = row["product_name"]
        sold = int(row["sold"])
        returned = int(row["returned"])
        resellable = int(row["resellable"])
        sale_price = int(row["sale_price"])
        purchase_price = int(row["purchase_price"])

        revenue = (sold - returned) * sale_price
        costs = (sold - resellable) * purchase_price
        written_off = (returned - resellable) * purchase_price

        if name not in all_products:
            all_products[name] = {"product_name": name, "revenue": 0, "costs": 0, "written_off": 0,}

        product = all_products[name]
        product["revenue"] += revenue
        product["costs"] += costs
        product["written_off"] += written_off

    result = list(all_products.values())
    for product in result:
        revenue = product["revenue"]
        profit = revenue - product["costs"]
        product["profit"] = profit
        if revenue == 0:
            product["margin_percent"] = None
        else:
            product["margin_percent"] = round(profit / revenue * 100, 2)
    result.sort(key=product_sort_key)
    return result


# считаем метрики для всех товаров в сумме
def calculate_totals(products: list[dict]) -> dict:
    revenue = 0
    costs = 0
    profit = 0
    margin = None
    for product in products:
        revenue += product["revenue"]
        costs += product["costs"]
        profit += product["profit"]
    if revenue > 0:
        margin = round(profit / revenue * 100, 2)
    return {"revenue": revenue, "costs": costs, "profit": profit, "margin_percent": margin}


def profit_lines(products: list[dict]) -> Figure:
    names = []
    profits = []
    for product in products:
        names.append(product["product_name"])
        profits.append(product["profit"])

    fig = Figure()
    ax = fig.subplots()
    #horizontal bar,  товар и прибыль по нему становятся горизонтальной полосой
    ax.barh(names, profits)
    # переворот направления вертикальной оси
    ax.invert_yaxis()
    # линия нулевой прибыли
    ax.axvline(0, color="red")
    # подпись оси х
    ax.set_xlabel("Прибыль")
    return fig

def profit_from_periods(profits: list[int]) -> Figure:
    periods = range(1, len(profits) + 1)
    fig = Figure()
    ax = fig.subplots()
    # создается сетка
    ax.grid(axis="y", color="lightgrey")
    ax.axhline(0, color="gray")
    # строится линия прибыли, отрезками соединяютс координаты точек (период, прибыль)
    ax.plot(periods, profits, marker="o", color="blue")
    # отметки на оси Ох
    ax.set_xticks(periods)
    ax.set_xlabel("Период")
    ax.set_ylabel("Прибыль")
    # подписываем каждую точку
    for period, profit in enumerate(profits, start=1):
        if profit < 0:
            color = "red"
            # текст смещается относит точки (типографич пункты)
            move = -16
        else:
            color = "green"
            move = 8
        #подпись суммы около точки
        ax.annotate(str(profit), (period, profit), xytext=(0, move), textcoords="offset points", ha="center", color=color)
    return fig
