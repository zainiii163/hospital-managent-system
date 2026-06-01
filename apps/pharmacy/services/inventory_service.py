from django.db import transaction
from django.utils import timezone
from django.db.models import Sum, Q, F
from ..models import Medication, InventoryTransaction, PurchaseOrder, PurchaseOrderItem


class InventoryService:
    """Service for managing pharmacy inventory operations."""

    @staticmethod
    def add_stock(medication_id, quantity, unit_cost, reference_number=None, 
                  reference_type=None, performed_by=None, notes=None):
        """
        Add stock to medication inventory.
        
        Args:
            medication_id: ID of the medication
            quantity: Quantity to add
            unit_cost: Cost per unit
            reference_number: Reference number for the transaction
            reference_type: Type of reference (purchase_order, adjustment, etc.)
            performed_by: User performing the action
            notes: Additional notes
            
        Returns:
            InventoryTransaction object
        """
        medication = Medication.objects.get(id=medication_id)
        previous_stock = medication.stock_quantity
        new_stock = previous_stock + quantity
        total_cost = unit_cost * quantity

        with transaction.atomic():
            # Update medication stock
            medication.stock_quantity = new_stock
            medication.save(update_fields=['stock_quantity', 'updated_at'])

            # Create inventory transaction
            transaction_record = InventoryTransaction.objects.create(
                medication=medication,
                transaction_type='purchase',
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                unit_cost=unit_cost,
                total_cost=total_cost,
                reference_number=reference_number,
                reference_type=reference_type,
                notes=notes,
                performed_by=performed_by
            )

        return transaction_record

    @staticmethod
    def remove_stock(medication_id, quantity, reference_number=None,
                     reference_type=None, performed_by=None, notes=None):
        """
        Remove stock from medication inventory.
        
        Args:
            medication_id: ID of the medication
            quantity: Quantity to remove
            reference_number: Reference number for the transaction
            reference_type: Type of reference (sale, return, etc.)
            performed_by: User performing the action
            notes: Additional notes
            
        Returns:
            InventoryTransaction object
        """
        medication = Medication.objects.get(id=medication_id)
        previous_stock = medication.stock_quantity

        if previous_stock < quantity:
            raise ValueError(f"Insufficient stock. Available: {previous_stock}, Requested: {quantity}")

        new_stock = previous_stock - quantity

        with transaction.atomic():
            # Update medication stock
            medication.stock_quantity = new_stock
            medication.total_sales += quantity
            medication.last_sale_date = timezone.now().date()
            medication.save(update_fields=['stock_quantity', 'total_sales', 'last_sale_date', 'updated_at'])

            # Create inventory transaction
            transaction_record = InventoryTransaction.objects.create(
                medication=medication,
                transaction_type='sale',
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                unit_cost=medication.unit_price,
                total_cost=medication.unit_price * quantity,
                reference_number=reference_number,
                reference_type=reference_type,
                notes=notes,
                performed_by=performed_by
            )

        return transaction_record

    @staticmethod
    def adjust_stock(medication_id, quantity, adjustment_type, performed_by=None, notes=None):
        """
        Adjust stock for medication (positive or negative adjustment).
        
        Args:
            medication_id: ID of the medication
            quantity: Quantity to adjust (absolute value)
            adjustment_type: Type of adjustment ('add' or 'remove')
            performed_by: User performing the action
            notes: Additional notes
            
        Returns:
            InventoryTransaction object
        """
        medication = Medication.objects.get(id=medication_id)
        previous_stock = medication.stock_quantity

        if adjustment_type == 'add':
            new_stock = previous_stock + quantity
            actual_quantity = quantity
        else:
            if previous_stock < quantity:
                raise ValueError(f"Insufficient stock for adjustment. Available: {previous_stock}, Requested: {quantity}")
            new_stock = previous_stock - quantity
            actual_quantity = -quantity

        with transaction.atomic():
            medication.stock_quantity = new_stock
            medication.save(update_fields=['stock_quantity', 'updated_at'])

            transaction_record = InventoryTransaction.objects.create(
                medication=medication,
                transaction_type='adjustment',
                quantity=actual_quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                unit_cost=medication.unit_price,
                total_cost=medication.unit_price * abs(actual_quantity),
                notes=notes,
                performed_by=performed_by
            )

        return transaction_record

    @staticmethod
    def get_low_stock_medications():
        """Get all medications with low stock."""
        return Medication.objects.filter(
            stock_quantity__lte=F('minimum_stock'),
            is_active=True
        ).select_related('supplier')

    @staticmethod
    def get_expired_medications():
        """Get all expired medications."""
        return Medication.objects.filter(
            expiry_date__lt=timezone.now().date(),
            is_active=True
        ).select_related('supplier')

    @staticmethod
    def get_near_expiry_medications(days=30):
        """Get medications near expiry within specified days."""
        expiry_threshold = timezone.now().date() + timezone.timedelta(days=days)
        return Medication.objects.filter(
            expiry_date__lte=expiry_threshold,
            expiry_date__gte=timezone.now().date(),
            is_active=True
        ).select_related('supplier')

    @staticmethod
    def get_out_of_stock_medications():
        """Get all out of stock medications."""
        return Medication.objects.filter(
            stock_quantity=0,
            is_active=True
        ).select_related('supplier')

    @staticmethod
    def calculate_total_inventory_value():
        """Calculate total value of all inventory."""
        result = Medication.objects.filter(is_active=True).aggregate(
            total_value=Sum(F('stock_quantity') * F('unit_price'))
        )
        return result['total_value'] or 0

    @staticmethod
    def calculate_potential_revenue():
        """Calculate potential revenue from current stock."""
        result = Medication.objects.filter(is_active=True).aggregate(
            potential_revenue=Sum(F('stock_quantity') * F('selling_price'))
        )
        return result['potential_revenue'] or 0

    @staticmethod
    def get_stock_summary():
        """Get summary statistics for inventory."""
        total_medications = Medication.objects.filter(is_active=True).count()
        low_stock_count = Medication.objects.filter(
            stock_quantity__lte=F('minimum_stock'),
            is_active=True
        ).count()
        out_of_stock_count = Medication.objects.filter(
            stock_quantity=0,
            is_active=True
        ).count()
        expired_count = Medication.objects.filter(
            expiry_date__lt=timezone.now().date(),
            is_active=True
        ).count()
        near_expiry_count = Medication.objects.filter(
            expiry_date__lte=timezone.now().date() + timezone.timedelta(days=30),
            expiry_date__gte=timezone.now().date(),
            is_active=True
        ).count()

        return {
            'total_medications': total_medications,
            'low_stock_count': low_stock_count,
            'out_of_stock_count': out_of_stock_count,
            'expired_count': expired_count,
            'near_expiry_count': near_expiry_count,
            'total_inventory_value': InventoryService.calculate_total_inventory_value(),
            'potential_revenue': InventoryService.calculate_potential_revenue(),
        }

    @staticmethod
    def create_purchase_order(supplier_id, items_data, created_by, notes=None):
        """
        Create a new purchase order.
        
        Args:
            supplier_id: ID of the supplier
            items_data: List of dicts with medication_id, quantity, unit_cost
            created_by: User creating the order
            notes: Additional notes
            
        Returns:
            PurchaseOrder object
        """
        from ..utils import generate_order_number

        with transaction.atomic():
            purchase_order = PurchaseOrder.objects.create(
                order_number=generate_order_number(),
                supplier_id=supplier_id,
                notes=notes,
                created_by=created_by
            )

            subtotal = 0
            for item_data in items_data:
                item = PurchaseOrderItem.objects.create(
                    purchase_order=purchase_order,
                    medication_id=item_data['medication_id'],
                    quantity_ordered=item_data['quantity'],
                    unit_cost=item_data['unit_cost'],
                    total_cost=item_data['quantity'] * item_data['unit_cost']
                )
                subtotal += item.total_cost

            purchase_order.subtotal = subtotal
            purchase_order.tax_amount = subtotal * 0.1  # 10% tax
            purchase_order.total_amount = subtotal + purchase_order.tax_amount
            purchase_order.save()

        return purchase_order

    @staticmethod
    def receive_purchase_order(purchase_order_id, received_items_data, performed_by):
        """
        Receive items from a purchase order.
        
        Args:
            purchase_order_id: ID of the purchase order
            received_items_data: List of dicts with item_id, quantity_received, batch_number, expiry_date
            performed_by: User performing the action
            
        Returns:
            PurchaseOrder object
        """
        with transaction.atomic():
            purchase_order = PurchaseOrder.objects.get(id=purchase_order_id)
            
            for item_data in received_items_data:
                item = PurchaseOrderItem.objects.get(id=item_data['item_id'])
                quantity_to_receive = item_data['quantity_received']
                
                # Update purchase order item
                item.quantity_received += quantity_to_receive
                item.batch_number = item_data.get('batch_number', '')
                item.expiry_date = item_data.get('expiry_date')
                item.save()

                # Add stock to inventory
                InventoryService.add_stock(
                    medication_id=item.medication_id,
                    quantity=quantity_to_receive,
                    unit_cost=item.unit_cost,
                    reference_number=purchase_order.order_number,
                    reference_type='purchase_order',
                    performed_by=performed_by,
                    notes=f"Received from PO {purchase_order.order_number}"
                )

            # Check if all items are received
            all_received = all(
                item.is_fully_received for item in purchase_order.items.all()
            )
            
            if all_received:
                purchase_order.status = 'received'
                purchase_order.actual_delivery_date = timezone.now().date()
            else:
                purchase_order.status = 'ordered'
            
            purchase_order.save()

        return purchase_order
