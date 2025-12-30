from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import pandas as pd
import numpy as np
from .repositories import RepositoryFactory

class SimpleAnalyticsBase(APIView):
    """Базовий клас для аналітики"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.repo = RepositoryFactory.get_medicine_repo()
    
    def get_basic_stats(self, df, numeric_columns):
        """Розрахунок базової статистики"""
        stats = {}
        for col in numeric_columns:
            if col in df.columns:
                series = pd.to_numeric(df[col], errors='coerce')
                stats[col] = {
                    'mean': float(series.mean()) if not series.empty else 0,
                    'median': float(series.median()) if not series.empty else 0,
                    'min': float(series.min()) if not series.empty else 0,
                    'max': float(series.max()) if not series.empty else 0,
                    'sum': float(series.sum()) if not series.empty else 0,
                    'count': int(series.count())
                }
        return stats


# 1. API для топ продажів
class TopSellingMedicinesAPI(SimpleAnalyticsBase):
    def get(self, request):
        limit = int(request.GET.get('limit', 5))
        
        try:
            # Отримуємо дані з ORM
            data = list(self.repo.get_top_selling_medicines(limit))
            
            # Конвертуємо в DataFrame
            df = pd.DataFrame(data)
            
            if not df.empty:
                # Обчислюємо статистику
                stats = self.get_basic_stats(df, ['total_sold', 'total_revenue'])
                
                response_data = {
                    'query': 'Топ найбільш продаваних ліків',
                    'data': df.to_dict('records'),
                    'statistics': stats,
                    'dataframe_info': {
                        'rows': len(df),
                        'columns': list(df.columns),
                        'total_items_sold': int(df['total_sold'].sum()) if 'total_sold' in df.columns else 0
                    }
                }
            else:
                response_data = {'message': 'Немає даних про продажі', 'data': []}
            
            return Response(response_data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 2. API для продажів по категоріях
class SalesByCategoryAPI(SimpleAnalyticsBase):
    def get(self, request):
        try:
            data = list(self.repo.get_sales_by_category())
            df = pd.DataFrame(data)
            
            if not df.empty:
                # ФІКС 1: Перетворюємо числові колонки
                if 'total_quantity' in df.columns:
                    df['total_quantity'] = pd.to_numeric(df['total_quantity'], errors='coerce').fillna(0)
                if 'total_amount' in df.columns:
                    df['total_amount'] = pd.to_numeric(df['total_amount'], errors='coerce').fillna(0.0)
                
                # ФІКС 2: Тепер можна рахувати статистику
                stats = self.get_basic_stats(df, ['total_quantity', 'total_amount'])
                
                # ФІКС 3: Перевіряємо, чи не нульова сума
                total_sum = df['total_amount'].sum()
                if total_sum > 0:
                    df['percentage'] = (df['total_amount'] / total_sum * 100).round(2)
                else:
                    df['percentage'] = 0.0
                
                response_data = {
                    'query': 'Продажі по категоріях ліків',
                    'data': df.to_dict('records'),
                    'statistics': stats,
                    'pandas_calculations': {
                        'total_categories': len(df),
                        'top_category': df.iloc[0].to_dict() if not df.empty else None,
                        'total_revenue_all': float(df['total_amount'].sum()) if 'total_amount' in df.columns else 0
                    }
                }
            else:
                response_data = {'message': 'Немає даних по категоріям', 'data': []}
            
            return Response(response_data)
        except Exception as e:
            # ФІКС 4: Більш інформативна помилка
            import traceback
            error_details = {
                'error': str(e),
                'traceback': traceback.format_exc(),
                'hint': 'Перевірте типи даних у базі - можливо, total_amount не число'
            }
            return Response(error_details, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 3. API для місячних продажів
class MonthlySalesAPI(SimpleAnalyticsBase):
    def get(self, request):
        year = request.GET.get('year')
        
        try:
            if year:
                data = list(self.repo.get_monthly_sales(int(year)))
            else:
                data = list(self.repo.get_monthly_sales())
            
            df = pd.DataFrame(data)
            
            if not df.empty:
                stats = self.get_basic_stats(df, ['total_sales', 'total_amount'])
                
                # Форматування дати для читабельності
                df['month_name'] = df['month'].apply(lambda x: self.get_month_name(x))
                df['period'] = df['year'].astype(str) + '-' + df['month'].astype(str).str.zfill(2)
                
                response_data = {
                    'query': 'Місячні продажі',
                    'data': df.to_dict('records'),
                    'statistics': stats,
                    'summary': {
                        'total_months': len(df),
                        'average_monthly_sales': float(df['total_amount'].mean()) if 'total_amount' in df.columns else 0
                    }
                }
            else:
                response_data = {'message': 'Немає даних про місячні продажі', 'data': []}
            
            return Response(response_data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get_month_name(self, month_num):
        """Конвертація номера місяця в назву"""
        months = [
            'Січень', 'Лютий', 'Березень', 'Квітень',
            'Травень', 'Червень', 'Липень', 'Серпень',
            'Вересень', 'Жовтень', 'Листопад', 'Грудень'
        ]
        return months[month_num - 1] if 1 <= month_num <= 12 else str(month_num)


# 4. API для активних клієнтів
class ActiveCustomersAPI(SimpleAnalyticsBase):
    def get(self, request):
        min_orders = int(request.GET.get('min_orders', 1))
        
        try:
            data = list(self.repo.get_active_customers(min_orders))
            df = pd.DataFrame(data)
            
            if not df.empty:
                # Обробка даних в pandas
                if 'order_count' in df.columns:
                    stats = self.get_basic_stats(df, ['order_count'])
                    
                    # Сегментація клієнтів
                    df['customer_type'] = pd.cut(
                        df['order_count'],
                        bins=[0, 1, 3, 10, float('inf')],
                        labels=['Однократний', 'Періодичний', 'Регулярний', 'Постійний']
                    )
                    
                    segment_counts = df['customer_type'].value_counts().to_dict()
                    
                    response_data = {
                        'query': f'Активні клієнти (мінімум {min_orders} покупок)',
                        'data': df.to_dict('records'),
                        'statistics': stats,
                        'segmentation': segment_counts,
                        'total_active_customers': len(df)
                    }
                else:
                    response_data = {'data': df.to_dict('records'), 'message': 'Немає даних про замовлення'}
            else:
                response_data = {'message': 'Немає активних клієнтів', 'data': []}
            
            return Response(response_data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 5. API для постачальників
class SuppliersAnalysisAPI(SimpleAnalyticsBase):
    def get(self, request):
        min_deliveries = int(request.GET.get('min_deliveries', 1))
        
        try:
            # Отримуємо дані як словники
            data = list(self.repo.get_suppliers_with_min_deliveries(min_deliveries))
            df = pd.DataFrame(data)
            
            if not df.empty:
                if 'delivery_count' in df.columns:
                    # Перетворюємо на числа
                    df['delivery_count'] = pd.to_numeric(df['delivery_count'], errors='coerce').fillna(0)
                    
                    stats = self.get_basic_stats(df, ['delivery_count'])
                    
                    response_data = {
                        'query': f'Постачальники з мінімум {min_deliveries} поставкою(ками)',
                        'data': df.to_dict('records'),
                        'statistics': stats,
                        'summary': {
                            'total_suppliers': len(df),
                            'total_deliveries': int(df['delivery_count'].sum()) if 'delivery_count' in df.columns else 0
                        }
                    }
                else:
                    response_data = {'data': df.to_dict('records')}
            else:
                response_data = {
                    'message': 'Немає даних про постачальників', 
                    'data': [],
                    'hint': f'Спробуйте зменшити min_deliveries (зараз: {min_deliveries})'
                }
            
            return Response(response_data)
        except Exception as e:
            return Response({
                'error': str(e),
                'hint': 'Можливо, метод get_suppliers_with_min_deliveries повертає об\'єкти замість словників'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 6. API для статистики цін
class CategoryPriceStatsAPI(SimpleAnalyticsBase):
    def get(self, request):
        try:
            data = list(self.repo.get_category_price_stats())
            df = pd.DataFrame(data)
            
            if not df.empty:
                stats = self.get_basic_stats(df, ['avg_price', 'min_price', 'max_price', 'count'])
                
                # Аналіз в pandas
                if 'avg_price' in df.columns:
                    df['price_range'] = df['max_price'] - df['min_price']
                    
                    response_data = {
                        'query': 'Статистика цін по категоріях ліків',
                        'data': df.to_dict('records'),
                        'statistics': stats,
                        'insights': {
                            'most_expensive_category': df.loc[df['avg_price'].idxmax()].to_dict() if not df.empty else None,
                            'cheapest_category': df.loc[df['avg_price'].idxmin()].to_dict() if not df.empty else None,
                            'total_medicines': int(df['count'].sum()) if 'count' in df.columns else 0
                        }
                    }
                else:
                    response_data = {'data': df.to_dict('records')}
            else:
                response_data = {'message': 'Немає даних про категорії', 'data': []}
            
            return Response(response_data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)