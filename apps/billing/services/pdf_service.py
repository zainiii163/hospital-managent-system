"""
PDF generation service for invoices and receipts using reportlab.
"""
from io import BytesIO
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.units import inch
from django.conf import settings


class PDFService:
    """Service class for PDF generation using reportlab."""
    
    @staticmethod
    def generate_invoice_pdf(invoice):
        """
        Generate PDF for an invoice using reportlab.
        
        Args:
            invoice: Invoice instance
            
        Returns:
            PDF as bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#4f46e5'),
            spaceAfter=20
        )
        
        hospital_name = settings.HOSPITAL_NAME if hasattr(settings, 'HOSPITAL_NAME') else 'Hospital Management System'
        hospital_address = settings.HOSPITAL_ADDRESS if hasattr(settings, 'HOSPITAL_ADDRESS') else '123 Hospital Street'
        hospital_phone = settings.HOSPITAL_PHONE if hasattr(settings, 'HOSPITAL_PHONE') else '+1 234 567 890'
        hospital_email = settings.HOSPITAL_EMAIL if hasattr(settings, 'HOSPITAL_EMAIL') else 'info@hospital.com'
        
        # Header
        elements.append(Paragraph(hospital_name, title_style))
        elements.append(Paragraph(hospital_address, styles['Normal']))
        elements.append(Paragraph(f"Phone: {hospital_phone} | Email: {hospital_email}", styles['Normal']))
        elements.append(Paragraph("<hr/>", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Invoice details
        elements.append(Paragraph(f"<b>Invoice #:</b> {invoice.invoice_number}", styles['Normal']))
        elements.append(Paragraph(f"<b>Date:</b> {invoice.invoice_date}", styles['Normal']))
        elements.append(Paragraph(f"<b>Due Date:</b> {invoice.due_date}", styles['Normal']))
        elements.append(Paragraph(f"<b>Status:</b> {invoice.status}", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Items table
        data = [['Description', 'Type', 'Qty', 'Unit Price', 'Total']]
        for item in invoice.items.all():
            data.append([
                item.description,
                item.item_type or '-',
                str(item.quantity),
                f"${item.unit_price}",
                f"${item.total}"
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4f46e5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Paragraph("", styles['Normal']))
        
        # Totals
        elements.append(Paragraph(f"<b>Subtotal:</b> ${invoice.subtotal}", styles['Normal']))
        elements.append(Paragraph(f"<b>Tax:</b> ${invoice.tax_amount}", styles['Normal']))
        elements.append(Paragraph(f"<b>Discount:</b> -${invoice.discount_amount}", styles['Normal']))
        elements.append(Paragraph(f"<b>Total:</b> ${invoice.total_amount}", styles['Normal']))
        elements.append(Paragraph(f"<b>Amount Paid:</b> ${invoice.amount_paid}", styles['Normal']))
        elements.append(Paragraph(f"<b>Balance Due:</b> ${invoice.total_amount - invoice.amount_paid}", styles['Normal']))
        
        doc.build(elements)
        return buffer.getvalue()
    
    @staticmethod
    def generate_receipt_pdf(receipt):
        """
        Generate PDF for a receipt using reportlab.
        
        Args:
            receipt: Receipt instance
            
        Returns:
            PDF as bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#10b981'),
            spaceAfter=20
        )
        
        hospital_name = settings.HOSPITAL_NAME if hasattr(settings, 'HOSPITAL_NAME') else 'Hospital Management System'
        hospital_address = settings.HOSPITAL_ADDRESS if hasattr(settings, 'HOSPITAL_ADDRESS') else '123 Hospital Street'
        hospital_phone = settings.HOSPITAL_PHONE if hasattr(settings, 'HOSPITAL_PHONE') else '+1 234 567 890'
        hospital_email = settings.HOSPITAL_EMAIL if hasattr(settings, 'HOSPITAL_EMAIL') else 'info@hospital.com'
        
        # Header
        elements.append(Paragraph(hospital_name, title_style))
        elements.append(Paragraph(hospital_address, styles['Normal']))
        elements.append(Paragraph(f"Phone: {hospital_phone} | Email: {hospital_email}", styles['Normal']))
        elements.append(Paragraph("<hr/>", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Receipt number
        elements.append(Paragraph(f"<b>RECEIPT #{receipt.receipt_number}</b>", styles['Heading2']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Amount
        amount_style = ParagraphStyle(
            'Amount',
            parent=styles['Heading2'],
            fontSize=36,
            textColor=colors.HexColor('#10b981'),
            spaceAfter=20
        )
        elements.append(Paragraph(f"${receipt.amount}", amount_style))
        elements.append(Paragraph("Payment Received Successfully", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Payment details
        elements.append(Paragraph(f"<b>Payment ID:</b> {receipt.payment.payment_id}", styles['Normal']))
        elements.append(Paragraph(f"<b>Payment Method:</b> {receipt.payment_method}", styles['Normal']))
        elements.append(Paragraph(f"<b>Date:</b> {receipt.receipt_date}", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Invoice details
        elements.append(Paragraph(f"<b>Invoice #:</b> {receipt.invoice.invoice_number}", styles['Normal']))
        elements.append(Paragraph(f"<b>Invoice Total:</b> ${receipt.invoice.total_amount}", styles['Normal']))
        elements.append(Paragraph(f"<b>Amount Paid:</b> ${receipt.amount}", styles['Normal']))
        elements.append(Paragraph(f"<b>Remaining Balance:</b> ${receipt.invoice.total_amount - receipt.amount_paid}", styles['Normal']))
        
        doc.build(elements)
        return buffer.getvalue()
    
    @staticmethod
    def download_invoice_pdf(invoice):
        """
        Generate and return invoice PDF as HTTP response.
        
        Args:
            invoice: Invoice instance
            
        Returns:
            HttpResponse with PDF
        """
        pdf = PDFService.generate_invoice_pdf(invoice)
        
        if pdf:
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
            response.write(pdf)
            return response
        
        return HttpResponse('Error generating PDF', status=400)
    
    @staticmethod
    def download_receipt_pdf(receipt):
        """
        Generate and return receipt PDF as HTTP response.
        
        Args:
            receipt: Receipt instance
            
        Returns:
            HttpResponse with PDF
        """
        pdf = PDFService.generate_receipt_pdf(receipt)
        
        if pdf:
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="receipt_{receipt.receipt_number}.pdf"'
            response.write(pdf)
            return response
        
        return HttpResponse('Error generating PDF', status=400)
