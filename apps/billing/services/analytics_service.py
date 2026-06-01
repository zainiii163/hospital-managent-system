"""
Analytics service for billing and revenue reports.
"""
from django.db import models
from django.db.models import Sum, Count, Avg, F, Q
from datetime import date, timedelta
from decimal import Decimal
from calendar import monthrange
from ..models import Invoice, Payment, Expense, Transaction


class AnalyticsService:
    """Service class for billing analytics."""
    
    @staticmethod
    def get_revenue_overview(start_date, end_date):
        """
        Get revenue overview for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with revenue metrics
        """
        payments = Payment.objects.filter(
            payment_date__date__range=[start_date, end_date],
            status='completed'
        )
        
        total_revenue = payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        total_payments = payments.count()
        avg_payment = total_revenue / total_payments if total_payments > 0 else Decimal('0')
        
        # Payment method breakdown
        payment_methods = payments.values('payment_method').annotate(
            count=Count('id'),
            total=Sum('amount')
        ).order_by('-total')
        
        return {
            'total_revenue': total_revenue,
            'total_payments': total_payments,
            'average_payment': avg_payment,
            'payment_methods': list(payment_methods)
        }
    
    @staticmethod
    def get_expense_overview(start_date, end_date):
        """
        Get expense overview for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with expense metrics
        """
        expenses = Expense.objects.filter(
            expense_date__range=[start_date, end_date],
            status='approved'
        )
        
        total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        total_expenses_count = expenses.count()
        avg_expense = total_expenses / total_expenses_count if total_expenses_count > 0 else Decimal('0')
        
        # Expense type breakdown
        expense_types = expenses.values('expense_type').annotate(
            count=Count('id'),
            total=Sum('amount')
        ).order_by('-total')
        
        return {
            'total_expenses': total_expenses,
            'total_expenses_count': total_expenses_count,
            'average_expense': avg_expense,
            'expense_types': list(expense_types)
        }
    
    @staticmethod
    def get_profit_loss(start_date, end_date):
        """
        Get profit and loss statement for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with P&L metrics
        """
        revenue_data = AnalyticsService.get_revenue_overview(start_date, end_date)
        expense_data = AnalyticsService.get_expense_overview(start_date, end_date)
        
        profit = revenue_data['total_revenue'] - expense_data['total_expenses']
        profit_margin = (profit / revenue_data['total_revenue'] * 100) if revenue_data['total_revenue'] > 0 else Decimal('0')
        
        return {
            'revenue': revenue_data['total_revenue'],
            'expenses': expense_data['total_expenses'],
            'profit': profit,
            'profit_margin': profit_margin
        }
    
    @staticmethod
    def get_monthly_revenue(year):
        """
        Get monthly revenue for a given year.
        
        Args:
            year: Year
            
        Returns:
            List of monthly revenue data
        """
        monthly_data = []
        
        for month in range(1, 13):
            start_date = date(year, month, 1)
            end_date = date(year, month, monthrange(year, month)[1])
            
            payments = Payment.objects.filter(
                payment_date__date__range=[start_date, end_date],
                status='completed'
            )
            
            total = payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            monthly_data.append({
                'month': month,
                'month_name': date(year, month, 1).strftime('%B'),
                'revenue': total
            })
        
        return monthly_data
    
    @staticmethod
    def get_monthly_expenses(year):
        """
        Get monthly expenses for a given year.
        
        Args:
            year: Year
            
        Returns:
            List of monthly expense data
        """
        monthly_data = []
        
        for month in range(1, 13):
            start_date = date(year, month, 1)
            end_date = date(year, month, monthrange(year, month)[1])
            
            expenses = Expense.objects.filter(
                expense_date__range=[start_date, end_date],
                status='approved'
            )
            
            total = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            monthly_data.append({
                'month': month,
                'month_name': date(year, month, 1).strftime('%B'),
                'expenses': total
            })
        
        return monthly_data
    
    @staticmethod
    def get_outstanding_invoices():
        """
        Get outstanding invoices summary.
        
        Returns:
            Dictionary with outstanding invoice metrics
        """
        outstanding = Invoice.objects.filter(
            status__in=['draft', 'sent', 'partial']
        )
        
        total_outstanding = outstanding.aggregate(
            total=Sum(F('total_amount') - F('amount_paid'))
        )['total'] or Decimal('0')
        
        overdue = AnalyticsService.get_overdue_invoices()
        total_overdue = overdue.aggregate(
            total=Sum(F('total_amount') - F('amount_paid'))
        )['total'] or Decimal('0')
        
        return {
            'total_outstanding': total_outstanding,
            'total_overdue': total_overdue,
            'outstanding_count': outstanding.count(),
            'overdue_count': overdue.count()
        }
    
    @staticmethod
    def get_overdue_invoices():
        """
        Get overdue invoices.
        
        Returns:
            QuerySet of overdue invoices
        """
        today = date.today()
        return Invoice.objects.filter(
            due_date__lt=today,
            status__in=['draft', 'sent', 'partial']
        )
    
    @staticmethod
    def get_top_services(start_date, end_date, limit=10):
        """
        Get top services by revenue for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            limit: Number of top services to return
            
        Returns:
            List of top services
        """
        from ..models import InvoiceItem
        
        top_services = InvoiceItem.objects.filter(
            invoice__invoice_date__range=[start_date, end_date]
        ).values('description', 'item_type').annotate(
            total=Sum('total'),
            count=Count('id')
        ).order_by('-total')[:limit]
        
        return list(top_services)
    
    @staticmethod
    def get_payment_trends(days=30):
        """
        Get payment trends for the last N days.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of daily payment data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        daily_data = []
        
        for i in range(days):
            current_date = start_date + timedelta(days=i)
            
            payments = Payment.objects.filter(
                payment_date__date=current_date,
                status='completed'
            )
            
            total = payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            daily_data.append({
                'date': current_date.isoformat(),
                'amount': total,
                'count': payments.count()
            })
        
        return daily_data
    
    @staticmethod
    def get_revenue_by_department(start_date, end_date):
        """
        Get revenue breakdown by department/service type.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            List of revenue by department
        """
        from ..models import InvoiceItem
        
        department_revenue = InvoiceItem.objects.filter(
            invoice__invoice_date__range=[start_date, end_date]
        ).values('item_type').annotate(
            total=Sum('total'),
            count=Count('id')
        ).order_by('-total')
        
        return list(department_revenue)
    
    @staticmethod
    def get_collection_rate(start_date, end_date):
        """
        Calculate collection rate for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Collection rate as percentage
        """
        invoices = Invoice.objects.filter(
            invoice_date__range=[start_date, end_date]
        )
        
        total_billed = invoices.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        total_collected = invoices.aggregate(total=Sum('amount_paid'))['total'] or Decimal('0')
        
        collection_rate = (total_collected / total_billed * 100) if total_billed > 0 else Decimal('0')
        
        return {
            'total_billed': total_billed,
            'total_collected': total_collected,
            'collection_rate': collection_rate
        }
