from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Invoice(models.Model):
    """Invoice model for billing."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    invoice_number = models.CharField(
        _('invoice number'),
        max_length=30,
        unique=True
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='invoices'
    )
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices'
    )
    invoice_date = models.DateField(_('invoice date'))
    due_date = models.DateField(_('due date'))
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    subtotal = models.DecimalField(
        _('subtotal'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    tax_amount = models.DecimalField(
        _('tax amount'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    discount_amount = models.DecimalField(
        _('discount amount'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_amount = models.DecimalField(
        _('total amount'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    amount_paid = models.DecimalField(
        _('amount paid'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'invoices'
        verbose_name = _('Invoice')
        verbose_name_plural = _('Invoices')
        ordering = ['-invoice_date']

    def __str__(self):
        return f"{self.invoice_number} - {self.patient}"

    @property
    def balance_due(self):
        return self.total_amount - self.amount_paid


class InvoiceItem(models.Model):
    """Individual items in an invoice."""
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items'
    )
    description = models.CharField(_('description'), max_length=500)
    quantity = models.IntegerField(_('quantity'), default=1)
    unit_price = models.DecimalField(
        _('unit price'),
        max_digits=10,
        decimal_places=2
    )
    total = models.DecimalField(_('total'), max_digits=12, decimal_places=2)
    item_type = models.CharField(
        _('item type'),
        max_length=50,
        blank=True
    )
    reference_id = models.IntegerField(
        _('reference ID'),
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'invoice_items'
        verbose_name = _('Invoice Item')
        verbose_name_plural = _('Invoice Items')

    def __str__(self):
        return f"{self.description} - {self.total}"


class Payment(models.Model):
    """Payment model for tracking transactions."""
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('insurance', 'Insurance'),
        ('online', 'Online Payment'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    payment_id = models.CharField(
        _('payment ID'),
        max_length=30,
        unique=True
    )
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    payment_method = models.CharField(
        _('payment method'),
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    transaction_id = models.CharField(
        _('transaction ID'),
        max_length=200,
        blank=True
    )
    payment_date = models.DateTimeField(_('payment date'), auto_now_add=True)
    notes = models.TextField(_('notes'), blank=True)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='received_payments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.payment_id} - {self.amount}"


class InsuranceClaim(models.Model):
    """Insurance claim model."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('processing', 'Processing'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('partially_approved', 'Partially Approved'),
    ]

    claim_number = models.CharField(
        _('claim number'),
        max_length=30,
        unique=True
    )
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='insurance_claims'
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='insurance_claims',
        null=True,
        blank=True
    )
    insurance_provider = models.CharField(_('insurance provider'), max_length=200)
    insurance_number = models.CharField(_('insurance number'), max_length=100)
    claim_amount = models.DecimalField(
        _('claim amount'),
        max_digits=12,
        decimal_places=2
    )
    approved_amount = models.DecimalField(
        _('approved amount'),
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    submitted_date = models.DateField(
        _('submitted date'),
        null=True,
        blank=True
    )
    approved_date = models.DateField(
        _('approved date'),
        null=True,
        blank=True
    )
    rejection_reason = models.TextField(
        _('rejection reason'),
        blank=True
    )
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'insurance_claims'
        verbose_name = _('Insurance Claim')
        verbose_name_plural = _('Insurance Claims')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.claim_number} - {self.patient}"


class Expense(models.Model):
    """Expense model for tracking hospital expenses."""
    EXPENSE_TYPE_CHOICES = [
        ('salary', 'Salary'),
        ('utilities', 'Utilities'),
        ('supplies', 'Medical Supplies'),
        ('equipment', 'Equipment'),
        ('maintenance', 'Maintenance'),
        ('rent', 'Rent'),
        ('insurance', 'Insurance'),
        ('marketing', 'Marketing'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('rejected', 'Rejected'),
    ]

    expense_number = models.CharField(
        _('expense number'),
        max_length=30,
        unique=True
    )
    expense_type = models.CharField(
        _('expense type'),
        max_length=20,
        choices=EXPENSE_TYPE_CHOICES
    )
    description = models.TextField(_('description'))
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    category = models.CharField(_('category'), max_length=100, blank=True)
    vendor = models.CharField(_('vendor'), max_length=200, blank=True)
    invoice_reference = models.CharField(
        _('invoice reference'),
        max_length=100,
        blank=True
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    expense_date = models.DateField(_('expense date'))
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_expenses'
    )
    approved_date = models.DateField(_('approved date'), null=True, blank=True)
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'expenses'
        verbose_name = _('Expense')
        verbose_name_plural = _('Expenses')
        ordering = ['-expense_date']

    def __str__(self):
        return f"{self.expense_number} - {self.description}"


class Receipt(models.Model):
    """Receipt model for payment receipts."""
    receipt_number = models.CharField(
        _('receipt number'),
        max_length=30,
        unique=True
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='receipts'
    )
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='receipts'
    )
    receipt_date = models.DateTimeField(_('receipt date'), auto_now_add=True)
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    payment_method = models.CharField(_('payment method'), max_length=50)
    received_from = models.CharField(_('received from'), max_length=200)
    notes = models.TextField(_('notes'), blank=True)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_receipts'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'receipts'
        verbose_name = _('Receipt')
        verbose_name_plural = _('Receipts')
        ordering = ['-receipt_date']

    def __str__(self):
        return f"{self.receipt_number} - {self.amount}"


class Transaction(models.Model):
    """Transaction model for tracking all financial transactions."""
    TRANSACTION_TYPE_CHOICES = [
        ('invoice_payment', 'Invoice Payment'),
        ('expense_payment', 'Expense Payment'),
        ('refund', 'Refund'),
        ('adjustment', 'Adjustment'),
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    transaction_number = models.CharField(
        _('transaction number'),
        max_length=30,
        unique=True
    )
    transaction_type = models.CharField(
        _('transaction type'),
        max_length=20,
        choices=TRANSACTION_TYPE_CHOICES
    )
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    transaction_date = models.DateTimeField(_('transaction date'), auto_now_add=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    reference_number = models.CharField(
        _('reference number'),
        max_length=100,
        blank=True
    )
    description = models.TextField(_('description'))
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions'
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions'
    )
    expense = models.ForeignKey(
        Expense,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions'
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='processed_transactions'
    )
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transactions'
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')
        ordering = ['-transaction_date']

    def __str__(self):
        return f"{self.transaction_number} - {self.amount}"
