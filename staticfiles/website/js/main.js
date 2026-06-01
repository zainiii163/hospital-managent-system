/**
 * Hospital Management System - Main JavaScript
 * Interactive features and animations
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initNavbar();
    initScrollAnimations();
    initCounters();
    initSmoothScroll();
    initFormValidation();
    initMobileMenu();
    initLazyLoading();
});

/**
 * Navbar scroll effect
 */
function initNavbar() {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }
}

/**
 * Scroll animations using Intersection Observer
 */
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Observe all sections and cards
    const animatedElements = document.querySelectorAll('.section, .card, .service-card, .doctor-card');
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

/**
 * Animated counters for statistics
 */
function initCounters() {
    const counters = document.querySelectorAll('.stat-number');
    
    const observerOptions = {
        threshold: 0.5
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = parseInt(counter.getAttribute('data-count')) || parseInt(counter.innerText);
                animateCounter(counter, target);
                observer.unobserve(counter);
            }
        });
    }, observerOptions);

    counters.forEach(counter => {
        observer.observe(counter);
    });
}

/**
 * Animate counter from 0 to target
 */
function animateCounter(element, target) {
    let current = 0;
    const increment = target / 50;
    const duration = 2000;
    const stepTime = duration / 50;

    const timer = setInterval(function() {
        current += increment;
        if (current >= target) {
            element.innerText = target.toLocaleString();
            clearInterval(timer);
        } else {
            element.innerText = Math.floor(current).toLocaleString();
        }
    }, stepTime);
}

/**
 * Smooth scroll for anchor links
 */
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Form validation
 */
function initFormValidation() {
    const forms = document.querySelectorAll('form[data-validate]');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            let isValid = true;
            const requiredFields = form.querySelectorAll('[required]');
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                    
                    // Remove invalid class on input
                    field.addEventListener('input', function() {
                        this.classList.remove('is-invalid');
                    });
                }
            });

            if (!isValid) {
                e.preventDefault();
                showAlert('Please fill in all required fields.', 'danger');
            }
        });
    });
}

/**
 * Mobile menu toggle
 */
function initMobileMenu() {
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (navbarToggler && navbarCollapse) {
        navbarToggler.addEventListener('click', function() {
            navbarCollapse.classList.toggle('show');
        });

        // Close menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!navbarToggler.contains(e.target) && !navbarCollapse.contains(e.target)) {
                navbarCollapse.classList.remove('show');
            }
        });

        // Close menu on link click
        navbarCollapse.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', function() {
                navbarCollapse.classList.remove('show');
            });
        });
    }
}

/**
 * Lazy loading for images
 */
function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver(function(entries, observer) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.getAttribute('data-src');
                img.removeAttribute('data-src');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(img => {
        imageObserver.observe(img);
    });
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto dismiss after 5 seconds
        setTimeout(function() {
            alertDiv.remove();
        }, 5000);
    }
}

/**
 * AI Symptom Checker Functions
 */
function initSymptomChecker() {
    const symptomForm = document.getElementById('symptomForm');
    const symptomInput = document.getElementById('symptomInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const resultsDiv = document.getElementById('results');

    if (symptomForm) {
        symptomForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const symptoms = symptomInput.value.trim();
            if (!symptoms) {
                showAlert('Please enter your symptoms.', 'warning');
                return;
            }

            // Show loading state
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyzing...';
            resultsDiv.innerHTML = '<div class="text-center"><div class="spinner-custom mx-auto"></div><p class="mt-3">Analyzing symptoms...</p></div>';

            try {
                // Simulate API call (replace with actual API endpoint)
                await new Promise(resolve => setTimeout(resolve, 2000));
                
                // Mock response (replace with actual API response)
                const mockResponse = {
                    possibleConditions: ['Common Cold', 'Allergies', 'Sinusitis'],
                    severity: 'mild',
                    recommendations: [
                        'Rest and stay hydrated',
                        'Use over-the-counter pain relievers',
                        'Monitor temperature',
                        'Consult a doctor if symptoms persist'
                    ],
                    disclaimer: 'This is not a medical diagnosis. Please consult a healthcare professional for proper medical advice.'
                };

                displayResults(mockResponse);
            } catch (error) {
                showAlert('An error occurred while analyzing symptoms. Please try again.', 'danger');
                resultsDiv.innerHTML = '';
            } finally {
                analyzeBtn.disabled = false;
                analyzeBtn.innerHTML = 'Analyze Symptoms';
            }
        });
    }
}

/**
 * Display symptom analysis results
 */
function displayResults(data) {
    const resultsDiv = document.getElementById('results');
    
    resultsDiv.innerHTML = `
        <div class="glass-card p-4 fade-in">
            <h4 class="mb-3">Analysis Results</h4>
            
            <div class="mb-4">
                <h5>Possible Conditions:</h5>
                <ul class="list-group list-group-flush">
                    ${data.possibleConditions.map(condition => `
                        <li class="list-group-item">${condition}</li>
                    `).join('')}
                </ul>
            </div>
            
            <div class="mb-4">
                <h5>Severity Level:</h5>
                <span class="badge bg-${data.severity === 'mild' ? 'success' : data.severity === 'moderate' ? 'warning' : 'danger'}">
                    ${data.severity.charAt(0).toUpperCase() + data.severity.slice(1)}
                </span>
            </div>
            
            <div class="mb-4">
                <h5>Recommendations:</h5>
                <ul class="list-group list-group-flush">
                    ${data.recommendations.map(rec => `
                        <li class="list-group-item">${rec}</li>
                    `).join('')}
                </ul>
            </div>
            
            <div class="alert alert-info">
                <small>${data.disclaimer}</small>
            </div>
            
            <a href="{% url 'website:appointment' %}" class="btn btn-primary">
                Book Appointment
            </a>
        </div>
    `;
}

/**
 * Appointment Form Functions
 */
function initAppointmentForm() {
    const appointmentForm = document.getElementById('appointmentForm');
    
    if (appointmentForm) {
        appointmentForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const submitBtn = appointmentForm.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Submitting...';

            try {
                // Simulate form submission (replace with actual API call)
                await new Promise(resolve => setTimeout(resolve, 1500));
                
                showAlert('Appointment request submitted successfully! We will contact you shortly.', 'success');
                appointmentForm.reset();
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = 'Submit Request';
            }
        });
    }
}

/**
 * Contact Form Functions
 */
function initContactForm() {
    const contactForm = document.getElementById('contactForm');
    
    if (contactForm) {
        contactForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const submitBtn = contactForm.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Sending...';

            try {
                // Simulate form submission (replace with actual API call)
                await new Promise(resolve => setTimeout(resolve, 1500));
                
                showAlert('Message sent successfully! We will get back to you soon.', 'success');
                contactForm.reset();
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = 'Send Message';
            }
        });
    }
}

/**
 * Department filter
 */
function initDepartmentFilter() {
    const filterButtons = document.querySelectorAll('.filter-btn');
    const departmentCards = document.querySelectorAll('.department-card');

    filterButtons.forEach(button => {
        button.addEventListener('click', function() {
            const filter = this.getAttribute('data-filter');
            
            // Update active button
            filterButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            
            // Filter cards
            departmentCards.forEach(card => {
                const category = card.getAttribute('data-category');
                if (filter === 'all' || category === filter) {
                    card.style.display = 'block';
                    card.classList.add('fade-in');
                } else {
                    card.style.display = 'none';
                }
            });
        });
    });
}

/**
 * Doctor search
 */
function initDoctorSearch() {
    const searchInput = document.getElementById('doctorSearch');
    const doctorCards = document.querySelectorAll('.doctor-card');

    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            
            doctorCards.forEach(card => {
                const name = card.querySelector('.doctor-name').textContent.toLowerCase();
                const specialty = card.querySelector('.doctor-specialty').textContent.toLowerCase();
                
                if (name.includes(searchTerm) || specialty.includes(searchTerm)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }
}

/**
 * Back to top button
 */
function initBackToTop() {
    const backToTopBtn = document.getElementById('backToTop');
    
    if (backToTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 300) {
                backToTopBtn.style.display = 'block';
                backToTopBtn.classList.add('fade-in');
            } else {
                backToTopBtn.style.display = 'none';
            }
        });

        backToTopBtn.addEventListener('click', function() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
}

// Export functions for use in templates
window.initSymptomChecker = initSymptomChecker;
window.initAppointmentForm = initAppointmentForm;
window.initContactForm = initContactForm;
window.initDepartmentFilter = initDepartmentFilter;
window.initDoctorSearch = initDoctorSearch;
window.initBackToTop = initBackToTop;
