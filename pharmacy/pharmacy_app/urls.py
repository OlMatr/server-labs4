from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MedicineViewSet, CustomerViewSet, PharmacistViewSet, SupplierViewSet, DeliveryViewSet, DeliveryDetailsViewSet, SaleViewSet, SaleDetailsViewSet, report
from .analytics_views import (  
    TopSellingMedicinesAPI,
    SalesByCategoryAPI,
    MonthlySalesAPI,
    ActiveCustomersAPI,
    SuppliersAnalysisAPI,
    CategoryPriceStatsAPI
)
from .dashboard_views import SimpleDashboardView, InteractiveDashboardView, ChartAPIView
from .bokeh_views import BokehDashboardView, BokehInteractiveView

router = DefaultRouter()
router.register(r'medicines', MedicineViewSet)
router.register(r'customers', CustomerViewSet)
router.register(r'pharmacists', PharmacistViewSet)
router.register(r'suppliers', SupplierViewSet)
router.register(r'deliveries', DeliveryViewSet)
router.register(r'delivery-details', DeliveryDetailsViewSet)
router.register(r'sales', SaleViewSet)
router.register(r'sale-details', SaleDetailsViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('report/', report, name='report'),
    path('analytics/top-selling-medicines/', TopSellingMedicinesAPI.as_view(), name='top_selling_medicines'),
    path('analytics/sales-by-category/', SalesByCategoryAPI.as_view(), name='sales_by_category'),
    path('analytics/monthly-sales/', MonthlySalesAPI.as_view(), name='monthly_sales'),
    path('analytics/active-customers/', ActiveCustomersAPI.as_view(), name='active_customers'),
    path('analytics/suppliers-analysis/', SuppliersAnalysisAPI.as_view(), name='suppliers_analysis'),
    path('analytics/category-price-stats/', CategoryPriceStatsAPI.as_view(), name='category_price_stats'),
    path('dashboard/simple/', SimpleDashboardView.as_view(), name='simple_dashboard'),
    path('dashboard/interactive/', InteractiveDashboardView.as_view(), name='simple_interactive'),
    path('dashboard/chart/<str:chart_id>/', ChartAPIView.as_view(), name='chart_api'),
    path('dashboard/bokeh/', BokehDashboardView.as_view(), name='bokeh_dashboard'),
    path('dashboard/bokeh/interactive/', BokehInteractiveView.as_view(), name='bokeh_interactive'),
]