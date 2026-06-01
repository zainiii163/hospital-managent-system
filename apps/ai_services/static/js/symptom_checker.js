/**
 * AI Symptom Checker - Chat Interface JavaScript
 */

class SymptomChecker {
    constructor() {
        this.conversationHistory = [];
        this.isProcessing = false;
        this.apiEndpoint = '/api/ai-services/api/symptom-checker/';
        this.accessToken = this.getAccessToken();
        
        this.initializeElements();
        this.attachEventListeners();
    }
    
    initializeElements() {
        this.chatMessages = document.getElementById('chatMessages');
        this.symptomInput = document.getElementById('symptomInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.patientAge = document.getElementById('patientAge');
        this.patientGender = document.getElementById('patientGender');
        this.additionalContext = document.getElementById('additionalContext');
        this.analysisSummary = document.getElementById('analysisSummary');
        this.summaryContent = document.getElementById('summaryContent');
    }
    
    attachEventListeners() {
        if (this.sendBtn) {
            this.sendBtn.addEventListener('click', () => this.sendMessage());
        }
    }
    
    getAccessToken() {
        // Get JWT token from localStorage or cookie
        return localStorage.getItem('accessToken') || 
               this.getCookie('access_token') || '';
    }
    
    getCookie(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop().split(';').shift();
        return '';
    }
    
    handleKeyPress(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }
    
    async sendMessage() {
        const symptoms = this.symptomInput.value.trim();
        
        if (!symptoms || this.isProcessing) {
            return;
        }
        
        // Add user message to chat
        this.addUserMessage(symptoms);
        this.symptomInput.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        this.setProcessingState(true);
        
        try {
            const response = await this.callSymptomCheckerAPI(symptoms);
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            if (response.success) {
                this.addAssistantResponse(response.data);
                this.updateAnalysisSummary(response.data);
                
                // Add to conversation history
                this.conversationHistory.push({
                    role: 'user',
                    content: symptoms
                });
                this.conversationHistory.push({
                    role: 'assistant',
                    content: JSON.stringify(response.data)
                });
            } else {
                this.addErrorMessage(response.error?.message || 'An error occurred');
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addErrorMessage('Failed to connect to the symptom checker. Please try again.');
            console.error('Error:', error);
        }
        
        this.setProcessingState(false);
    }
    
    async callSymptomCheckerAPI(symptoms) {
        const requestData = {
            symptoms: symptoms,
            conversation_history: this.conversationHistory.slice(-6) // Last 3 exchanges
        };
        
        // Add optional fields if provided
        if (this.patientAge.value) {
            requestData.patient_age = parseInt(this.patientAge.value);
        }
        
        if (this.patientGender.value) {
            requestData.patient_gender = this.patientGender.value;
        }
        
        if (this.additionalContext.value) {
            requestData.additional_context = this.additionalContext.value;
        }
        
        const response = await fetch(this.apiEndpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.accessToken}`
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error?.message || 'API request failed');
        }
        
        return await response.json();
    }
    
    addUserMessage(message) {
        const messageHtml = `
            <div class="message user-message">
                <div class="message-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="message-content">
                    <div class="message-bubble">
                        <p>${this.escapeHtml(message)}</p>
                    </div>
                    <div class="message-time">${this.getCurrentTime()}</div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        this.scrollToBottom();
    }
    
    addAssistantResponse(data) {
        const urgencyLevel = data.urgency_level || 'medium';
        const conditions = data.possible_conditions || [];
        
        let responseHtml = `
            <div class="message assistant-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="message-bubble">
        `;
        
        // Add urgency indicator
        responseHtml += `
            <div class="mb-3">
                <span class="urgency-badge urgency-${urgencyLevel}">
                    <i class="fas fa-exclamation-circle me-1"></i>
                    ${urgencyLevel.charAt(0).toUpperCase() + urgencyLevel.slice(1)} Urgency
                </span>
                <p class="mb-2 mt-2">${data.urgency_description || ''}</p>
            </div>
        `;
        
        // Add possible conditions
        if (conditions.length > 0) {
            responseHtml += `<h6 class="mb-2">Possible Conditions:</h6>`;
            responseHtml += `<ul class="mb-3">`;
            conditions.forEach(condition => {
                responseHtml += `
                    <li class="mb-2">
                        <strong>${this.escapeHtml(condition.name)}</strong>
                        <span class="badge bg-secondary ms-2">${condition.probability}</span>
                        <p class="mb-0 small text-muted">${this.escapeHtml(condition.description || '')}</p>
                    </li>
                `;
            });
            responseHtml += `</ul>`;
        }
        
        // Add recommended departments
        if (data.recommended_departments && data.recommended_departments.length > 0) {
            responseHtml += `<h6 class="mb-2">Recommended Departments:</h6>`;
            responseHtml += `<p class="mb-3">`;
            data.recommended_departments.forEach(dept => {
                responseHtml += `<span class="badge bg-info me-1">${this.escapeHtml(dept)}</span>`;
            });
            responseHtml += `</p>`;
        }
        
        // Add home care suggestions
        if (data.home_care_suggestions && data.home_care_suggestions.length > 0) {
            responseHtml += `<h6 class="mb-2">Home Care Suggestions:</h6>`;
            responseHtml += `<ul class="mb-3">`;
            data.home_care_suggestions.forEach(suggestion => {
                responseHtml += `<li>${this.escapeHtml(suggestion)}</li>`;
            });
            responseHtml += `</ul>`;
        }
        
        // Add warning signs
        if (data.warning_signs && data.warning_signs.length > 0) {
            responseHtml += `<div class="alert alert-warning mb-3">`;
            responseHtml += `<strong><i class="fas fa-exclamation-triangle me-1"></i>Warning Signs:</strong>`;
            responseHtml += `<ul class="mb-0 mt-2">`;
            data.warning_signs.forEach(sign => {
                responseHtml += `<li>${this.escapeHtml(sign)}</li>`;
            });
            responseHtml += `</ul></div>`;
        }
        
        // Add disclaimer
        responseHtml += `
            <div class="small text-muted mt-3 pt-3 border-top">
                <i class="fas fa-info-circle me-1"></i>
                ${this.escapeHtml(data.disclaimer || '')}
            </div>
        `;
        
        responseHtml += `
                    </div>
                    <div class="message-time">${this.getCurrentTime()}</div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', responseHtml);
        this.scrollToBottom();
    }
    
    addErrorMessage(message) {
        const messageHtml = `
            <div class="message assistant-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="error-message">
                        <i class="fas fa-exclamation-circle me-2"></i>
                        ${this.escapeHtml(message)}
                    </div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        const typingHtml = `
            <div class="typing-indicator" id="typingIndicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', typingHtml);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    updateAnalysisSummary(data) {
        if (!this.analysisSummary || !this.summaryContent) return;
        
        this.analysisSummary.style.display = 'block';
        
        const urgencyLevel = data.urgency_level || 'medium';
        const conditions = data.possible_conditions || [];
        
        let summaryHtml = `
            <div class="urgency-badge urgency-${urgencyLevel}">
                ${urgencyLevel.charAt(0).toUpperCase() + urgencyLevel.slice(1)} Urgency
            </div>
        `;
        
        if (conditions.length > 0) {
            summaryHtml += `<h6 class="mt-3 mb-2">Top Conditions:</h6>`;
            conditions.slice(0, 3).forEach(condition => {
                summaryHtml += `
                    <div class="condition-item">
                        <div class="condition-name">${this.escapeHtml(condition.name)}</div>
                        <div class="condition-probability">Probability: ${condition.probability}</div>
                    </div>
                `;
            });
        }
        
        if (data.recommended_departments && data.recommended_departments.length > 0) {
            summaryHtml += `<h6 class="mt-3 mb-2">Departments:</h6>`;
            summaryHtml += `<div class="d-flex flex-wrap gap-1">`;
            data.recommended_departments.forEach(dept => {
                summaryHtml += `<span class="badge bg-light text-dark">${this.escapeHtml(dept)}</span>`;
            });
            summaryHtml += `</div>`;
        }
        
        this.summaryContent.innerHTML = summaryHtml;
    }
    
    setProcessingState(processing) {
        this.isProcessing = processing;
        if (this.sendBtn) {
            this.sendBtn.disabled = processing;
            if (processing) {
                this.sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            } else {
                this.sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i>';
            }
        }
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    clearChat() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            this.conversationHistory = [];
            this.chatMessages.innerHTML = `
                <div class="message assistant-message">
                    <div class="message-avatar">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="message-content">
                        <div class="message-bubble">
                            <p>Hello! I'm your AI-powered medical assistant. Please describe your symptoms in detail, and I'll help you understand what might be going on and guide you on next steps.</p>
                            <p class="mb-0"><strong>Important:</strong> This is for informational purposes only and is not a substitute for professional medical advice.</p>
                        </div>
                        <div class="message-time">Just now</div>
                    </div>
                </div>
            `;
            this.analysisSummary.style.display = 'none';
        }
    }
    
    showEmergencyInfo() {
        const modal = new bootstrap.Modal(document.getElementById('emergencyModal'));
        modal.show();
    }
    
    showCommonSymptoms() {
        const modal = new bootstrap.Modal(document.getElementById('commonSymptomsModal'));
        modal.show();
    }
    
    exportChat() {
        if (this.conversationHistory.length === 0) {
            alert('No chat history to export.');
            return;
        }
        
        let exportText = 'AI Symptom Checker - Chat History\n';
        exportText += '====================================\n\n';
        exportText += `Exported: ${new Date().toLocaleString()}\n\n`;
        
        this.conversationHistory.forEach(msg => {
            const role = msg.role === 'user' ? 'You' : 'AI Assistant';
            exportText += `[${role}]:\n${msg.content}\n\n`;
        });
        
        const blob = new Blob([exportText], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `symptom-checker-${Date.now()}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', function() {
    window.symptomChecker = new SymptomChecker();
});

// Global functions for HTML event handlers
function handleKeyPress(event) {
    if (window.symptomChecker) {
        window.symptomChecker.handleKeyPress(event);
    }
}

function clearChat() {
    if (window.symptomChecker) {
        window.symptomChecker.clearChat();
    }
}

function showEmergencyInfo() {
    if (window.symptomChecker) {
        window.symptomChecker.showEmergencyInfo();
    }
}

function showCommonSymptoms() {
    if (window.symptomChecker) {
        window.symptomChecker.showCommonSymptoms();
    }
}

function exportChat() {
    if (window.symptomChecker) {
        window.symptomChecker.exportChat();
    }
}
