// Schedule Calendar JavaScript with FullCalendar

document.addEventListener('DOMContentLoaded', function() {
    initializeCalendar();
    initializeEventListeners();
});

let calendar;
let currentView = 'week';

function initializeCalendar() {
    const calendarEl = document.getElementById('calendar');
    if (!calendarEl) return;

    calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'timeGridWeek',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        themeSystem: 'standard',
        height: 'auto',
        slotMinTime: '08:00:00',
        slotMaxTime: '20:00:00',
        slotDuration: '00:30:00',
        editable: true,
        selectable: true,
        selectMirror: true,
        dayMaxEvents: true,
        weekends: true,
        events: loadCalendarEvents(),
        eventClick: handleEventClick,
        select: handleDateSelect,
        eventChange: handleEventChange
    });

    calendar.render();
}

async function loadCalendarEvents() {
    try {
        const response = await fetch('/api/doctors/my-schedule/');
        if (!response.ok) throw new Error('Failed to load schedule');
        
        const data = await response.json();
        
        // Convert appointments to FullCalendar events
        const events = [];
        
        // Add appointments
        if (data.weekly_schedule) {
            // This would need to be converted to actual dates based on current week
        }
        
        return events;
    } catch (error) {
        console.error('Error loading calendar events:', error);
        return [];
    }
}

function handleEventClick(info) {
    const appointmentId = info.event.id;
    showAppointmentDetails(appointmentId);
}

function handleDateSelect(info) {
    const startDate = info.startStr;
    const endDate = info.endStr;
    
    // Open availability modal with pre-selected dates
    const modal = new bootstrap.Modal(document.getElementById('availabilityModal'));
    const dateInput = document.querySelector('#availabilityForm input[name="date"]');
    
    if (dateInput) {
        dateInput.value = startDate.split('T')[0];
    }
    
    modal.show();
}

function handleEventChange(info) {
    const eventId = info.event.id;
    const newStart = info.event.start;
    const newEnd = info.event.end;
    
    // Update appointment time
    updateAppointmentTime(eventId, newStart, newEnd);
}

async function updateAppointmentTime(appointmentId, startTime, endTime) {
    try {
        const response = await fetch(`/api/appointments/appointments/${appointmentId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({
                appointment_date: startTime
            })
        });
        
        if (!response.ok) throw new Error('Failed to update appointment');
        
        showSuccess('Appointment updated successfully');
    } catch (error) {
        console.error('Error updating appointment:', error);
        showError('Failed to update appointment');
        calendar.refetchEvents();
    }
}

function initializeEventListeners() {
    // View toggle buttons
    document.querySelectorAll('[data-view]').forEach(btn => {
        btn.addEventListener('click', function() {
            const view = this.dataset.view;
            changeView(view);
            
            // Update active state
            document.querySelectorAll('[data-view]').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    // Availability form
    const saveAvailabilityBtn = document.getElementById('saveAvailabilityBtn');
    if (saveAvailabilityBtn) {
        saveAvailabilityBtn.addEventListener('click', saveAvailability);
    }
}

function changeView(view) {
    if (!calendar) return;
    
    const viewMap = {
        'day': 'timeGridDay',
        'week': 'timeGridWeek',
        'month': 'dayGridMonth'
    };
    
    calendar.changeView(viewMap[view] || 'timeGridWeek');
    currentView = view;
}

function navigateCalendar(direction) {
    if (!calendar) return;
    
    if (direction === 'prev') {
        calendar.prev();
    } else if (direction === 'next') {
        calendar.next();
    }
    
    updateDateDisplay();
}

function goToToday() {
    if (!calendar) return;
    
    calendar.today();
    updateDateDisplay();
}

function updateDateDisplay() {
    if (!calendar) return;
    
    const display = document.getElementById('currentDateDisplay');
    if (display) {
        const title = calendar.view.title;
        display.textContent = title;
    }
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
        
        // Reload calendar
        if (calendar) {
            calendar.refetchEvents();
        }
    } catch (error) {
        console.error('Error saving availability:', error);
        showError('Failed to save availability');
    }
}

function showAppointmentDetails(appointmentId) {
    // Load appointment details and show modal
    const modal = new bootstrap.Modal(document.getElementById('appointmentModal'));
    const modalBody = document.getElementById('appointmentModalBody');
    
    modalBody.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"></div></div>';
    modal.show();
    
    fetch(`/api/appointments/appointments/${appointmentId}/`)
        .then(response => response.json())
        .then(data => {
            modalBody.innerHTML = `
                <div class="appointment-details-modal">
                    <div class="row">
                        <div class="col-md-6">
                            <h6>Patient Information</h6>
                            <p><strong>Name:</strong> ${data.patient_name}</p>
                            <p><strong>Patient ID:</strong> ${data.patient_id}</p>
                            <p><strong>Phone:</strong> ${data.patient_phone}</p>
                        </div>
                        <div class="col-md-6">
                            <h6>Appointment Details</h6>
                            <p><strong>Date:</strong> ${formatDate(data.appointment_date)}</p>
                            <p><strong>Type:</strong> ${data.appointment_type}</p>
                            <p><strong>Status:</strong> ${data.status}</p>
                        </div>
                    </div>
                    <div class="mt-3">
                        <h6>Reason for Visit</h6>
                        <p>${data.reason}</p>
                    </div>
                    ${data.symptoms ? `
                        <div class="mt-3">
                            <h6>Symptoms</h6>
                            <p>${data.symptoms}</p>
                        </div>
                    ` : ''}
                    ${data.notes ? `
                        <div class="mt-3">
                            <h6>Notes</h6>
                            <p>${data.notes}</p>
                        </div>
                    ` : ''}
                    <div class="mt-4">
                        <a href="/doctors/patient-history/${data.patient_id}/" class="btn btn-primary">
                            View Patient History
                        </a>
                        ${data.status === 'scheduled' || data.status === 'confirmed' ? `
                            <a href="/doctors/consultation/${data.id}/" class="btn btn-success">
                                Start Consultation
                            </a>
                        ` : ''}
                    </div>
                </div>
            `;
        })
        .catch(error => {
            console.error('Error loading appointment:', error);
            modalBody.innerHTML = '<p class="text-danger">Failed to load appointment details</p>';
        });
}

function exportSchedule() {
    // Export calendar to iCal format
    if (!calendar) return;
    
    const events = calendar.getEvents();
    let icsContent = 'BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Hospital Management System//Doctor Schedule//EN\n';
    
    events.forEach(event => {
        icsContent += 'BEGIN:VEVENT\n';
        icsContent += `DTSTART:${formatDateForICS(event.start)}\n`;
        icsContent += `DTEND:${formatDateForICS(event.end)}\n`;
        icsContent += `SUMMARY:${event.title}\n`;
        icsContent += `DESCRIPTION:${event.extendedProps.description || ''}\n`;
        icsContent += 'END:VEVENT\n';
    });
    
    icsContent += 'END:VCALENDAR';
    
    const blob = new Blob([icsContent], { type: 'text/calendar' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'doctor_schedule.ics';
    a.click();
    window.URL.revokeObjectURL(url);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatDateForICS(date) {
    return date.toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z';
}

function showSuccess(message) {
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
