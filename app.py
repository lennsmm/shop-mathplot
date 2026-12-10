import streamlit as st
from calculations import calculate_products, calculate_totals, plot_profit
from data import read_demo_csv, read_sales_csv


def money_text(amount: int) -> str:
    l = []
    c = 0
    otv = str()
    while amount > 0:
        l.append(amount % 10)
        amount //= 10
    for i in l:
        c += 1
        if c == 3:
            otv += f'{i}' + ' '
            c = 0
        else:
            otv += f'{i}'
    otv = otv[::-1]
    otv += ' руб.'
    return otv


def percent_text(value) -> str:
    if value is None:
        return '—'
    return f'{value:.2f}%'


def show_results(rows: list[dict]) -> None:
    products = calculate_products(rows)
    totals = calculate_totals(products)

    st.subheader('Итоги по магазину')
    a, b, c, d = st.columns(4)
    a.metric('Выручка после возвратов', money_text(totals['revenue_rub']))
    b.metric('Себестоимость', money_text(totals['cost_of_goods_rub']))
    c.metric('Прибыль до общих расходов', money_text(totals['profit_rub']))
    d.metric('Маржинальность', percent_text(totals['margin_percent']))

    best = products[0]
    worst = products[-1]
    st.write('Максимальная прибыль:', best['product'], money_text(best['profit_rub']))
    st.write('Минимальная прибыль:', worst['product'], money_text(worst['profit_rub']))

    st.subheader('Показатели по товарам')
    table = []
    for product in products:
        row = {
            'Товар': product['product'],
            'Выручка': money_text(product['revenue_rub']),
            'Себестоимость': money_text(product['cost_of_goods_rub']),
            'В том числе списанные возвраты': money_text(product['write_off_rub']),
            'Прибыль до общих расходов': money_text(product['profit_rub']),
            'Маржинальность': percent_text(product['margin_percent']),
        }
        table.append(row)
    st.dataframe(table, hide_index=True)

    st.subheader('Прибыль по товарам')
    if st.checkbox('Показать график прибыли', value=True):
        chart_products = products
        if len(products) > 12:
            chart_products = products[:6] + products[-6:]
            st.caption('Показаны 6 первых и 6 последних товаров по прибыли.')
        fig = plot_profit(chart_products)
        st.pyplot(fig)
        st.caption('Прибыль указана до аренды, зарплат, налогов и других общих расходов.')


st.title('Какие товары приносят магазину деньги?')
source = st.radio('Источник данных', ['Демонстрационный набор', 'Загрузить свой CSV'])
if source == 'Демонстрационный набор':
    try:
        csv_text = read_demo_csv()
    except (OSError, UnicodeDecodeError):
        st.error('Не удалось открыть демо. Распакуйте архив целиком или выберите свой CSV.')
        st.stop()
else:
    uploaded = st.file_uploader('Выберите CSV в кодировке UTF-8', type=['csv'])
    if uploaded is None:
        st.info('Загрузите файл, чтобы увидеть отчёт. Пример — data/tea.csv.')
        st.stop()
    try:
        csv_text = uploaded.getvalue().decode('utf-8-sig')
    except UnicodeDecodeError:
        st.error('Сохраните CSV в кодировке UTF-8 и загрузите снова.')
        st.stop()

try:
    rows = read_sales_csv(csv_text)
except ValueError as error:
    st.error(str(error))
    st.stop()
show_results(rows)
