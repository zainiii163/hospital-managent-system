"""
Celery tasks for background processing of medical reports.
"""
import logging
import time
import os
from celery import shared_task
from django.conf import settings
from .models import AIMedicalReport, AIReportAnalysis
from .services.ocr_service import OCRService
from .services.report_analysis_service import ReportAnalysisService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_ai_medical_report(self, report_id):
    """
    Process a medical report: OCR extraction and AI analysis.
    
    Args:
        report_id: ID of the AIMedicalReport to process
    """
    try:
        # Get the report
        report = AIMedicalReport.objects.get(id=report_id)
        
        # Update status to processing
        report.status = 'processing'
        report.save()
        
        # Get file path
        file_path = report.file.path
        
        # Step 1: OCR Extraction
        logger.info(f"Starting OCR extraction for report {report_id}")
        ocr_service = OCRService()
        ocr_result = ocr_service.extract_text(file_path, report.file_type)
        
        if not ocr_result['success']:
            report.status = 'failed'
            report.error_message = f"OCR extraction failed: {ocr_result.get('error', 'Unknown error')}"
            report.save()
            logger.error(f"OCR extraction failed for report {report_id}")
            return {'status': 'failed', 'error': report.error_message}
        
        # Save extracted text
        report.extracted_text = ocr_result['text']
        report.save()
        
        # Step 2: AI Analysis
        logger.info(f"Starting AI analysis for report {report_id}")
        analysis_service = ReportAnalysisService()
        analysis_start = time.time()
        
        analysis_result = analysis_service.analyze_report(
            ocr_result['text'],
            report.report_type
        )
        
        processing_time = int((time.time() - analysis_start) * 1000)
        
        if not analysis_result['success']:
            report.status = 'failed'
            report.error_message = f"AI analysis failed: {analysis_result.get('error', 'Unknown error')}"
            report.save()
            logger.error(f"AI analysis failed for report {report_id}")
            return {'status': 'failed', 'error': report.error_message}
        
        # Calculate confidence score
        confidence_score = analysis_service.calculate_confidence_score(analysis_result)
        
        # Create analysis record
        AIReportAnalysis.objects.create(
            report=report,
            summary=analysis_result.get('summary', ''),
            patient_friendly_explanation=analysis_result.get('patient_friendly_explanation', ''),
            abnormal_values=analysis_result.get('abnormal_values', []),
            normal_values=analysis_result.get('normal_values', []),
            recommendations=analysis_result.get('recommendations', ''),
            follow_up_actions=analysis_result.get('follow_up_actions', []),
            confidence_score=confidence_score,
            processing_time_ms=processing_time,
            ai_model_used=settings.AI_MODEL
        )
        
        # Update report status
        report.status = 'completed'
        report.save()
        
        logger.info(f"Successfully processed report {report_id}")
        return {
            'status': 'completed',
            'report_id': report_id,
            'processing_time_ms': processing_time,
            'confidence_score': confidence_score
        }
        
    except AIMedicalReport.DoesNotExist:
        logger.error(f"Report {report_id} not found")
        return {'status': 'failed', 'error': 'Report not found'}
        
    except Exception as e:
        logger.error(f"Error processing report {report_id}: {str(e)}")
        
        # Update report status if it exists
        try:
            report = AIMedicalReport.objects.get(id=report_id)
            report.status = 'failed'
            report.error_message = str(e)
            report.save()
        except AIMedicalReport.DoesNotExist:
            pass
        
        # Retry with exponential backoff
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying report {report_id}, attempt {self.request.retries + 1}")
            raise self.retry(exc=e, countdown=2 ** self.request.retries * 60)
        
        return {'status': 'failed', 'error': str(e)}


@shared_task
def cleanup_old_reports(days_old=90):
    """
    Delete old medical reports and their files.
    
    Args:
        days_old: Age in days after which to delete reports
    """
    from django.utils import timezone
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=days_old)
    
    old_reports = AIMedicalReport.objects.filter(
        created_at__lt=cutoff_date,
        status='completed'
    )
    
    deleted_count = 0
    for report in old_reports:
        try:
            # Delete file from storage
            if report.file and os.path.exists(report.file.path):
                os.remove(report.file.path)
            
            # Delete database record
            report.delete()
            deleted_count += 1
            
        except Exception as e:
            logger.error(f"Error deleting report {report.id}: {str(e)}")
    
    logger.info(f"Deleted {deleted_count} old reports")
    return {'deleted_count': deleted_count}


@shared_task
def reanalyze_report(report_id):
    """
    Re-analyze a completed report with updated AI model.
    
    Args:
        report_id: ID of the AIMedicalReport to re-analyze
    """
    try:
        report = AIMedicalReport.objects.get(id=report_id)
        
        # Delete existing analysis
        AIReportAnalysis.objects.filter(report=report).delete()
        
        # Reset status and reprocess
        report.status = 'uploaded'
        report.error_message = ''
        report.save()
        
        # Trigger processing
        process_ai_medical_report.delay(report_id)
        
        return {'status': 'reanalysis_started', 'report_id': report_id}
        
    except AIMedicalReport.DoesNotExist:
        logger.error(f"Report {report_id} not found for re-analysis")
        return {'status': 'failed', 'error': 'Report not found'}
    except Exception as e:
        logger.error(f"Error re-analyzing report {report_id}: {str(e)}")
        return {'status': 'failed', 'error': str(e)}
