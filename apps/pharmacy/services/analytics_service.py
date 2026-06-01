from django.db.models import Sum, Count, F, Avg, Case, When, IntegerField, Value
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta
from ..models import Medication, InventoryTransaction, Prescription, StockAlert
from .inventory_service import InventoryService
from .prescription_service import PrescriptionService
from .stock_alert_service import StockAlertService


class AnalyticsService:
    """Service for pharmacy analytics and reporting."""

    @staticmethod
    def get_dashboard_statistics():
        """Get comprehensive dashboard statistics."""
        stock_summary = InventoryService.get_stock_summary()
        prescription_stats = PrescriptionService.get_prescription_statistics()
        alert_summary = StockAlertService.get_alert_summary()

        # Calculate today's sales
        today = timezone.now().date()
        today_sales = InventoryTransaction.objects.filter(
            transaction_type='sale',
            created_at__date=today
        ).aggregate(total=Sum('total_cost'))['total'] or 0

        # Calculate this month's sales
        month_start = today.replace(day=1)
        month_sales = InventoryTransaction.objects.filter(
            transaction_type='sale',
            created_at__date__gte=month_start
        ).aggregate(total=Sum('total_cost'))['total'] or 0

        # Get top selling medications
        top_selling = Medication.objects.filter(
            is_active=True
        ).order_by('-total_sales')[:10]

        return {
            **stock_summary,
            **prescription_stats,
            **alert_summary,
            'today_sales': today_sales,
            'month_sales': month_sales,
            'top_selling_medications': list(top_selling.values(
                'id', 'name', 'generic_name', 'total_sales', 'stock_quantity'
            )),
        }

    @staticmethod
    def get_sales_report(days=30):
        """
        Get sales report for specified number of days.
        
        Args:
            days: Number of days to include in report
            
        Returns:
            Dict with daily sales data
        """
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        sales_data = InventoryTransaction.objects.filter(
            transaction_type='sale',
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        ).annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            total_sales=Sum('total_cost'),
            total_quantity=Sum('quantity'),
            transaction_count=Count('id')
        ).order_by('date')

        return list(sales_data)

    @staticmethod
    def get_monthly_sales_report(year=None):
        """
        Get monthly sales report for specified year.
        
        Args:
            year: Year to report on (defaults to current year)
            
        Returns:
            Dict with monthly sales data
        """
        if year is None:
            year = timezone.now().year

        start_date = timezone.datetime(year, 1, 1).date()
        end_date = timezone.datetime(year, 12, 31).date()

        sales_data = InventoryTransaction.objects.filter(
            transaction_type='sale',
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        ).annotate(
            month=TruncMonth('created_at')
        ).values('month').annotate(
            total_sales=Sum('total_cost'),
            total_quantity=Sum('quantity'),
            transaction_count=Count('id')
        ).order_by('month')

        return list(sales_data)

    @staticmethod
    def get_category_report():
        """Get sales and inventory report by medication category."""
        category_data = Medication.objects.filter(
            is_active=True
        ).values('category').annotate(
            total_medications=Count('id'),
            total_stock=Sum('stock_quantity'),
            total_value=Sum(F('stock_quantity') * F('unit_price')),
            total_sales=Sum('total_sales')
        ).order_by('-total_sales')

        return list(category_data)

    @staticmethod
    def get_expiry_report():
        """Get report of medications approaching expiry."""
        expired = InventoryService.get_expired_medications()
        near_expiry_30 = InventoryService.get_near_expiry_medications(days=30)
        near_expiry_60 = InventoryService.get_near_expiry_medications(days=60)
        near_expiry_90 = InventoryService.get_near_expiry_medications(days=90)

        return {
            'expired_count': expired.count(),
            'expired_value': sum(m.stock_value for m in expired),
            'near_expiry_30_days': {
                'count': near_expiry_30.count(),
                'value': sum(m.stock_value for m in near_expiry_30),
                'medications': [
                    {
                        'id': m.id,
                        'name': m.name,
                        'expiry_date': m.expiry_date,
                        'stock_quantity': m.stock_quantity,
                        'stock_value': m.stock_value,
                    }
                    for m in near_expiry_30[:20]
                ],
            },
            'near_expiry_60_days': {
                'count': near_expiry_60.count(),
                'value': sum(m.stock_value for m in near_expiry_60),
            },
            'near_expiry_90_days': {
                'count': near_expiry_90.count(),
                'value': sum(m.stock_value for m in near_expiry_90),
            },
        }

    @staticmethod
    def get_supplier_report():
        """Get report by supplier."""
        from ..models import Supplier
        
        supplier_data = Supplier.objects.filter(
            is_active=True
        ).annotate(
            total_medications=Count('medications'),
            total_stock_value=Sum(
                F('medications__stock_quantity') * F('medications__unit_price')
            )
        ).order_by('-total_stock_value')

        return list(supplier_data.values(
            'id', 'name', 'contact_person', 'phone', 'email',
            'total_medications', 'total_stock_value'
        ))

    @staticmethod
    def get_profitability_report():
        """Get profitability report for medications."""
        medications = Medication.objects.filter(
            is_active=True,
            stock_quantity__gt=0
        ).annotate(
            total_cost_value=F('stock_quantity') * F('unit_price'),
            total_revenue_value=F('stock_quantity') * F('selling_price'),
            profit=F('stock_quantity') * (F('selling_price') - F('unit_price'))
        ).order_by('-profit')

        total_cost = sum(m['total_cost_value'] for m in medications.values('total_cost_value'))
        total_revenue = sum(m['total_revenue_value'] for m in medications.values('total_revenue_value'))
        total_profit = total_revenue - total_cost

        top_profitable = []
        for med in medications[:20]:
            top_profitable.append({
                'id': med.id,
                'name': med.name,
                'stock_quantity': med.stock_quantity,
                'unit_price': med.unit_price,
                'selling_price': med.selling_price,
                'profit_margin': med.profit_margin,
                'profit': med.profit,
            })

        return {
            'total_cost': total_cost,
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'profit_margin': (total_profit / total_cost * 100) if total_cost > 0 else 0,
            'top_profitable': top_profitable,
        }

    @staticmethod
    def get_transaction_summary(days=30):
        """
        Get transaction summary for specified number of days.
        
        Args:
            days: Number of days to include
            
        Returns:
            Dict with transaction summary
        """
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        transactions = InventoryTransaction.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        )

        summary = transactions.values('transaction_type').annotate(
            count=Count('id'),
            total_quantity=Sum('quantity'),
            total_value=Sum('total_cost')
        ).order_by('-total_value')

        return {
            'period_days': days,
            'period_start': start_date,
            'period_end': end_date,
            'transactions': list(summary),
            'total_transactions': transactions.count(),
        }
