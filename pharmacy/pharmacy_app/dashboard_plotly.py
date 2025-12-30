import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from .repositories import RepositoryFactory

class SimplePharmacyDashboard:
    def __init__(self):
        self.repo = RepositoryFactory.get_medicine_repo()
    
    # 1. Топ ліків - вертикальна стовпчикова
    def create_chart1_top_medicines(self, limit=10):
        data = list(self.repo.get_top_selling_medicines(limit))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        if len(df) < 2:
            # Якщо даних мало, створюємо тестові дані для демонстрації
            demo_data = [
                {'medicine__medicine_name': 'Ліки 1', 'total_sold': 50},
                {'medicine__medicine_name': 'Ліки 2', 'total_sold': 30},
                {'medicine__medicine_name': 'Ліки 3', 'total_sold': 20},
            ]
            demo_df = pd.DataFrame(demo_data)
            df = pd.concat([df, demo_df], ignore_index=True)
        
        # Обмежуємо довгі назви для читабельності
        df['short_name'] = df['medicine__medicine_name'].apply(
            lambda x: (x[:15] + '...') if len(x) > 15 else x
        )
        
        fig = px.bar(
            df,
            x='short_name',
            y='total_sold',
            title=f'Топ ліків за продажами (знайдено: {len(data)})',
            labels={'short_name': 'Ліки', 'total_sold': 'Продано одиниць'},
            color='total_sold',
            color_continuous_scale='Viridis',
            text='total_sold'  # Додаємо числа на стовпцях
        )
        
        fig.update_layout(
            height=400,
            xaxis_title='Ліки',
            yaxis_title='Кількість проданих',
            showlegend=False
        )
        
        # Додаємо підказки з повною назвою
        fig.update_traces(
            hovertemplate='<b>%{customdata}</b><br>Продано: %{y} од.<extra></extra>',
            customdata=df['medicine__medicine_name']
        )
        
        return fig
    
    # 2. Продажі по категоріях - кругова
    def create_chart2_category_sales(self):
        data = list(self.repo.get_sales_by_category())
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        fig = px.pie(
            df,
            values='total_amount',
            names='medicine__category',
            title='Розподіл продажів по категоріях',
            hole=0.4
        )
        fig.update_layout(height=400)
        return fig
    
    # 3. Місячні продажі - лінійний
    def create_chart3_monthly_sales(self, year=None):
        data = list(self.repo.get_monthly_sales(year))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        months = ['Січ', 'Лют', 'Бер', 'Кві', 'Тра', 'Чер', 
                 'Лип', 'Сер', 'Вер', 'Жов', 'Лис', 'Гру']
        df['month_name'] = df['month'].apply(lambda x: months[x-1] if 1 <= x <= 12 else str(x))
        
        fig = px.line(
            df,
            x='month_name',
            y='total_amount',
            title=f'Місячні продажі {year if year else ""}',
            markers=True,
            line_shape='spline'
        )
        fig.update_traces(line=dict(width=3))
        fig.update_layout(height=400)
        return fig
    
    # 4. Активні клієнти - горизонтальна стовпчикова
    def create_chart4_active_customers(self, min_orders=1):
        data = list(self.repo.get_active_customers(min_orders))
        df = pd.DataFrame(data)
        
        if df.empty:
            # Якщо немає даних, показуємо повідомлення
            return self._empty_chart(f"Немає клієнтів з {min_orders}+ покупками")
        
        # ФІКС: Сортуємо для кращого відображення
        df = df.sort_values('order_count', ascending=False)
        
        # Обмежуємо кількість для відображення
        if len(df) > 15:
            df = df.head(15)
            title_suffix = " (топ-15)"
        else:
            title_suffix = ""
        
        # Обрізаємо довгі імена
        df['display_name'] = df['name'].apply(
            lambda x: (x[:12] + '...') if len(x) > 12 else x
        )
        
        fig = px.bar(
            df,
            y='display_name',
            x='order_count',
            title=f'Активні клієнти ({min_orders}+ покупок){title_suffix}',
            orientation='h',
            color='order_count',
            color_continuous_scale='Blues',
            text='order_count',
            labels={'display_name': 'Клієнт', 'order_count': 'Кількість покупок'}
        )
        
        fig.update_layout(
            height=max(300, len(df) * 25),  # Адаптивна висота
            yaxis={'categoryorder': 'total ascending'},
            showlegend=False,
            xaxis_title='Кількість покупок',
            yaxis_title=''
        )
        
        # Додаємо повну інформацію в hover
        fig.update_traces(
            hovertemplate='<b>%{customdata}</b><br>Покупок: %{x}<extra></extra>',
            customdata=df['name']
        )
        
        return fig
    # 5 Постачальники
    def create_chart5_suppliers(self, min_deliveries=1):
        data = list(self.repo.get_suppliers_with_min_deliveries(min_deliveries))
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart(f"Немає постачальників з {min_deliveries}+ доставками")
        
        # ФІКС: Сортуємо за кількістю доставок
        df = df.sort_values('delivery_count', ascending=True)
        
        # Обмежуємо довгі назви
        df['short_name'] = df['name'].apply(
            lambda x: (x[:20] + '...') if len(x) > 20 else x
        )
        
        fig = px.bar(
            df,
            x='short_name',
            y='delivery_count',
            title=f'Постачальники ({min_deliveries}+ доставок)',
            labels={'short_name': 'Постачальник', 'delivery_count': 'Доставок'},
            color='delivery_count',
            color_continuous_scale='Greens',
            text='delivery_count'
        )
        
        fig.update_layout(
            height=400,
            xaxis_title='Постачальник',
            yaxis_title='Кількість доставок',
            showlegend=False,
            xaxis={'tickangle': 45}
        )
        
        # Додаємо повну назву в hover
        fig.update_traces(
            hovertemplate='<b>%{customdata}</b><br>Доставок: %{y}<extra></extra>',
            customdata=df['name']
        )
        
        return fig
    
    # 6. Ціни по категоріях - точковий (scatter)
    def create_chart6_category_prices(self):
        data = list(self.repo.get_category_price_stats())
        df = pd.DataFrame(data)
        
        if df.empty:
            return self._empty_chart()
        
        fig = px.scatter(
            df,
            x='category',
            y='avg_price',
            size='count',
            color='avg_price',
            title='Ціни ліків по категоріях',
            labels={'category': 'Категорія', 'avg_price': 'Середня ціна', 'count': 'Кількість ліків'},
            hover_data=['min_price', 'max_price']
        )
        fig.update_layout(height=400, xaxis_tickangle=-45)
        return fig
    
    def _empty_chart(self):
        fig = go.Figure()
        fig.add_annotation(
            text="Немає даних",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=20, color="gray")
        )
        fig.update_layout(
            height=400,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        return fig