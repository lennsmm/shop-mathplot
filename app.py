import tkinter
import tkinter.filedialog
import tkinter.font
import tkinter.messagebox
import tkinter.ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MaxNLocator

from calculations import calculate_products, calculate_totals, profit_lines, profit_from_periods
from data import read_demo_csv, read_sales_csv


BACKGROUND = '#f3f6fa'
WHITE = '#ffffff'
INK = '#172b46'
MUTED = '#50657e'
BLUE = '#2761bc'
FONT_FAMILY = 'Helvetica Neue'
FONT = (FONT_FAMILY, 13)


profits = []



'''Задаем все функции'''


#для рублей
def money_text(amount):
    return f'{amount:,}'.replace(',',' ') + ' руб.'
'''
def money_text(amount):
    l = []
    c = 0
    s = ''
    while amount > 0:
        l.append(amount % 10)
        amount //= 10
    for i in l:
        c += 1
        if c == 3:
            s += f'{i} '
            c = 0
        else:
            s += f'{i}'
    s = s[::-1]
    s = s + ' руб.'
    return s
'''

#для процентов
def percent_text(value):
    if value is None:
        return '—'
    return f'{value:.2f}%'


def show_report(csv_text):
    products = calculate_products(read_sales_csv(csv_text))
    totals = calculate_totals(products)
    #пишем текст цифры
    for key, label in metric_values.items():
        value = totals[key]
        if key == 'margin_percent':
            text = percent_text(value)
        else:
            text = money_text(value)
        label.config(text=text)

    best = products[0]
    worst = products[-1]
    best_name = ' '.join(best['product'].split())
    worst_name = ' '.join(worst['product'].split())
    best_label.config(text=f'Максимальная прибыль: {best_name} ({money_text(best['profit'])})')
    worst_label.config(text=f'Минимальная прибыль: {worst_name} ({money_text(worst['profit'])})')

    #заполнение таблицы
    table.delete(*table.get_children())
    #словарь с названием и шириной столбца
    widths = column_widths.copy()
    for index, product in enumerate(products):
        if index % 2 == 0:
            stripe = 'chet'
        else:
            stripe = 'nech'
        #что пишем в таблицу
        values = (' '.join(product['product'].split()), money_text(product['revenue']), money_text(product['costs']), money_text(product['written_off']), money_text(product['profit']), percent_text(product['margin_percent']),)
        #добавляем эту строку в таблицу
        table.insert('', 'end', tags=(stripe,), values=values)
        #обьединенные столбцы и соотв им значения и меняем ширину если нужно
        for column, value in zip(columns, values):
            widths[column] = max(widths[column], table_font.measure(value) + 32)
    #изменяем столбцы в самой таблице
    for column, width in widths.items():
        table.column(column, width=width, minwidth=width)

    #чистим старый график
    for widget in chart_area.winfo_children():
        widget.destroy()

    chart_products = products
    if len(products) > 12:
        chart_products = products[:6] + products[-6:]
        tkinter.ttk.Label(chart_area, style='Note.TLabel', text='Показаны 6 первых и 6 последних товаров по прибыли.').pack()
    tkinter.ttk.Label(chart_area, style='Note.TLabel', text='Прибыль указана до аренды, зарплат, налогов и других общих расходов.').pack()

    figure = profit_lines(chart_products)
    #настраиваем расположение
    figure.set_layout_engine('constrained')
    #фон
    figure.set_facecolor(WHITE)
    axes = figure.axes[0]
    #убираем рамки
    axes.spines[:].set_visible(False)
    #деление на осях
    axes.tick_params(axis='both', length=0, colors=MUTED, labelsize=10)

    #ось y
    names = [' '.join(product['product'].split()) for product in chart_products]
    axes.set_yticks(range(len(names)), labels=names)

    #ось x
    axes.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    axes.xaxis.set_major_formatter(lambda value, _: f'{value:,.0f}'.replace(',', ' '))
    #цвет названия оси
    axes.xaxis.label.set_color(INK)

    #сетка на задний план
    axes.set_axisbelow(True)
    axes.grid(axis='x', color='#e3eaf3')
    axes.lines[0].set_color('#9aacc2')
    for bar in axes.patches:
        if bar.get_width() >= 0:
            bar.set_facecolor(BLUE)
        else:
            bar.set_facecolor('#bd4f5c')
    #показываем график в приложении
    canvas = FigureCanvasTkAgg(figure, master=chart_area)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)
    return totals['profit']


def show_periods():
    for widget in period_chart.winfo_children():
        widget.destroy()

    if not profits:
        tkinter.ttk.Label(period_chart, style='Note.TLabel', text='Откройте CSV за первый период.').pack()
        return

    figure = profit_from_periods(profits)
    canvas = FigureCanvasTkAgg(figure, master=period_chart)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)


def clear_periods():
    profits.clear()
    show_periods()


def open_demo():
    try:
        show_report(read_demo_csv())
    #проблема с открытием файла
    except (OSError, UnicodeDecodeError):
        tkinter.messagebox.showerror('Ошибка', 'Не удалось открыть демо. Проверьте папку data.')
    #проблема в файле
    except ValueError as error:
        tkinter.messagebox.showerror('Ошибка в демо', str(error))


def open_csv():
    path = tkinter.filedialog.askopenfilename(title='Выберите CSV', filetypes=[('Файлы CSV', '*.csv')])
    #чтобы не открыть файл если не выбрали его
    if not path:
        return

    try:
        with open(path, encoding='utf-8-sig', newline='') as file:
            profit = show_report(file.read())
        profits.append(profit)
        show_periods()
        #переключение между вкладками
        tabs.select(period_area)
    #если неправильная кодировка
    except UnicodeDecodeError:
        tkinter.messagebox.showerror('Ошибка', 'Сохраните CSV в кодировке UTF-8 и откройте снова.')
    #файл не открывается
    except OSError:
        tkinter.messagebox.showerror('Ошибка', 'Не удалось открыть выбранный файл.')
    except ValueError as error:
        tkinter.messagebox.showerror('Ошибка в CSV', str(error))



'''Создаем окно и интерфейс'''


if __name__ == "__main__":
    window = tkinter.Tk()
    window.title('Продажи магазина')
    window_width = min(1120, window.winfo_screenwidth() - 48)
    window_height = min(740, window.winfo_screenheight() - 96)
    window.geometry(f'{window_width}x{window_height}')
    window.minsize(760, 520)
    window.configure(background=BACKGROUND)

    style = tkinter.ttk.Style(window)
    if 'aqua' in style.theme_names():
        style.theme_use('aqua')
    style.configure('Page.TFrame', background=BACKGROUND)
    style.configure('Title.TLabel', background=BACKGROUND, foreground=INK, font=(FONT_FAMILY, 28, "bold"))
    style.configure('Detail.TLabel', background=BACKGROUND, foreground=MUTED, font=FONT)
    style.configure('Card.TFrame', background=WHITE)
    style.configure('Card.TLabel', background=WHITE, foreground=MUTED, font=FONT)
    style.configure('Value.TLabel', background=WHITE, foreground=INK, font=(FONT_FAMILY, 21, "bold"))
    style.configure('Profit.TLabel', background=WHITE, foreground=BLUE, font=(FONT_FAMILY, 21, "bold"))
    style.configure('Note.TLabel', background=WHITE, foreground=MUTED, font=FONT)
    style.configure('TButton', font=FONT, padding=(12, 7))
    style.configure('TNotebook.Tab', font=FONT, padding=(12, 7))
    heading_font = tkinter.font.Font(family=FONT_FAMILY, size=12, weight='bold')
    table_font = tkinter.font.Font(family=FONT_FAMILY, size=13)
    #задаем таблицу
    style.configure('Treeview', font=table_font, rowheight=34)
    #ее заголовки
    style.configure('Treeview.Heading', font=heading_font)

    content = tkinter.ttk.Frame(window, style='Page.TFrame', padding=(24, 20))
    content.pack(fill='both', expand=True)

    header = tkinter.ttk.Frame(content, style='Page.TFrame')
    header.pack(fill='x', pady=(0, 16))
    tkinter.ttk.Label(header, text='Продажи магазина', style='Title.TLabel').pack(side='left')
    tkinter.ttk.Button(header, text='Открыть свой CSV…', command=open_csv).pack(side='right')
    tkinter.ttk.Button(header, text='Демоданные', command=open_demo).pack(side='right', padx=(0, 8))

    metrics = tkinter.ttk.Frame(content, style='Page.TFrame')
    metrics.pack(fill='x', pady=(0, 12))
    metric_titles = {'revenue': 'Выручка после возвратов', 'costs': 'Себестоимость', 'profit': 'Прибыль', 'margin_percent': 'Маржинальность',}
    metric_values = {}
    for position, (key, title) in enumerate(metric_titles.items()):
        metrics.columnconfigure(position, weight=1, uniform='metrics')
        card = tkinter.ttk.Frame(metrics, style='Card.TFrame', padding=(14, 11))
        if position == len(metric_titles) - 1:
            gap = 0
        else:
            gap = 8
        card.grid(row=0, column=position, sticky='nsew', padx=(0, gap))  #позволяем растягиваться nsew
        title_label = tkinter.ttk.Label(card, text=title, style='Card.TLabel')
        title_label.pack(fill='x')
        if key == 'profit':
            value_style = 'Profit.TLabel'
        else:
            value_style = 'Value.TLabel'
        value_label = tkinter.ttk.Label(card, style=value_style)
        value_label.pack(fill='x', pady=(4, 0))
        #перенос текста
        def change_label(event):
            event.widget.configure(wraplength=event.width)
        for label in (title_label, value_label):
            label.bind('<Configure>', change_label)
        metric_values[key] = value_label

    #минимальная и максимальная прибыль
    best_label = tkinter.ttk.Label(content, style='Detail.TLabel')
    best_label.pack(fill='x')
    worst_label = tkinter.ttk.Label(content, style='Detail.TLabel')
    worst_label.pack(fill='x', pady=(0, 14))
    def change_label(event):
        event.widget.configure(wraplength=event.width)
    for label in (best_label, worst_label):
        label.bind('<Configure>', change_label)

    #вкладки
    tabs = tkinter.ttk.Notebook(content)
    tabs.pack(fill='both', expand=True)
    table_area = tkinter.ttk.Frame(tabs)
    #окошко для графика
    chart_area = tkinter.ttk.Frame(tabs, style='Card.TFrame', padding=12)
    tabs.add(table_area, text='Показатели по товарам')
    tabs.add(chart_area, text='График прибыли')
    #окошко для периодов
    period_area = tkinter.ttk.Frame(tabs, style='Card.TFrame', padding=12)
    tabs.add(period_area, text='Прибыль по периодам')
    tkinter.ttk.Button(period_area, text='Очистить историю', command=clear_periods).pack(side='bottom')
    tkinter.ttk.Label(period_area, style='Note.TLabel', text='Один CSV — один период. Открывайте файлы по порядку. Демоданные не учитываются.').pack()
    #место для графика периодов
    period_chart = tkinter.ttk.Frame(period_area, style='Card.TFrame')
    period_chart.pack(fill='both', expand=True)
    show_periods()

    columns = ('Товар', 'Выручка', 'Себестоимость', 'Списанные возвраты', 'Прибыль до общих расходов', 'Маржинальность')
    table = tkinter.ttk.Treeview(table_area, columns=columns, show='headings')
    table.tag_configure('chet', background=WHITE, foreground=INK)
    table.tag_configure('nech', background=BACKGROUND, foreground=INK)
    column_widths = {}
    for column in columns:
        width = max(105, heading_font.measure(column) + 36)
        column_widths[column] = width
        if column == 'Товар':
            alignment = 'w' #левый край
        else:
            alignment = 'e' #правый край
        table.heading(column, text=column, anchor=alignment)
        table.column(column, width=width, minwidth=width, anchor=alignment)

    #прокрутка таблицы
    vertical_scroll = tkinter.ttk.Scrollbar(table_area, orient='vertical', command=table.yview)
    horizontal_scroll = tkinter.ttk.Scrollbar(table_area, orient='horizontal', command=table.xview)
    #для определения ползунка
    table.configure(yscrollcommand=vertical_scroll.set, xscrollcommand=horizontal_scroll.set)
    #растяжение таблицы
    table_area.columnconfigure(0, weight=1)
    table_area.rowconfigure(0, weight=1)
    table.grid(row=0, column=0, sticky='nsew')
    #размещаем полосы прокрутки
    vertical_scroll.grid(row=0, column=1, sticky='ns')
    horizontal_scroll.grid(row=1, column=0, sticky='ew')

    open_demo()
    window.mainloop()
