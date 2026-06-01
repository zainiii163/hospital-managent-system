"""
Billing service for handling billing business logic.
"""
from django.db import transaction
from django.utils import timezone
from django.db import models
from decimal import Decimal
import uuid
from datetime import date, timedelta
from ..models import Invoice, InvoiceItem, Payment, Expense, Receipt, Transaction


class BillingService:
    """Service class for billing operations."""
    
    @staticmethod
    def generate_invoice_number():
        """Generate a unique invoice number."""
        prefix = f"INV-{date.today().strftime('%Y%m')}"
        last_invoice = Invoice.objects.filter(
            invoice_number__startswith=prefix
        ).order_by('-invoice_number').first()
        
        if last_invoice:
            last_num = int(last_invoice.invoice_number.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    def generate_payment_id():
        """Generate a unique payment ID."""
        prefix = f"PAY-{date.today().strftime('%Y%m')}"
        last_payment = Payment.objects.filter(
            payment_id__startswith=prefix
        ).order_by('-payment_id').first()
        
        if last_payment:
            last_num = int(last_payment.payment_id.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    def generate_expense_number():
        """Generate a unique expense number."""
        prefix = f"EXP-{date.today().strftime('%Y%m')}"
        last_expense = Expense.objects.filter(
            expense_number__startswith=prefix
        ).order_by('-expense_number').first()
        
        if last_expense:
            last_num = int(last_expense.expense_number.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    def generate_receipt_number():
        """Generate a unique receipt number."""
        prefix = f"RCP-{date.today().strftime('%Y%m')}"
        last_receipt = Receipt.objects.filter(
            receipt_number__startswith=prefix
        ).order_by('-receipt_number').first()
        
        if last_receipt:
            last_num = int(last_receipt.receipt_number.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    def generate_transaction_number():
        """Generate a unique transaction number."""
        prefix = f"TXN-{date.today().strftime('%Y%m')}"
        last_transaction = Transaction.objects.filter(
            transaction_number__startswith=prefix
        ).order_by('-transaction_number').first()
        
        if last_transaction:
            last_num = int(last_transaction.transaction_number.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    @transaction.atomic
    def create_invoice(patient, invoice_data, items_data):
        """
        Create a new invoice with items.
        
        Args:
            patient: Patient instance
            invoice_data: Dictionary with invoice fields
            items_data: List of dictionaries with item fields
            
        Returns:
            Invoice instance
        """
        invoice_number = BillingService.generate_invoice_number()
        
        # Calculate totals
        subtotal = Decimal('0')
        for item in items_data:
            item_total = Decimal(str(item['quantity'])) * Decimal(str(item['unit_price']))
            item['total'] = item_total
            subtotal += item_total
        
        tax_amount = subtotal * Decimal(str(invoice_data.get('tax_rate', 0))) / Decimal('100')
        discount_amount = Decimal(str(invoice_data.get('discount_amount', 0)))
        total_amount = subtotal + tax_amount - discount_amount
        
        invoice = Invoice.objects.create(
            invoice_number=invoice_number,
            patient=patient,
            appointment=invoice_data.get('appointment'),
            invoice_date=invoice_data.get('invoice_date', date.today()),
            due_date=invoice_data.get('due_date', date.today() + timedelta(days=30)),
            status='draft',
            subtotal=subtotal,
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            total_amount=total_amount,
            amount_paid=Decimal('0'),
            notes=invoice_data.get('notes', '')
        )
        
        # Create invoice items
        for item_data in items_data:
            InvoiceItem.objects.create(
                invoice=invoice,
                description=item_data['description'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                total=item_data['total'],
                item_type=item_data.get('item_type', ''),
                reference_id=item_data.get('reference_id')
            )
        
        return invoice
    
    @staticmethod
    @transaction.atomic
    def process_payment(invoice, amount, payment_method, user, transaction_id=None, notes=None):
        """
        Process a payment for an invoice.
        
        Args:
            invoice: Invoice instance
            amount: Payment amount
            payment_method: Payment method
            user: User processing the payment
            transaction_id: Optional transaction ID
            notes: Optional notes
            
        Returns:
            Payment instance
        """
        payment_id = BillingService.generate_payment_id()
        
        payment = Payment.objects.create(
            payment_id=payment_id,
            invoice=invoice,
            amount=amount,
            payment_method=payment_method,
            status='completed',
            transaction_id=transaction_id or '',
            notes=notes or '',
            received_by=user
        )
        
        # Update invoice
        invoice.amount_paid += amount
        if invoice.amount_paid >= invoice.total_amount:
            invoice.status = 'paid'
        elif invoice.amount_paid > 0:
            invoice.status = 'partial'
        invoice.save()
        
        # Create transaction record
        transaction = Transaction.objects.create(
            transaction_number=BillingService.generate_transaction_number(),
            transaction_type='invoice_payment',
            amount=amount,
            status='completed',
            reference_number=payment_id,
            description=f'Payment for invoice {invoice.invoice_number}',
            invoice=invoice,
            payment=payment,
            processed_by=user
        )
        
        return payment
    
    @staticmethod
    @transaction.atomic
    def generate_receipt(payment, received_from, user):
        """
        Generate a receipt for a payment.
        
        Args:
            payment: Payment instance
            received_from: Name of the person who paid
            user: User generating the receipt
            
        Returns:
            Receipt instance
        """
        receipt_number = BillingService.generate_receipt_number()
        
        receipt = Receipt.objects.create(
            receipt_number=receipt_number,
            payment=payment,
            invoice=payment.invoice,
            amount=payment.amount,
            payment_method=payment.payment_method,
            received_from=received_from,
            notes='',
            generated_by=user
        )
        
        return receipt
    
    @staticmethod
    @transaction.atomic
    def create_expense(expense_data, user):
        """
        Create a new expense record.
        
        Args:
            expense_data: Dictionary with expense fields
            user: User creating the expense
            
        Returns:
            Expense instance
        """
        expense_number = BillingService.generate_expense_number()
        
        expense = Expense.objects.create(
            expense_number=expense_number,
            expense_type=expense_data['expense_type'],
            description=expense_data['description'],
            amount=expense_data['amount'],
            category=expense_data.get('category', ''),
            vendor=expense_data.get('vendor', ''),
            invoice_reference=expense_data.get('invoice_reference', ''),
            status='pending',
            expense_date=expense_data.get('expense_date', date.today()),
            notes=expense_data.get('notes', '')
        )
        
        # Create transaction record
        transaction = Transaction.objects.create(
            transaction_number=BillingService.generate_transaction_number(),
            transaction_type='expense_payment',
            amount=expense.amount,
            status='pending',
            reference_number=expense_number,
            description=f'Expense: {expense.description}',
            expense=expense,
            processed_by=user
        )
        
        return expense
    
    @staticmethod
    @transaction.atomic
    def approve_expense(expense, user):
        """
        Approve an expense.
        
        Args:
            expense: Expense instance
            user: User approving the expense
            
        Returns:
            Expense instance
        """
        expense.status = 'approved'
        expense.approved_by = user
        expense.approved_date = date.today()
        expense.save()
        
        # Update transaction status
        transaction = expense.transactions.first()
        if transaction:
            transaction.status = 'completed'
            transaction.processed_by = user
            transaction.save()
        
        return expense
    
    @staticmethod
    def get_overdue_invoices():
        """Get all overdue invoices."""
        today = date.today()
        return Invoice.objects.filter(
            due_date__lt=today,
            status__in=['draft', 'sent', 'partial']
        )
    
    @staticmethod
    def get_revenue_summary(start_date, end_date):
        """
        Get revenue summary for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with revenue summary
        """
        payments = Payment.objects.filter(
            payment_date__date__range=[start_date, end_date],
            status='completed'
        )
        
        total_revenue = payments.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
        
        return {
            'total_revenue': total_revenue,
            'total_payments': payments.count(),
            'average_payment': total_revenue / payments.count() if payments.count() > 0 else Decimal('0')
        }
    
    @staticmethod
    def get_expense_summary(start_date, end_date):
        """
        Get expense summary for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with expense summary
        """
        expenses = Expense.objects.filter(
            expense_date__range=[start_date, end_date],
            status='approved'
        )
        
        total_expenses = expenses.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
        
        return {
            'total_expenses': total_expenses,
            'total_expenses_count': expenses.count(),
            'average_expense': total_expenses / expenses.count() if expenses.count() > 0 else Decimal('0')
        }
