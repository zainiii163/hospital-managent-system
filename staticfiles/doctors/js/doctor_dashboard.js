// Doctor Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize dashboard
    loadDashboardData();
    initializeEventListeners();
});

async function loadDashboardData() {
    try {
        const response = await fetch('/api/doctors/dashboard/');
        if (!response.ok) throw new Error('Failed to load dashboard data');
        
        const data = await response.json();
        updateDashboardUI(data);
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard data');
    }
}

function updateDashboardUI(data) {
    // Update stats
    if (data.stats) {
        updateStatCards(data.stats);
    }
    
    // Update appointments list
    if (data.today_appointments) {
        renderTodayAppointments(data.today_appointments);
    }
    
    // Update upcoming schedule
    if (data.upcoming_appointments) {
        renderUpcomingSchedule(data.upcoming_appointments);
    }
}

function updateStatCards(stats) {
    // Stats are already rendered server-side, but we can add animations
    animateNumbers();
}

function renderTodayAppointments(appointments) {
    const container = document.querySelector('.appointment-list');
    if (!container) return;
    
    container.innerHTML = appointments.map(apt => {
        return `
            <div class="appointment-card ${apt.status === 'completed' ? 'completed' : ''}">
                <div class="appointment-time">
                    <span class="time">${formatTime(apt.appointment_date)}</span>
                    <span class="duration">30 min</span>
                </div>
                <div class="appointment-details">
                    <div class="patient-info">
                        <div class="patient-avatar">
                            ${apt.patient.profile_picture 
                                ? `<img src="${apt.patient.profile_picture}" alt="${apt.patient.name}">`
                                : `<span class="avatar-placeholder">${apt.patient.name.charAt(0)}</span>`
                            }
                        </div>
                        <div class="patient-name">
                            <h6>${apt.patient.name}</h6>
                            <span class="patient-id">${apt.patient.patient_id}</span>
                        </div>
                    </div>
                    <div class="appointment-info">
                        <p class="appointment-reason">${apt.reason}</p>
                        <div class="appointment-meta">
                            <span class="badge badge-${apt.status}">${apt.status}</span>
                            <span class="appointment-type">${apt.appointment_type}</span>
                        </div>
                    </div>
                </div>
                <div class="appointment-actions">
                    <button class="btn btn-sm btn-primary" onclick="startConsultation(${apt.id})">
                        <i class="bi bi-play-circle"></i> Start
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

function renderUpcomingSchedule(appointments) {
    const container = document.querySelector('.schedule-list');
    if (!container) return;
    
    container.innerHTML = appointments.slice(0, 5).map(apt => {
        const date = new Date(apt.appointment_date);
        return `
            <div class="schedule-item">
                <div class="schedule-date">
                    <span class="day">${date.toLocaleDateString('en-US', { weekday: 'short' })}</span>
                    <span class="date">${date.getDate()}</span>
                </div>
                <div class="schedule-info">
                    <h6 class="schedule-title">${apt.patient.name}</h6>
                    <p class="schedule-time">${formatTime(apt.appointment_date)}</p>
                    <span class="badge badge-${apt.status}">${apt.status}</span>
                </div>
            </div>
        `;
    }).join('');
}

function initializeEventListeners() {
    // Availability form
    const saveAvailabilityBtn = document.getElementById('saveAvailabilityBtn');
    if (saveAvailabilityBtn) {
        saveAvailabilityBtn.addEventListener('click', saveAvailability);
    }
    
    // AI Assistant
    const aiSendBtn = document.getElementById('aiSendBtn');
    const aiInput = document.getElementById('aiInput');
    
    if (aiSendBtn && aiInput) {
        aiSendBtn.addEventListener('click', sendAIMessage);
        aiInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') sendAIMessage();
        });
    }
    
    // Quick action buttons
    document.querySelectorAll('.ai-quick-actions .btn').forEach(btn => {
        btn.addEventListener('click', function() {
            aiInput.value = this.textContent;
            sendAIMessage();
        });
    });
}

async function saveAvailability() {
    const form = document.getElementById('availabilityForm');
    const formData = new FormData(form);
    
    const data = {
        date: formData.get('date'),
        status: formData.get('status'),
        start_time: formData.get('start_time'),
        end_time: formData.get('end_time'),
        reason: formData.get('reason')
    };
    
    try {
        const response = await fetch('/api/doctors/set-availability/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) throw new Error('Failed to save availability');
        
        const result = await response.json();
        
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('availabilityModal'));
        modal.hide();
        
        // Show success message
        showSuccess('Availability saved successfully');
        
        // Reload dashboard
        loadDashboardData();
    } catch (error) {
        console.error('Error saving availability:', error);
        showError('Failed to save availability');
    }
}

async function sendAIMessage() {
    const input = document.getElementById('aiInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    const chatContainer = document.getElementById('aiChatContainer');
    
    // Add user message
    chatContainer.innerHTML += `
        <div class="ai-message">
            <div class="ai-avatar" style="background: rgba(13, 110, 253, 0.3);">
                <i class="bi bi-person"></i>
            </div>
            <div class="ai-content" style="background: rgba(13, 110, 253, 0.2);">
                <p>${escapeHtml(message)}</p>
            </div>
        </div>
    `;
    
    input.value = '';
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    // Add loading indicator
    chatContainer.innerHTML += `
        <div class="ai-message" id="aiLoading">
            <div class="ai-avatar">
                <i class="bi bi-robot"></i>
            </div>
            <div class="ai-content">
                <p><i class="bi bi-hourglass-split"></i> Thinking...</p>
            </div>
        </div>
    `;
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    try {
        // Simulate AI response (replace with actual API call)
        await new Promise(resolve => setTimeout(resolve, 1500));
        
        // Remove loading
        document.getElementById('aiLoading').remove();
        
        // Add AI response
        chatContainer.innerHTML += `
            <div class="ai-message">
                <div class="ai-avatar">
                    <i class="bi bi-robot"></i>
                </div>
                <div class="ai-content">
                    <p>I understand you're asking about "${escapeHtml(message)}". As your AI medical assistant, I can help you with:</p>
                    <ul>
                        <li>Treatment suggestions based on symptoms</li>
                        <li>Drug interaction checks</li>
                        <li>Patient history summaries</li>
                        <li>Medical guideline references</li>
                    </ul>
                    <p>Please provide more specific details for accurate assistance.</p>
                </div>
            </div>
        `;
        
        chatContainer.scrollTop = chatContainer.scrollHeight;
    } catch (error) {
        console.error('AI error:', error);
        document.getElementById('aiLoading').innerHTML = `
            <p style="color: #f06595;">Sorry, I encountered an error. Please try again.</p>
        `;
    }
}

function showAppointmentDetails(appointmentId) {
    // Load appointment details and show modal
    console.log('Show appointment details:', appointmentId);
}

function startConsultation(appointmentId) {
    // Navigate to consultation view
    window.location.href = `/doctors/consultation/${appointmentId}/`;
}

function addPatientNote(patientId) {
    // Open note creation modal
    console.log('Add note for patient:', patientId);
}

function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', { 
        hour: 'numeric', 
        minute: '2-digit',
        hour12: true 
    });
}

function animateNumbers() {
    const numbers = document.querySelectorAll('.stat-value');
    numbers.forEach(num => {
        const target = parseInt(num.textContent);
        let current = 0;
        const increment = target / 20;
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                num.textContent = target;
                clearInterval(timer);
            } else {
                num.textContent = Math.floor(current);
            }
        }, 50);
    });
}

function showSuccess(message) {
    // Create and show success toast
    const toast = document.createElement('div');
    toast.className = 'toast show';
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: rgba(25, 135, 84, 0.9);
        color: white;
        padding: 16px 24px;
        border-radius: 8px;
        z-index: 9999;
        backdrop-filter: blur(10px);
    `;
    toast.innerHTML = `<i class="bi bi-check-circle"></i> ${message}`;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function showError(message) {
    // Create and show error toast
    const toast = document.createElement('div');
    toast.className = 'toast show';
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: rgba(220, 53, 69, 0.9);
        color: white;
        padding: 16px 24px;
        border-radius: 8px;
        z-index: 9999;
        backdrop-filter: blur(10px);
    `;
    toast.innerHTML = `<i class="bi bi-exclamation-circle"></i> ${message}`;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function getCSRFToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
    return cookieValue;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
