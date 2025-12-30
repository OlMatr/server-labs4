from django.shortcuts import render
from django.http import HttpResponse
from django.views import View
from bokeh.embed import components
from bokeh.resources import CDN
from .dashboard_bokeh import PharmacyBokehDashboard

class BokehDashboardView(View):
    """Дашборд з графіками Bokeh"""
    
    def get(self, request):
        dashboard = PharmacyBokehDashboard()
        
        # Отримуємо параметри
        limit = int(request.GET.get('limit', 10))
        year = request.GET.get('year')
        min_orders = int(request.GET.get('min_orders', 1))
        min_deliveries = int(request.GET.get('min_deliveries', 1))
        
        # Створюємо всі 6 графіків
        chart1 = dashboard.create_chart1_top_medicines(limit)
        chart2 = dashboard.create_chart2_category_sales()
        chart3 = dashboard.create_chart3_monthly_sales(year)
        chart4 = dashboard.create_chart4_active_customers(min_orders)
        chart5 = dashboard.create_chart5_suppliers(min_deliveries)
        chart6 = dashboard.create_chart6_category_prices()
        
        # Конвертуємо у HTML компоненти
        script1, div1 = components(chart1)
        script2, div2 = components(chart2)
        script3, div3 = components(chart3)
        script4, div4 = components(chart4)
        script5, div5 = components(chart5)
        script6, div6 = components(chart6)
        
        # Об'єднуємо всі скрипти
        script = script1 + script2 + script3 + script4 + script5 + script6
        
        context = {
            'title': 'Дашборд з Bokeh',
            'bokeh_script': script,
            'divs': {
                'chart1': div1, 'chart2': div2, 'chart3': div3,
                'chart4': div4, 'chart5': div5, 'chart6': div6,
            },
            'bokeh_resources': CDN.render(),
            'params': {
                'limit': limit,
                'year': year,
                'min_orders': min_orders,
                'min_deliveries': min_deliveries
            }
        }
        
        return render(request, 'dashboard/bokeh_dashboard.html', context)

class BokehInteractiveView(View):
    """Інтерактивний дашборд Bokeh"""
    
    def get(self, request):
        return render(request, 'dashboard/bokeh_interactive.html')