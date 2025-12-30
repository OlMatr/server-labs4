# pharmacy_app/dashboard_bokeh.py
from bokeh.plotting import figure
from bokeh.models import ColumnDataSource, HoverTool, FactorRange
from bokeh.palettes import Category10, Category20, Spectral6
from bokeh.transform import factor_cmap
import pandas as pd
import numpy as np
from decimal import Decimal
from .repositories import RepositoryFactory

class PharmacyBokehDashboard:
    def __init__(self):
        self.repo = RepositoryFactory.get_medicine_repo()
    
    # 1. Топ ліків - вертикальна стовпчикова (Bokeh)
    def create_chart1_top_medicines(self, limit=10):
        data = list(self.repo.get_top_selling_medicines(limit))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        # ФІКС: Конвертуємо Decimal у float
        df = self._convert_decimals_to_float(df)
        
        source = ColumnDataSource(df)
        medicines = df['medicine__medicine_name'].tolist()
        
        p = figure(
            x_range=medicines,
            title=f'Топ-{limit} ліків за продажами (Bokeh)',
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save",
            height=400
        )
        
        p.vbar(
            x='medicine__medicine_name', 
            top='total_sold', 
            width=0.9, 
            source=source,
            line_color='white',
            fill_color=factor_cmap(
                'medicine__medicine_name', 
                palette=Spectral6, 
                factors=medicines
            )
        )
        
        p.xgrid.grid_line_color = None
        p.y_range.start = 0
        p.xaxis.major_label_orientation = np.pi/4
        p.xaxis.axis_label = 'Ліки'
        p.yaxis.axis_label = 'Кількість проданих'
        
        # Додаємо hover
        hover = HoverTool()
        hover.tooltips = [
            ("Ліки", "@medicine__medicine_name"),
            ("Продано", "@total_sold{0,0}"),
            ("Виручка", "@total_revenue{0,0} грн")
        ]
        p.add_tools(hover)
        
        return p
    
    # 2. Продажі по категоріях - кругова/кільцева (Bokeh)
    def create_chart2_category_sales(self):
        data = list(self.repo.get_sales_by_category())
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        # ФІКС: Конвертуємо Decimal у float
        df = self._convert_decimals_to_float(df)
        
        # Обчислюємо кути
        total = df['total_amount'].sum()
        df['angle'] = df['total_amount'] / total * 2 * np.pi
        df['color'] = Category20[len(df)] if len(df) <= 20 else Category20[20]
        
        # Створюємо кумулятивну суму кутів
        df['end_angle'] = df['angle'].cumsum()
        df['start_angle'] = df['end_angle'].shift(fill_value=0)
        
        source = ColumnDataSource(df)
        
        p = figure(
            title='Продажі по категоріях (Bokeh)',
            toolbar_location=None,
            tools="hover",
            tooltips="@medicine__category: @total_amount{0,0} грн",
            x_range=(-0.5, 1.0),
            height=400
        )
        
        p.wedge(
            x=0, y=1, radius=0.4,
            start_angle='start_angle',
            end_angle='end_angle',
            line_color="white",
            fill_color='color',
            legend_field='medicine__category',
            source=source
        )
        
        p.axis.axis_label = None
        p.axis.visible = False
        p.grid.grid_line_color = None
        
        return p
    
    # 3. Місячні продажі - лінійний з областю (Bokeh)
    def create_chart3_monthly_sales(self, year=None):
        data = list(self.repo.get_monthly_sales(year))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        # ФІКС: Конвертуємо Decimal у float
        df = self._convert_decimals_to_float(df)
        
        months = ['Січ', 'Лют', 'Бер', 'Кві', 'Тра', 'Чер', 
                 'Лип', 'Сер', 'Вер', 'Жов', 'Лис', 'Гру']
        df['month_name'] = df['month'].apply(lambda x: months[x-1] if 1 <= x <= 12 else str(x))
        
        source = ColumnDataSource(df)
        
        p = figure(
            title=f'Місячні продажі (Bokeh)',
            x_range=df['month_name'].tolist(),
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save",
            height=400
        )
        
        # Лінія
        p.line(
            x='month_name', 
            y='total_amount', 
            source=source,
            line_width=3,
            color='navy',
            legend_label='Сума продажів'
        )
        
        # Кружечки
        p.circle(
            x='month_name', 
            y='total_amount', 
            source=source,
            size=10,
            color='orange',
            alpha=0.8
        )
        
        # Область під лінією
        p.varea(
            x='month_name',
            y1=float(df['total_amount'].min()),
            y2='total_amount',
            source=source,
            fill_color="navy",
            fill_alpha=0.1
        )
        
        p.xaxis.axis_label = 'Місяць'
        p.yaxis.axis_label = 'Сума, грн'
        p.legend.location = "top_left"
        
        hover = HoverTool()
        hover.tooltips = [
            ("Місяць", "@month_name"),
            ("Сума", "@total_amount{0,0} грн"),
            ("Продажів", "@total_sales")
        ]
        p.add_tools(hover)
        
        return p
    
    # 4. Активні клієнти - горизонтальна стовпчикова (Bokeh)
    def create_chart4_active_customers(self, min_orders=1):
        data = list(self.repo.get_active_customers(min_orders))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        df = df.sort_values('order_count')
        source = ColumnDataSource(df)
        
        p = figure(
            y_range=df['name'].tolist(),
            title=f'Клієнти з {min_orders}+ покупками (Bokeh)',
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save",
            height=400
        )
        
        p.hbar(
            y='name',
            right='order_count',
            height=0.8,
            source=source,
            line_color='white',
            fill_color='steelblue'
        )
        
        p.x_range.start = 0
        p.xaxis.axis_label = 'Кількість покупок'
        p.yaxis.axis_label = 'Клієнт'
        
        hover = HoverTool()
        hover.tooltips = [
            ("Клієнт", "@name"),
            ("Покупок", "@order_count"),
            ("Телефон", "@phone")
        ]
        p.add_tools(hover)
        
        return p
    
    # 5. Постачальники - групування стовпчиків (Bokeh)
    def create_chart5_suppliers(self, min_deliveries=1):
        data = list(self.repo.get_suppliers_with_min_deliveries(min_deliveries))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        source = ColumnDataSource(df)
        
        p = figure(
            x_range=df['name'].tolist(),
            title=f'Постачальники ({min_deliveries}+ доставок) (Bokeh)',
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save",
            height=400
        )
        
        p.vbar(
            x='name',
            top='delivery_count',
            width=0.9,
            source=source,
            line_color='white',
            fill_color=factor_cmap(
                'name',
                palette=Category10[10],
                factors=df['name'].tolist()
            )
        )
        
        p.y_range.start = 0
        p.xaxis.major_label_orientation = np.pi/4
        p.xaxis.axis_label = 'Постачальник'
        p.yaxis.axis_label = 'Кількість доставок'
        
        hover = HoverTool()
        hover.tooltips = [
            ("Постачальник", "@name"),
            ("Доставок", "@delivery_count"),
            ("Контакт", "@contact_person")
        ]
        p.add_tools(hover)
        
        return p
    
    # 6. Ціни по категоріях - боксплот (Bokeh)
    def create_chart6_category_prices(self):
        data = list(self.repo.get_category_price_stats())
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        # ФІКС: Конвертуємо Decimal у float
        df = self._convert_decimals_to_float(df)
        
        # Створюємо дані для боксплоту (спрощено)
        categories = df['category'].tolist()
        
        # Для боксплоту потрібні різні значення
        # Спростимо - покажемо стовпчики з середніми цінами
        source = ColumnDataSource(df)
        
        p = figure(
            x_range=categories,
            title='Ціни ліків по категоріях (Bokeh)',
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save",
            height=400
        )
        
        # Стовпці для середніх цін
        p.vbar(
            x='category',
            top='avg_price',
            width=0.7,
            source=source,
            line_color='black',
            fill_color='lightblue'
        )
        
        # Додамо точки для мін/макс
        p.circle(
            x='category',
            y='min_price',
            source=source,
            size=8,
            color='red',
            legend_label='Мін. ціна'
        )
        
        p.circle(
            x='category',
            y='max_price',
            source=source,
            size=8,
            color='green',
            legend_label='Макс. ціна'
        )
        
        p.xaxis.major_label_orientation = np.pi/4
        p.xaxis.axis_label = 'Категорія'
        p.yaxis.axis_label = 'Ціна, грн'
        p.legend.location = "top_left"
        
        hover = HoverTool()
        hover.tooltips = [
            ("Категорія", "@category"),
            ("Середня", "@avg_price{0.00} грн"),
            ("Мін", "@min_price{0.00} грн"),
            ("Макс", "@max_price{0.00} грн"),
            ("Ліків", "@count")
        ]
        p.add_tools(hover)
        
        return p
    
    def _convert_decimals_to_float(self, df):
        """Конвертує всі Decimal стовпці у float"""
        for column in df.columns:
            # Перевіряємо тип першого значення
            if not df.empty and len(df[column]) > 0:
                sample = df[column].iloc[0]
                if isinstance(sample, Decimal):
                    df[column] = df[column].apply(float)
        return df
    
    def _empty_chart(self):
        # Створюємо пустий графік з повідомленням
        p = figure(height=400)
        p.text(
            x=[0.5], y=[0.5],
            text=["Немає даних"],
            text_align="center",
            text_baseline="middle",
            text_font_size="20px",
            text_color="gray"
        )
        p.xaxis.visible = False
        p.yaxis.visible = False
        p.grid.visible = False
        return p