from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import MinValueValidator


class Supplier(models.Model):
    """Supplier for medications."""
    name = models.CharField(_('name'), max_length=200)
    contact_person = models.CharField(_('contact person'), max_length=200, blank=True)
    phone = models.CharField(_('phone'), max_length=20, blank=True)
    email = models.EmailField(_('email'), blank=True)
    address = models.TextField(_('address'), blank=True)
    tax_id = models.CharField(_('tax ID'), max_length=50, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'suppliers'
        verbose_name = _('Supplier')
        verbose_name_plural = _('Suppliers')
        ordering = ['name']

    def __str__(self):
        return self.name


class Medication(models.Model):
    """Medication inventory model."""
    CATEGORY_CHOICES = [
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('ointment', 'Ointment'),
        ('drops', 'Drops'),
        ('inhaler', 'Inhaler'),
        ('cream', 'Cream'),
        ('lotion', 'Lotion'),
        ('spray', 'Spray'),
        ('patch', 'Patch'),
        ('other', 'Other'),
    ]

    name = models.CharField(_('name'), max_length=200)
    generic_name = models.CharField(_('generic name'), max_length=200)
    category = models.CharField(
        _('category'),
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    description = models.TextField(_('description'), blank=True)
    manufacturer = models.CharField(_('manufacturer'), max_length=200)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='medications'
    )
    barcode = models.CharField(_('barcode'), max_length=100, unique=True, blank=True)
    strength = models.CharField(_('strength'), max_length=50, blank=True)
    unit = models.CharField(_('unit'), max_length=20, default='mg')
    stock_quantity = models.IntegerField(_('stock quantity'), default=0, validators=[MinValueValidator(0)])
    minimum_stock = models.IntegerField(_('minimum stock'), default=10, validators=[MinValueValidator(0)])
    reorder_quantity = models.IntegerField(_('reorder quantity'), default=50, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(
        _('unit price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    selling_price = models.DecimalField(
        _('selling price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    expiry_date = models.DateField(_('expiry date'))
    batch_number = models.CharField(_('batch number'), max_length=100)
    storage_conditions = models.TextField(
        _('storage conditions'),
        blank=True
    )
    storage_location = models.CharField(_('storage location'), max_length=100, blank=True)
    is_prescription_required = models.BooleanField(
        _('prescription required'),
        default=True
    )
    is_controlled_substance = models.BooleanField(_('controlled substance'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    total_sales = models.IntegerField(_('total sales'), default=0)
    last_sale_date = models.DateField(_('last sale date'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medications'
        verbose_name = _('Medication')
        verbose_name_plural = _('Medications')
        ordering = ['name']
        indexes = [
            models.Index(fields=['barcode']),
            models.Index(fields=['expiry_date']),
            models.Index(fields=['category']),
            models.Index(fields=['supplier']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.name} ({self.generic_name})"

    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.minimum_stock

    @property
    def is_expired(self):
        return self.expiry_date < timezone.now().date()

    @property
    def is_near_expiry(self, days=30):
        """Check if medication is near expiry within specified days."""
        expiry_threshold = timezone.now().date() + timezone.timedelta(days=days)
        return self.expiry_date <= expiry_threshold and not self.is_expired

    @property
    def stock_value(self):
        """Calculate total stock value."""
        return self.stock_quantity * self.unit_price

    @property
    def potential_revenue(self):
        """Calculate potential revenue from current stock."""
        return self.stock_quantity * self.selling_price

    @property
    def profit_margin(self):
        """Calculate profit margin percentage."""
        if self.unit_price > 0:
            return ((self.selling_price - self.unit_price) / self.unit_price) * 100
        return 0


class Prescription(models.Model):
    """Prescription model."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('dispensed', 'Dispensed'),
        ('partially_dispensed', 'Partially Dispensed'),
        ('cancelled', 'Cancelled'),
        ('on_hold', 'On Hold'),
    ]

    prescription_id = models.CharField(
        _('prescription ID'),
        max_length=30,
        unique=True
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='pharmacy_prescriptions'
    )
    doctor = models.ForeignKey(
        'doctors.Doctor',
        on_delete=models.SET_NULL,
        null=True,
        related_name='pharmacy_prescriptions'
    )
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pharmacy_prescriptions'
    )
    diagnosis = models.TextField(_('diagnosis'), blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    notes = models.TextField(_('notes'), blank=True)
    dispensed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dispensed_prescriptions'
    )
    dispensed_at = models.DateTimeField(
        _('dispensed at'),
        null=True,
        blank=True
    )
    total_amount = models.DecimalField(
        _('total amount'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    discount_amount = models.DecimalField(
        _('discount amount'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    paid_amount = models.DecimalField(
        _('paid amount'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    payment_status = models.CharField(
        _('payment status'),
        max_length=20,
        choices=[('pending', 'Pending'), ('paid', 'Paid'), ('partial', 'Partial')],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'pharmacy_prescriptions'
        verbose_name = _('Prescription')
        verbose_name_plural = _('Prescriptions')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['prescription_id']),
            models.Index(fields=['status']),
            models.Index(fields=['patient']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.prescription_id} - {self.patient}"

    @property
    def total_items(self):
        return self.items.count()

    @property
    def dispensed_items_count(self):
        return self.items.filter(is_dispensed=True).count()


class PrescriptionItem(models.Model):
    """Individual items in a prescription."""
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name='items'
    )
    medication = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='prescription_items'
    )
    dosage = models.CharField(_('dosage'), max_length=100)
    frequency = models.CharField(_('frequency'), max_length=100)
    duration = models.CharField(_('duration'), max_length=100)
    quantity = models.IntegerField(_('quantity'), validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        _('unit price'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    discount = models.DecimalField(
        _('discount'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    total_price = models.DecimalField(
        _('total price'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    instructions = models.TextField(_('instructions'), blank=True)
    is_dispensed = models.BooleanField(_('dispensed'), default=False)
    dispensed_quantity = models.IntegerField(_('dispensed quantity'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'prescription_items'
        verbose_name = _('Prescription Item')
        verbose_name_plural = _('Prescription Items')

    def __str__(self):
        return f"{self.medication.name} - {self.dosage}"

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.medication.selling_price
        self.total_price = (self.unit_price * self.quantity) - self.discount
        super().save(*args, **kwargs)


class InventoryTransaction(models.Model):
    """Inventory transaction tracking."""
    TRANSACTION_TYPE_CHOICES = [
        ('purchase', 'Purchase'),
        ('sale', 'Sale'),
        ('return', 'Return'),
        ('adjustment', 'Adjustment'),
        ('expiry', 'Expiry'),
        ('damage', 'Damage'),
        ('transfer', 'Transfer'),
    ]

    medication = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    transaction_type = models.CharField(
        _('transaction type'),
        max_length=20,
        choices=TRANSACTION_TYPE_CHOICES
    )
    quantity = models.IntegerField(_('quantity'))
    previous_stock = models.IntegerField(_('previous stock'))
    new_stock = models.IntegerField(_('new stock'))
    unit_cost = models.DecimalField(
        _('unit cost'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    total_cost = models.DecimalField(
        _('total cost'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    reference_number = models.CharField(
        _('reference number'),
        max_length=100,
        blank=True
    )
    reference_type = models.CharField(
        _('reference type'),
        max_length=50,
        blank=True
    )  # prescription_id, purchase_order, etc.
    notes = models.TextField(_('notes'), blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='inventory_transactions'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'inventory_transactions'
        verbose_name = _('Inventory Transaction')
        verbose_name_plural = _('Inventory Transactions')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['medication', 'transaction_type']),
            models.Index(fields=['transaction_type', 'created_at']),
            models.Index(fields=['reference_number']),
        ]

    def __str__(self):
        return f"{self.transaction_type} - {self.medication.name} ({self.quantity})"


class PurchaseOrder(models.Model):
    """Purchase order for stocking medications."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('ordered', 'Ordered'),
        ('received', 'Received'),
        ('cancelled', 'Cancelled'),
    ]

    order_number = models.CharField(
        _('order number'),
        max_length=50,
        unique=True
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchase_orders'
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    order_date = models.DateField(_('order date'), default=timezone.now)
    expected_delivery_date = models.DateField(
        _('expected delivery date'),
        null=True,
        blank=True
    )
    actual_delivery_date = models.DateField(
        _('actual delivery date'),
        null=True,
        blank=True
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
    notes = models.TextField(_('notes'), blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_purchase_orders'
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_purchase_orders'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'purchase_orders'
        verbose_name = _('Purchase Order')
        verbose_name_plural = _('Purchase Orders')
        ordering = ['-order_date']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['status']),
            models.Index(fields=['supplier']),
        ]

    def __str__(self):
        return f"{self.order_number} - {self.supplier.name}"


class PurchaseOrderItem(models.Model):
    """Items in a purchase order."""
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )
    medication = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='purchase_order_items'
    )
    quantity_ordered = models.IntegerField(_('quantity ordered'), validators=[MinValueValidator(1)])
    quantity_received = models.IntegerField(_('quantity received'), default=0)
    unit_cost = models.DecimalField(
        _('unit cost'),
        max_digits=10,
        decimal_places=2
    )
    total_cost = models.DecimalField(
        _('total cost'),
        max_digits=12,
        decimal_places=2
    )
    batch_number = models.CharField(_('batch number'), max_length=100, blank=True)
    expiry_date = models.DateField(_('expiry date'), null=True, blank=True)
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        db_table = 'purchase_order_items'
        verbose_name = _('Purchase Order Item')
        verbose_name_plural = _('Purchase Order Items')

    def __str__(self):
        return f"{self.medication.name} - {self.quantity_ordered}"

    @property
    def is_fully_received(self):
        return self.quantity_received >= self.quantity_ordered


class StockAlert(models.Model):
    """Stock alerts for low stock or expiry warnings."""
    ALERT_TYPE_CHOICES = [
        ('low_stock', 'Low Stock'),
        ('out_of_stock', 'Out of Stock'),
        ('near_expiry', 'Near Expiry'),
        ('expired', 'Expired'),
    ]

    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]

    medication = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    alert_type = models.CharField(
        _('alert type'),
        max_length=20,
        choices=ALERT_TYPE_CHOICES
    )
    severity = models.CharField(
        _('severity'),
        max_length=20,
        choices=SEVERITY_CHOICES
    )
    message = models.TextField(_('message'))
    current_stock = models.IntegerField(_('current stock'), null=True, blank=True)
    threshold_value = models.IntegerField(_('threshold value'), null=True, blank=True)
    is_resolved = models.BooleanField(_('resolved'), default=False)
    resolved_at = models.DateTimeField(_('resolved at'), null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_alerts'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_alerts'
        verbose_name = _('Stock Alert')
        verbose_name_plural = _('Stock Alerts')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['medication', 'is_resolved']),
            models.Index(fields=['alert_type', 'is_resolved']),
            models.Index(fields=['severity']),
        ]

    def __str__(self):
        return f"{self.alert_type} - {self.medication.name}"

    def mark_resolved(self, user):
        """Mark alert as resolved."""
        self.is_resolved = True
        self.resolved_at = timezone.now()
        self.resolved_by = user
        self.save(update_fields=['is_resolved', 'resolved_at', 'resolved_by'])
