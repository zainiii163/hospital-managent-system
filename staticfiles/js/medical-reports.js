// Medical Report Analyzer - JavaScript

class MedicalReportAnalyzer {
    constructor() {
        this.apiBaseUrl = '/api/ai-services/api/';
        this.reports = [];
        this.currentReport = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadPatients();
        this.loadReports();
        this.startPolling();
    }

    bindEvents() {
        // Upload form
        document.getElementById('uploadForm').addEventListener('submit', (e) => this.handleUpload(e));
        
        // File upload area
        const uploadArea = document.getElementById('uploadArea');
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#667eea';
            uploadArea.style.background = 'rgba(102, 126, 234, 0.1)';
        });
        
        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '';
            uploadArea.style.background = '';
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '';
            uploadArea.style.background = '';
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                document.getElementById('reportFile').files = files;
            }
        });
        
        // Filters
        document.getElementById('filterType').addEventListener('change', () => this.loadReports());
        document.getElementById('filterStatus').addEventListener('change', () => this.loadReports());
        document.getElementById('searchInput').addEventListener('input', (e) => {
            clearTimeout(this.searchTimeout);
            this.searchTimeout = setTimeout(() => this.loadReports(), 300);
        });
        
        // Refresh button
        document.getElementById('refreshBtn').addEventListener('click', () => this.loadReports());
        
        // Download button
        document.getElementById('downloadReportBtn').addEventListener('click', () => this.downloadReport());
    }

    async loadPatients() {
        try {
            const response = await fetch('/api/patients/api/patients/');
            const data = await response.json();
            
            const select = document.getElementById('patientSelect');
            select.innerHTML = '<option value="">Select Patient</option>';
            
            if (data.results) {
                data.results.forEach(patient => {
                    const option = document.createElement('option');
                    option.value = patient.id;
                    option.textContent = `${patient.user.first_name} ${patient.user.last_name}`;
                    select.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error loading patients:', error);
        }
    }

    async loadReports() {
        try {
            const filterType = document.getElementById('filterType').value;
            const filterStatus = document.getElementById('filterStatus').value;
            const searchQuery = document.getElementById('searchInput').value;
            
            let url = `${this.apiBaseUrl}reports/`;
            const params = new URLSearchParams();
            
            if (filterType) params.append('report_type', filterType);
            if (filterStatus) params.append('status', filterStatus);
            if (searchQuery) params.append('search', searchQuery);
            
            if (params.toString()) {
                url += `?${params.toString()}`;
            }
            
            const response = await fetch(url);
            const data = await response.json();
            
            this.reports = data.results || data;
            this.renderReports();
            this.updateStats();
        } catch (error) {
            console.error('Error loading reports:', error);
        }
    }

    renderReports() {
        const container = document.getElementById('reportsContainer');
        const emptyState = document.getElementById('emptyState');
        
        if (this.reports.length === 0) {
            container.innerHTML = '';
            emptyState.style.display = 'block';
            return;
        }
        
        emptyState.style.display = 'none';
        container.innerHTML = this.reports.map(report => this.createReportCard(report)).join('');
        
        // Add click handlers
        container.querySelectorAll('.report-card').forEach(card => {
            card.addEventListener('click', () => {
                const reportId = card.dataset.reportId;
                this.viewReport(reportId);
            });
        });
    }

    createReportCard(report) {
        const statusClass = `status-${report.status}`;
        const statusIcon = this.getStatusIcon(report.status);
        const fileTypeIcon = report.file_type === 'pdf' ? 'fa-file-pdf' : 'fa-file-image';
        
        return `
            <div class="col-md-6 col-lg-4">
                <div class="report-card" data-report-id="${report.id}" style="cursor: pointer;">
                    <div class="report-card-header">
                        <div>
                            <i class="fas ${fileTypeIcon} me-2"></i>
                            <strong>${this.truncateText(report.file_name, 25)}</strong>
                        </div>
                        <span class="report-status ${statusClass}">
                            ${statusIcon} ${report.status}
                        </span>
                    </div>
                    <div class="report-card-body">
                        <p class="mb-2">
                            <i class="fas fa-user me-2 text-muted"></i>
                            ${report.patient_name || 'Unknown Patient'}
                        </p>
                        <p class="mb-2">
                            <i class="fas fa-tag me-2 text-muted"></i>
                            ${this.formatReportType(report.report_type)}
                        </p>
                        <p class="mb-0">
                            <i class="fas fa-calendar me-2 text-muted"></i>
                            ${this.formatDate(report.created_at)}
                        </p>
                    </div>
                </div>
            </div>
        `;
    }

    async handleUpload(e) {
        e.preventDefault();
        
        const form = e.target;
        const formData = new FormData(form);
        
        const uploadBtn = document.getElementById('uploadBtn');
        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Uploading...';
        
        try {
            const response = await fetch(`${this.apiBaseUrl}reports/upload/`, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // Show processing modal
                this.showProcessingModal();
                
                // Poll for completion
                this.pollReportStatus(data.report_id);
                
                form.reset();
            } else {
                this.showError(data.error || 'Upload failed');
            }
        } catch (error) {
            this.showError('Upload failed: ' + error.message);
        } finally {
            uploadBtn.disabled = false;
            uploadBtn.innerHTML = '<i class="fas fa-upload me-2"></i>Upload & Analyze';
        }
    }

    async pollReportStatus(reportId) {
        const maxAttempts = 60; // 5 minutes max
        let attempts = 0;
        
        const poll = async () => {
            if (attempts >= maxAttempts) {
                this.hideProcessingModal();
                this.showError('Report processing timed out');
                return;
            }
            
            try {
                const response = await fetch(`${this.apiBaseUrl}reports/${reportId}/`);
                const report = await response.json();
                
                if (report.status === 'completed') {
                    this.hideProcessingModal();
                    this.loadReports();
                    this.viewReport(reportId);
                } else if (report.status === 'failed') {
                    this.hideProcessingModal();
                    this.showError('Report processing failed: ' + (report.error_message || 'Unknown error'));
                    this.loadReports();
                } else {
                    attempts++;
                    setTimeout(poll, 5000); // Poll every 5 seconds
                }
            } catch (error) {
                attempts++;
                setTimeout(poll, 5000);
            }
        };
        
        poll();
    }

    async viewReport(reportId) {
        try {
            const response = await fetch(`${this.apiBaseUrl}reports/${reportId}/analysis/`);
            
            if (response.status === 404) {
                this.showError('Analysis not available yet');
                return;
            }
            
            const analysis = await response.json();
            this.currentReport = analysis;
            
            document.getElementById('reportModalTitle').textContent = analysis.report_file_name;
            document.getElementById('reportModalBody').innerHTML = this.createAnalysisContent(analysis);
            
            const modal = new bootstrap.Modal(document.getElementById('reportModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading analysis:', error);
            this.showError('Failed to load analysis');
        }
    }

    createAnalysisContent(analysis) {
        const confidenceClass = this.getConfidenceClass(analysis.confidence_score);
        
        return `
            <div class="analysis-section">
                <h6><i class="fas fa-chart-line me-2"></i>Summary</h6>
                <p>${analysis.summary}</p>
            </div>
            
            <div class="analysis-section">
                <h6><i class="fas fa-user-md me-2"></i>Patient-Friendly Explanation</h6>
                <p>${analysis.patient_friendly_explanation}</p>
            </div>
            
            ${analysis.abnormal_values && analysis.abnormal_values.length > 0 ? `
                <div class="analysis-section">
                    <h6><i class="fas fa-exclamation-triangle me-2 text-danger"></i>Abnormal Values</h6>
                    ${analysis.abnormal_values.map(value => `
                        <div class="abnormal-value">
                            <strong>${value.test_name}</strong>
                            <div class="d-flex justify-content-between mt-1">
                                <span>Your Value: <span class="severity-${value.severity}">${value.patient_value}</span></span>
                                <span>Normal: ${value.normal_range}</span>
                            </div>
                            <small class="text-muted">${value.meaning}</small>
                        </div>
                    `).join('')}
                </div>
            ` : ''}
            
            ${analysis.normal_values && analysis.normal_values.length > 0 ? `
                <div class="analysis-section">
                    <h6><i class="fas fa-check-circle me-2 text-success"></i>Normal Values</h6>
                    ${analysis.normal_values.map(value => `
                        <div class="normal-value">
                            <strong>${value.test_name}</strong>
                            <div class="d-flex justify-content-between mt-1">
                                <span>Your Value: ${value.patient_value}</span>
                                <span>Normal: ${value.normal_range}</span>
                            </div>
                        </div>
                    `).join('')}
                </div>
            ` : ''}
            
            ${analysis.recommendations ? `
                <div class="analysis-section">
                    <h6><i class="fas fa-lightbulb me-2"></i>Recommendations</h6>
                    <p>${analysis.recommendations}</p>
                </div>
            ` : ''}
            
            ${analysis.follow_up_actions && analysis.follow_up_actions.length > 0 ? `
                <div class="analysis-section">
                    <h6><i class="fas fa-tasks me-2"></i>Follow-Up Actions</h6>
                    <ul class="mb-0">
                        ${analysis.follow_up_actions.map(action => `<li>${action}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
            
            <div class="analysis-section">
                <h6><i class="fas fa-info-circle me-2"></i>Analysis Details</h6>
                <div class="row">
                    <div class="col-md-4">
                        <strong>Confidence:</strong>
                        <span class="confidence-badge ${confidenceClass} ms-2">
                            ${(analysis.confidence_score * 100).toFixed(0)}%
                        </span>
                    </div>
                    <div class="col-md-4">
                        <strong>Processing Time:</strong>
                        <span class="ms-2">${analysis.processing_time_ms}ms</span>
                    </div>
                    <div class="col-md-4">
                        <strong>AI Model:</strong>
                        <span class="ms-2">${analysis.ai_model_used}</span>
                    </div>
                </div>
            </div>
            
            <div class="alert alert-warning">
                <i class="fas fa-exclamation-circle me-2"></i>
                <strong>Disclaimer:</strong> This analysis is AI-generated and should be reviewed by a qualified healthcare professional. Always consult your doctor for medical advice.
            </div>
        `;
    }

    async downloadReport() {
        if (!this.currentReport) return;
        
        const content = this.createTextReport(this.currentReport);
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = `${this.currentReport.report_file_name}_analysis.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    createTextReport(analysis) {
        return `
MEDICAL REPORT ANALYSIS
========================
Report: ${analysis.report_file_name}
Date: ${new Date().toLocaleString()}
AI Model: ${analysis.ai_model_used}

SUMMARY
-------
${analysis.summary}

PATIENT-FRIENDLY EXPLANATION
----------------------------
${analysis.patient_friendly_explanation}

ABNORMAL VALUES
---------------
${analysis.abnormal_values.map(v => `- ${v.test_name}: ${v.patient_value} (Normal: ${v.normal_range}) - ${v.meaning}`).join('\n')}

NORMAL VALUES
-------------
${analysis.normal_values.map(v => `- ${v.test_name}: ${v.patient_value} (Normal: ${v.normal_range})`).join('\n')}

RECOMMENDATIONS
---------------
${analysis.recommendations}

FOLLOW-UP ACTIONS
-----------------
${analysis.follow_up_actions.join('\n')}

CONFIDENCE: ${(analysis.confidence_score * 100).toFixed(0)}%
PROCESSING TIME: ${analysis.processing_time_ms}ms

DISCLAIMER: This analysis is AI-generated and should be reviewed by a qualified healthcare professional.
        `.trim();
    }

    updateStats() {
        const total = this.reports.length;
        const completed = this.reports.filter(r => r.status === 'completed').length;
        const processing = this.reports.filter(r => r.status === 'processing').length;
        const failed = this.reports.filter(r => r.status === 'failed').length;
        
        document.getElementById('totalReports').textContent = total;
        document.getElementById('completedReports').textContent = completed;
        document.getElementById('processingReports').textContent = processing;
        document.getElementById('failedReports').textContent = failed;
    }

    startPolling() {
        // Poll for status updates every 30 seconds
        setInterval(() => this.loadReports(), 30000);
    }

    showProcessingModal() {
        const modal = new bootstrap.Modal(document.getElementById('processingModal'));
        modal.show();
    }

    hideProcessingModal() {
        const modal = bootstrap.Modal.getInstance(document.getElementById('processingModal'));
        if (modal) modal.hide();
    }

    showError(message) {
        alert(message); // Could be replaced with a toast notification
    }

    // Utility functions
    truncateText(text, maxLength) {
        if (!text) return '';
        return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
    }

    formatDate(dateString) {
        return new Date(dateString).toLocaleDateString();
    }

    formatReportType(type) {
        const types = {
            'lab_report': 'Lab Report',
            'prescription': 'Prescription',
            'radiology': 'Radiology Report',
            'pathology': 'Pathology Report',
            'discharge_summary': 'Discharge Summary',
            'other': 'Other'
        };
        return types[type] || type;
    }

    getStatusIcon(status) {
        const icons = {
            'uploaded': 'fa-upload',
            'processing': 'fa-spinner fa-spin',
            'completed': 'fa-check',
            'failed': 'fa-times'
        };
        return icons[status] || 'fa-file';
    }

    getConfidenceClass(score) {
        if (score >= 0.8) return 'confidence-high';
        if (score >= 0.5) return 'confidence-medium';
        return 'confidence-low';
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', () => {
    new MedicalReportAnalyzer();
});
