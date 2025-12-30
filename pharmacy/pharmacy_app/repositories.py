from abc import ABC, abstractmethod
from typing import List, TypeVar, Generic, Optional, Type, Any
from django.db import models, transaction

from django.db.models import Sum, Min, Max, Count, Avg, F, Q, DecimalField, ExpressionWrapper
from django.db.models.functions import Coalesce, TruncMonth, TruncYear, ExtractMonth, ExtractYear
from django.db import models
import datetime



T = TypeVar('T', bound=models.Model)

# ІНТ РЕПОЗИТОРІЮ
class IRepository(Generic[T], ABC):
    @abstractmethod
    def get_all(self) -> List[T]:
        pass
    
    @abstractmethod
    def get_by_id(self, id: int) -> Optional[T]:
        pass
    
    @abstractmethod
    def create(self, **kwargs) -> T:
        pass
    
    @abstractmethod
    def update(self, id: int, **kwargs) -> Optional[T]:
        pass
    
    @abstractmethod
    def delete(self, id: int) -> bool:
        pass


class BaseRepository(IRepository[T]):
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class
    
    def get_all(self) -> List[T]:
        try:
            return list(self.model_class.objects.all())
        except Exception as e:
            print(f"Помилка отримання всіх {self.model_class.__name__}: {e}")
            return []
    
    def get_by_id(self, id: int) -> Optional[T]:
        try:
            return self.model_class.objects.get(id=id)
        except (self.model_class.DoesNotExist, Exception):
            try:
                return self.model_class.objects.get(medicine_id=id)
            except self.model_class.DoesNotExist:
                print(f"{self.model_class.__name__} з ID {id} не знайдено")
                return None
            except Exception as e:
                print(f"Помилка отримання {self.model_class.__name__}: {e}")
                return None
    
    def create(self, **kwargs) -> T:
        try:
            with transaction.atomic():
                return self.model_class.objects.create(**kwargs)
        except Exception as e:
            print(f"Помилка створення {self.model_class.__name__}: {e}")
            raise
    
    def update(self, id: int, **kwargs) -> Optional[T]:
        try:
            instance = self.get_by_id(id)
            if instance:
                for key, value in kwargs.items():
                    setattr(instance, key, value)
                instance.save()
                return instance
            return None
        except Exception as e:
            print(f"Помилка оновлення {self.model_class.__name__}: {e}")
            return None
    
    def delete(self, id: int) -> bool:
        try:
            instance = self.get_by_id(id)
            if instance:
                instance.delete()
                return True
            return False
        except Exception as e:
            print(f"Помилка видалення {self.model_class.__name__}: {e}")
            return False
    
    def filter(self, **kwargs) -> List[T]:
        try:
            return list(self.model_class.objects.filter(**kwargs))
        except Exception as e:
            print(f"Помилка фільтрації {self.model_class.__name__}: {e}")
            return []


# РЕПОЗИТОРІЇ
from .models import Medicine, Customer, Pharmacist

class MedicineRepository(BaseRepository):
    def __init__(self):
        super().__init__(Medicine)
    
    def get_medicines_by_category(self, category: str) -> List[Medicine]:
        return self.filter(category=category)
    
    def get_medicines_need_prescription(self) -> List[Medicine]:
        return self.filter(prescription_required=True)
 
    # 1. Топ-5 найбільш продаваних ліків
    def get_top_selling_medicines(self, limit=5):
        """Спрощений: топ ліків за кількістю продажів"""
        from .models import SaleDetails
        
        return SaleDetails.objects.values(
            'medicine__medicine_name',
            'medicine__category'
        ).annotate(
            total_sold=Sum('quantity'),
            total_revenue=Sum(F('quantity') * F('price_per_unit'))
        ).order_by('-total_sold')[:limit]
    
    # 2. Продажі по категоріях (групування)
    def get_sales_by_category(self):
        """Групування продажів по категоріях - ВИПРАВЛЕНО"""
        from .models import SaleDetails
        
        return SaleDetails.objects.values(
            'medicine__category'
        ).annotate(
            total_quantity=Sum('quantity'),
            total_amount=Sum(F('quantity') * F('price_per_unit')),
            medicine_count=Count('medicine', distinct=True)
        ).order_by('-total_amount')
    
    # 3. Місячні продажі (групування по місяцях)
    def get_monthly_sales(self, year=None):
        """Продажі по місяцях - проста версія"""
        from .models import Sale
        
        queryset = Sale.objects.all()
        if year:
            queryset = queryset.filter(sale_date__year=year)
        
        return queryset.annotate(
            month=ExtractMonth('sale_date'),
            year=ExtractYear('sale_date')
        ).values('year', 'month').annotate(
            total_sales=Count('sale_id'),
            total_amount=Sum('total_amount')
        ).order_by('year', 'month')
    
    def get_active_customers(self, min_orders=1):
    # Клієнти з мінімальною кількістю покупок 
        from .models import Customer
    
        return Customer.objects.annotate(
            order_count=Count('sale')
        ).filter(
            order_count__gte=min_orders
        ).values(
            'customer_id', 
            'name', 
            'phone', 
            'email',
            'order_count'  # додаємо анотоване поле
        ).order_by('-order_count')
    
    # 5. Постачальники з мінімальною кількістю поставок
    def get_suppliers_with_min_deliveries(self, min_deliveries=1):
        """Постачальники з HAVING умовою - ВИПРАВЛЕНО"""
        from .models import Supplier
        
        return Supplier.objects.annotate(
            delivery_count=Count('delivery')
        ).filter(
            delivery_count__gte=min_deliveries
        ).values(
            'supplier_id',
            'name',
            'contact_person',
            'phone',
            'email',
            'address',
            'delivery_count'
        ).order_by('-delivery_count')
    
    # 6. Статистика цін по категоріях
    def get_category_price_stats(self):
        """Агрегація цін по категоріях"""
        return Medicine.objects.values('category').annotate(
            avg_price=Avg('price'),
            min_price=Min('price'),
            max_price=Max('price'),
            count=Count('medicine_id')
        ).exclude(category__isnull=True).order_by('-avg_price')







class CustomerRepository(BaseRepository):
    def __init__(self):
        super().__init__(Customer)
    
    def get_customers_with_discount(self) -> List[Customer]:
        return self.filter(discount_card=True)
    
    def get_customer_by_phone(self, phone: str) -> Optional[Customer]:
        customers = self.filter(phone=phone)
        return customers[0] if customers else None


class PharmacistRepository(BaseRepository):
    def __init__(self):
        super().__init__(Pharmacist)
    
    def get_pharmacists_by_position(self, position: str) -> List[Pharmacist]:
        return self.filter(position=position)


# ЄДИНА ТОЧКА ДОСТУПУ
class RepositoryFactory:
    @staticmethod
    def get_medicine_repo() -> MedicineRepository:
        return MedicineRepository()
    
    @staticmethod
    def get_customer_repo() -> CustomerRepository:
        return CustomerRepository()
    
    @staticmethod
    def get_pharmacist_repo() -> PharmacistRepository:
        return PharmacistRepository()