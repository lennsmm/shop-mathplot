import tkinter
import tkinter.filedialog
import tkinter.font
import tkinter.messagebox
import tkinter.ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MaxNLocator

from calculations import calculate_products, calculate_totals, plot_profit
from data import read_demo_csv, read_sales_csv


BACKGROUND = '#f3f6fa'
WHITE = '#ffffff'
INK = '#172b46'
MUTED = '#50657e'
BLUE = '#2761bc'
FONT_FAMILY = 'Helvetica Neue'
FONT = (FONT_FAMILY, 13)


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
        else:
            s += f'{i}'
    s = s[::-1]
    s = s + ' руб.'
    return s

def percent_text(value):
    if value is None:
        return '—'
    return f'{value:.2f}%'

def show_report(csv_text):
    products = calculate_products(read_sales_csv(csv_text))
    totals = calculate_totals(products)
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
    best_label.config(text=f"Максимальная прибыль: {best_name} ({money_text(best['profit'])})")
    worst_label.config(text=f"Минимальная прибыль: {worst_name} ({money_text(worst['profit'])})")

    table.delete(*table.get_children())
    widths = column_widths.copy()
    for index, product in enumerate(products):
        if index % 2 == 0:
            stripe = 'even'
        else:
            stripe = 'odd'
        values = (
            ' '.join(product['product'].split()),
            money_text(product['revenue']),
            money_text(product['costs']),
            money_text(product['written_off']),
            money_text(product['profit']),
            percent_text(product['margin_percent']),
        )
        table.insert('', 'end', tags=(stripe,), values=values)
        for column, value in zip(columns, values):
            widths[column] = max(widths[column], table_font.measure(value) + 32)
    for column, width in widths.items():
        table.column(column, width=width, minwidth=width)

    for widget in chart_area.winfo_children():
        widget.destroy()

    chart_products = products
    if len(products) > 12:
        chart_products = products[:6] + products[-6:]
        tkinter.ttk.Label(chart_area, style='Note.TLabel', text='Показаны 6 первых и 6 последних товаров по прибыли.').pack()
    tkinter.ttk.Label(chart_area, style='Note.TLabel', text='Прибыль указана до аренды, зарплат, налогов и других общих расходов.').pack()

    figure = plot_profit(chart_products)
    figure.set_layout_engine('constrained')
    figure.set_facecolor(WHITE)
    axes = figure.axes[0]
    axes.spines[:].set_visible(False)
    axes.tick_params(axis='both', length=0, colors=MUTED, labelsize=10)
    names = [' '.join(product['product'].split()) for product in chart_products]
    axes.set_yticks(range(len(names)), labels=names)
    axes.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    axes.xaxis.set_major_formatter(lambda value, _: f'{value:,.0f}'.replace(',', ' '))
    axes.xaxis.label.set_color(INK)
    axes.set_axisbelow(True)
    axes.grid(axis='x', color='#e3eaf3')
    axes.lines[0].set_color('#9aacc2')
    for bar in axes.patches:
        if bar.get_width() >= 0:
            bar.set_facecolor(BLUE)
        else:
            bar.set_facecolor('#bd4f5c')
    canvas = FigureCanvasTkAgg(figure, master=chart_area)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)


def open_demo():
    try:
        show_report(read_demo_csv())
    except (OSError, UnicodeDecodeError):
        tkinter.messagebox.showerror('Ошибка', 'Не удалось открыть демо. Проверьте папку data.')
    except ValueError as error:
        tkinter.messagebox.showerror('Ошибка в демо', str(error))


def open_csv():
    path = tkinter.filedialog.askopenfilename(title='Выберите CSV', filetypes=[('Файлы CSV', '*.csv')])
    if not path:
        return

    try:
        with open(path, encoding='utf-8-sig', newline='') as file:
            show_report(file.read())
    except UnicodeDecodeError:
        tkinter.messagebox.showerror('Ошибка', 'Сохраните CSV в кодировке UTF-8 и откройте снова.')
    except OSError:
        tkinter.messagebox.showerror('Ошибка', 'Не удалось открыть выбранный файл.')
    except ValueError as error:
        tkinter.messagebox.showerror('Ошибка в CSV', str(error))


window = tkinter.Tk()
window.title('Продажи магазина')
window_width = min(1120, window.winfo_screenwidth() - 48)
window_height = min(740, window.winfo_screenheight() - 96)
window.geometry(f'{window_width}x{window_height}')
window.minsize(760, 520)
window.configure(background=BACKGROUND)

style = tkinter.ttk.Style(window)
# Aqua использует стандартные скруглённые кнопки macOS.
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
style.configure('Treeview', font=table_font, rowheight=34)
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
metric_titles = {
    'revenue': 'Выручка после возвратов',
    'costs': 'Себестоимость',
    'profit': 'Прибыль',
    'margin_percent': 'Маржинальность',
}
metric_values = {}
for position, (key, title) in enumerate(metric_titles.items()):
    metrics.columnconfigure(position, weight=1, uniform='metrics')
    card = tkinter.ttk.Frame(metrics, style='Card.TFrame', padding=(14, 11))
    if position == len(metric_titles) - 1:
        gap = 0
    else:
        gap = 8
    card.grid(row=0, column=position, sticky='nsew', padx=(0, gap))
    title_label = tkinter.ttk.Label(card, text=title, style='Card.TLabel')
    title_label.pack(fill='x')
    if key == 'profit':
        value_style = 'Profit.TLabel'
    else:
        value_style = 'Value.TLabel'
    value_label = tkinter.ttk.Label(card, style=value_style)
    value_label.pack(fill='x', pady=(4, 0))
    for label in (title_label, value_label):
        label.bind('<Configure>', lambda event: event.widget.configure(wraplength=event.width))
    metric_values[key] = value_label

best_label = tkinter.ttk.Label(content, style='Detail.TLabel')
best_label.pack(fill='x')
worst_label = tkinter.ttk.Label(content, style='Detail.TLabel')
worst_label.pack(fill='x', pady=(0, 14))
for label in (best_label, worst_label):
    label.bind('<Configure>', lambda event: event.widget.configure(wraplength=event.width))

tabs = tkinter.ttk.Notebook(content)
tabs.pack(fill='both', expand=True)
table_area = tkinter.ttk.Frame(tabs)
chart_area = tkinter.ttk.Frame(tabs, style='Card.TFrame', padding=12)
tabs.add(table_area, text='Показатели по товарам')
tabs.add(chart_area, text='График прибыли')

columns = ('Товар', 'Выручка', 'Себестоимость', 'Списанные возвраты', 'Прибыль до общих расходов', 'Маржинальность')
table = tkinter.ttk.Treeview(table_area, columns=columns, show='headings')
table.tag_configure('even', background=WHITE, foreground=INK)
table.tag_configure('odd', background=BACKGROUND, foreground=INK)
column_widths = {}
for column in columns:
    width = max(105, heading_font.measure(column) + 36)
    column_widths[column] = width
    if column == 'Товар':
        alignment = 'w'
    else:
        alignment = 'e'
    table.heading(column, text=column, anchor=alignment)
    table.column(column, width=width, minwidth=width, anchor=alignment)

vertical_scroll = tkinter.ttk.Scrollbar(table_area, orient='vertical', command=table.yview)
horizontal_scroll = tkinter.ttk.Scrollbar(table_area, orient='horizontal', command=table.xview)
table.configure(yscrollcommand=vertical_scroll.set, xscrollcommand=horizontal_scroll.set)
table_area.columnconfigure(0, weight=1)
table_area.rowconfigure(0, weight=1)
table.grid(row=0, column=0, sticky='nsew')
vertical_scroll.grid(row=0, column=1, sticky='ns')
horizontal_scroll.grid(row=1, column=0, sticky='ew')

open_demo()
window.mainloop()
