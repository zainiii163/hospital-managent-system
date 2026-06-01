/**
 * AI Healthcare Chatbot JavaScript
 * Handles chat interactions, session management, and UI effects
 */

class HealthcareChatbot {
    constructor() {
        this.sessionId = null;
        this.isTyping = false;
        this.soundEnabled = true;
        this.apiUrl = '/api/ai-services/chatbot/message/';
        
        this.init();
    }
    
    init() {
        this.cacheElements();
        this.bindEvents();
        this.loadSession();
        this.initFloatingWidget();
    }
    
    cacheElements() {
        // Main chat elements
        this.chatInput = document.getElementById('chatInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.chatMessages = document.getElementById('chatMessages');
        this.clearChatBtn = document.getElementById('clearChat');
        this.toggleSoundBtn = document.getElementById('toggleSound');
        this.charCount = document.getElementById('charCount');
        this.quickActionBtns = document.querySelectorAll('.quick-action-btn');
        
        // Floating widget elements
        this.widgetToggle = document.getElementById('widgetToggle');
        this.widgetContainer = document.getElementById('widgetContainer');
        this.widgetClose = document.getElementById('widgetClose');
        this.widgetInput = document.getElementById('widgetInput');
        this.widgetSend = document.getElementById('widgetSend');
        this.widgetMessages = document.getElementById('widgetMessages');
        this.widgetBadge = document.getElementById('widgetBadge');
    }
    
    bindEvents() {
        // Main chat events
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        this.chatInput.addEventListener('input', () => this.updateCharCount());
        
        this.clearChatBtn.addEventListener('click', () => this.clearChat());
        this.toggleSoundBtn.addEventListener('click', () => this.toggleSound());
        
        // Quick action buttons
        this.quickActionBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.dataset.message;
                this.chatInput.value = message;
                this.sendMessage();
            });
        });
        
        // Floating widget events
        if (this.widgetToggle) {
            this.widgetToggle.addEventListener('click', () => this.toggleWidget());
            this.widgetClose.addEventListener('click', () => this.toggleWidget());
            this.widgetSend.addEventListener('click', () => this.sendWidgetMessage());
            this.widgetInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    this.sendWidgetMessage();
                }
            });
        }
    }
    
    loadSession() {
        // Load session ID from localStorage
        const savedSession = localStorage.getItem('chatbotSessionId');
        if (savedSession) {
            this.sessionId = savedSession;
        }
    }
    
    saveSession(sessionId) {
        this.sessionId = sessionId;
        localStorage.setItem('chatbotSessionId', sessionId);
    }
    
    updateCharCount() {
        const count = this.chatInput.value.length;
        this.charCount.textContent = `${count} / 2000`;
        
        if (count > 1800) {
            this.charCount.style.color = '#ef4444';
        } else if (count > 1500) {
            this.charCount.style.color = '#f59e0b';
        } else {
            this.charCount.style.color = 'rgba(0, 0, 0, 0.5)';
        }
    }
    
    async sendMessage() {
        const message = this.chatInput.value.trim();
        
        if (!message || this.isTyping) {
            return;
        }
        
        if (message.length > 2000) {
            this.showError('Message is too long. Maximum 2000 characters.');
            return;
        }
        
        // Add user message to chat
        this.addUserMessage(message);
        this.chatInput.value = '';
        this.updateCharCount();
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await this.sendMessageToAPI(message);
            
            if (response.success) {
                this.saveSession(response.session_id);
                this.removeTypingIndicator();
                this.addBotMessage(response.response, response.category);
                
                if (this.soundEnabled) {
                    this.playNotificationSound();
                }
            } else {
                this.removeTypingIndicator();
                this.showError(response.error || 'Failed to get response. Please try again.');
            }
        } catch (error) {
            this.removeTypingIndicator();
            this.showError('Network error. Please check your connection and try again.');
            console.error('Chatbot error:', error);
        }
    }
    
    async sendMessageToAPI(message) {
        const payload = {
            message: message
        };
        
        if (this.sessionId) {
            payload.session_id = this.sessionId;
        }
        
        const response = await fetch(this.apiUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'API request failed');
        }
        
        return await response.json();
    }
    
    getCSRFToken() {
        const csrfCookie = document.cookie
            .split('; ')
            .find(row => row.startsWith('csrftoken='));
        return csrfCookie ? csrfCookie.split('=')[1] : '';
    }
    
    addUserMessage(content) {
        const messageHtml = `
            <div class="message user-message">
                <div class="message-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="message-content">
                    <p class="message-text">${this.escapeHtml(content)}</p>
                    <span class="message-time">${this.getCurrentTime()}</span>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        this.scrollToBottom();
    }
    
    addBotMessage(content, category = 'general') {
        const messageHtml = `
            <div class="message bot-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <p class="message-text">${this.formatMessage(content)}</p>
                    <span class="message-time">${this.getCurrentTime()}</span>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        this.scrollToBottom();
        
        // Add feedback buttons
        this.addFeedbackButtons();
    }
    
    showTypingIndicator() {
        this.isTyping = true;
        const typingHtml = `
            <div class="message bot-message" id="typingIndicator">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="typing-indicator">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', typingHtml);
        this.scrollToBottom();
        
        // Update status
        const statusDot = document.querySelector('.status-dot');
        if (statusDot) {
            statusDot.classList.remove('online');
            statusDot.classList.add('typing');
        }
    }
    
    removeTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
        this.isTyping = false;
        
        // Update status
        const statusDot = document.querySelector('.status-dot');
        if (statusDot) {
            statusDot.classList.remove('typing');
            statusDot.classList.add('online');
        }
    }
    
    showError(message) {
        const errorHtml = `
            <div class="message bot-message">
                <div class="message-avatar">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <div class="message-content">
                    <div class="error-message">
                        <i class="fas fa-exclamation-circle"></i>
                        ${this.escapeHtml(message)}
                    </div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', errorHtml);
        this.scrollToBottom();
    }
    
    addFeedbackButtons() {
        const feedbackHtml = `
            <div class="message bot-message">
                <div class="message-avatar" style="visibility: hidden;"></div>
                <div class="message-content" style="background: transparent; border: none; box-shadow: none; padding: 0;">
                    <div class="feedback-buttons">
                        <button class="feedback-btn" data-feedback="helpful" title="Helpful">
                            <i class="fas fa-thumbs-up"></i>
                        </button>
                        <button class="feedback-btn" data-feedback="not-helpful" title="Not helpful">
                            <i class="fas fa-thumbs-down"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', feedbackHtml);
        
        // Bind feedback button events
        const feedbackBtns = this.chatMessages.querySelectorAll('.feedback-btn:last-of-type .feedback-btn');
        feedbackBtns.forEach(btn => {
            btn.addEventListener('click', () => this.submitFeedback(btn.dataset.feedback));
        });
        
        this.scrollToBottom();
    }
    
    async submitFeedback(feedback) {
        // This would send feedback to the API
        console.log('Feedback submitted:', feedback);
        
        // Show thank you message
        const feedbackContainer = document.querySelector('.feedback-buttons:last-of-type');
        if (feedbackContainer) {
            feedbackContainer.innerHTML = `
                <span style="color: #16a34a; font-size: 12px;">
                    <i class="fas fa-check-circle"></i> Thank you for your feedback!
                </span>
            `;
        }
    }
    
    clearChat() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            // Remove all messages except welcome
            const messages = this.chatMessages.querySelectorAll('.message:not(:first-child)');
            messages.forEach(msg => msg.remove());
            
            // Remove quick actions
            const quickActions = this.chatMessages.querySelector('.quick-actions');
            if (quickActions) {
                quickActions.remove();
            }
            
            // Clear session
            this.sessionId = null;
            localStorage.removeItem('chatbotSessionId');
            
            // Re-add quick actions
            this.addQuickActions();
        }
    }
    
    addQuickActions() {
        const quickActionsHtml = `
            <div class="quick-actions">
                <button class="quick-action-btn" data-message="How do I book an appointment?">
                    <i class="fas fa-calendar-plus"></i>
                    Book Appointment
                </button>
                <button class="quick-action-btn" data-message="What are the hospital visiting hours?">
                    <i class="fas fa-clock"></i>
                    Visiting Hours
                </button>
                <button class="quick-action-btn" data-message="How can I access my medical records?">
                    <i class="fas fa-file-medical"></i>
                    Medical Records
                </button>
                <button class="quick-action-btn" data-message="What services does the hospital provide?">
                    <i class="fas fa-hospital-alt"></i>
                    Hospital Services
                </button>
            </div>
        `;
        
        this.chatMessages.insertAdjacentHTML('beforeend', quickActionsHtml);
        
        // Re-bind events
        const newQuickActionBtns = this.chatMessages.querySelectorAll('.quick-action-btn');
        newQuickActionBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.dataset.message;
                this.chatInput.value = message;
                this.sendMessage();
            });
        });
    }
    
    toggleSound() {
        this.soundEnabled = !this.soundEnabled;
        const icon = this.toggleSoundBtn.querySelector('i');
        
        if (this.soundEnabled) {
            icon.classList.remove('fa-volume-mute');
            icon.classList.add('fa-volume-up');
        } else {
            icon.classList.remove('fa-volume-up');
            icon.classList.add('fa-volume-mute');
        }
    }
    
    playNotificationSound() {
        // Create a simple beep sound
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.value = 800;
        oscillator.type = 'sine';
        gainNode.gain.value = 0.1;
        
        oscillator.start();
        oscillator.stop(audioContext.currentTime + 0.1);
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
    
    formatMessage(text) {
        // Convert newlines to <br>
        let formatted = text.replace(/\n/g, '<br>');
        
        // Convert **bold** to <strong>
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Convert *italic* to <em>
        formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        return formatted;
    }
    
    // Floating Widget Methods
    initFloatingWidget() {
        // Check if widget should be shown on this page
        if (!this.widgetToggle) return;
        
        // Show badge after 5 seconds
        setTimeout(() => {
            if (this.widgetBadge) {
                this.widgetBadge.style.display = 'flex';
            }
        }, 5000);
    }
    
    toggleWidget() {
        this.widgetContainer.classList.toggle('active');
        
        if (this.widgetContainer.classList.contains('active')) {
            this.widgetBadge.style.display = 'none';
            this.widgetInput.focus();
        }
    }
    
    async sendWidgetMessage() {
        const message = this.widgetInput.value.trim();
        
        if (!message || this.isTyping) {
            return;
        }
        
        // Add user message to widget
        this.addWidgetMessage(message, 'user');
        this.widgetInput.value = '';
        
        // Show typing indicator
        this.showWidgetTyping();
        
        try {
            const response = await this.sendMessageToAPI(message);
            
            if (response.success) {
                this.saveSession(response.session_id);
                this.removeWidgetTyping();
                this.addWidgetMessage(response.response, 'bot');
                
                if (this.soundEnabled) {
                    this.playNotificationSound();
                }
            } else {
                this.removeWidgetTyping();
                this.addWidgetMessage('Sorry, I encountered an error. Please try again.', 'bot');
            }
        } catch (error) {
            this.removeWidgetTyping();
            this.addWidgetMessage('Network error. Please try again later.', 'bot');
        }
    }
    
    addWidgetMessage(content, type) {
        const messageHtml = `
            <div class="widget-message ${type}">
                ${this.escapeHtml(content)}
            </div>
        `;
        
        this.widgetMessages.insertAdjacentHTML('beforeend', messageHtml);
        this.widgetMessages.scrollTop = this.widgetMessages.scrollHeight;
    }
    
    showWidgetTyping() {
        this.isTyping = true;
        const typingHtml = `
            <div class="widget-message bot" id="widgetTyping">
                <div class="typing-indicator" style="transform: scale(0.8);">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        
        this.widgetMessages.insertAdjacentHTML('beforeend', typingHtml);
        this.widgetMessages.scrollTop = this.widgetMessages.scrollHeight;
    }
    
    removeWidgetTyping() {
        const typingIndicator = document.getElementById('widgetTyping');
        if (typingIndicator) {
            typingIndicator.remove();
        }
        this.isTyping = false;
    }
}

// Initialize chatbot when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.chatbot = new HealthcareChatbot();
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = HealthcareChatbot;
}
