# pharmacy_app/dashboard_views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
import json
from .dashboard_plotly import SimplePharmacyDashboard

class SimpleDashboardView(View):
    """Простий дашборд з 6 графіками"""
    
    def get(self, request):
        context = {
            'title': 'Простий дашборд аптеки',
            'charts': [
                {'id': 'chart1', 'name': 'Топ ліків', 'type': 'bar'},
                {'id': 'chart2', 'name': 'Продажі по категоріях', 'type': 'pie'},
                {'id': 'chart3', 'name': 'Місячні продажі', 'type': 'line'},
                {'id': 'chart4', 'name': 'Активні клієнти', 'type': 'bar_h'},
                {'id': 'chart5', 'name': 'Постачальники', 'type': 'bar'},
                {'id': 'chart6', 'name': 'Ціни по категоріях', 'type': 'scatter'},
            ]
        }
        return render(request, 'dashboard/simple_dashboard.html', context)

class InteractiveDashboardView(View):
    """Інтерактивний дашборд"""
    
    def get(self, request):
        return render(request, 'dashboard/simple_interactive.html')

class ChartAPIView(View):
    """API для отримання графіків"""
    
    def get(self, request, chart_id):
        dashboard = SimplePharmacyDashboard()
        
        # Параметри
        limit = request.GET.get('limit', 10)
        year = request.GET.get('year')
        min_orders = request.GET.get('min_orders', 1)
        min_deliveries = request.GET.get('min_deliveries', 1)
        
        try:
            if chart_id == 'chart1':
                fig = dashboard.create_chart1_top_medicines(int(limit))
            elif chart_id == 'chart2':
                fig = dashboard.create_chart2_category_sales()
            elif chart_id == 'chart3':
                fig = dashboard.create_chart3_monthly_sales(year)
            elif chart_id == 'chart4':
                fig = dashboard.create_chart4_active_customers(int(min_orders))
            elif chart_id == 'chart5':
                fig = dashboard.create_chart5_suppliers(int(min_deliveries))
            elif chart_id == 'chart6':
                fig = dashboard.create_chart6_category_prices()
            else:
                return JsonResponse({'error': 'Невідомий графік'}, status=400)
            
            return JsonResponse({
                'success': True,
                'chart_id': chart_id,
                'graph_json': fig.to_json()
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)