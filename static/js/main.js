// Main JavaScript file for SnakyFix

// Global variables
let isAnalyzing = false;

// Utility functions
function showAlert(message, type = 'info') {
    const alertContainer = document.getElementById('alert-container');
    if (!alertContainer) return;
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    alertContainer.appendChild(alertDiv);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Prevent double submissions
function preventDoubleSubmit(formElement) {
    const submitButton = formElement.querySelector('button[type="submit"]');
    if (submitButton) {
        submitButton.disabled = true;
        const originalText = submitButton.innerHTML;
        submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
        
        setTimeout(() => {
            submitButton.disabled = false;
            submitButton.innerHTML = originalText;
        }, 3000);
    }
}

// Form validation helpers
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePassword(password) {
    return password.length >= 6;
}

// Enhanced form validation for registration
document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.querySelector('form[action*="register"]');
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            const username = this.querySelector('#username').value.trim();
            const email = this.querySelector('#email').value.trim();
            const password = this.querySelector('#password').value;
            const confirmPassword = this.querySelector('#confirm_password').value;
            
            let isValid = true;
            let errorMessage = '';
            
            if (username.length < 3) {
                isValid = false;
                errorMessage = 'Username must be at least 3 characters long.';
            } else if (!validateEmail(email)) {
                isValid = false;
                errorMessage = 'Please enter a valid email address.';
            } else if (!validatePassword(password)) {
                isValid = false;
                errorMessage = 'Password must be at least 6 characters long.';
            } else if (password !== confirmPassword) {
                isValid = false;
                errorMessage = 'Passwords do not match.';
            }
            
            if (!isValid) {
                e.preventDefault();
                showAlert(errorMessage, 'danger');
                return false;
            }
            
            preventDoubleSubmit(this);
        });
    }
    
    // Enhanced form validation for login
    const loginForm = document.querySelector('form[action*="login"]');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            const username = this.querySelector('#username').value.trim();
            const password = this.querySelector('#password').value;
            
            if (!username || !password) {
                e.preventDefault();
                showAlert('Please enter both username and password.', 'danger');
                return false;
            }
            
            preventDoubleSubmit(this);
        });
    }
});

// Code editor enhancements
function setupCodeEditor() {
    // Add keyboard shortcuts
    if (typeof codeEditor !== 'undefined') {
        codeEditor.setOption('extraKeys', {
            'Ctrl-Enter': function() {
                analyzeCode();
            },
            'Cmd-Enter': function() {
                analyzeCode();
            },
            'F5': function() {
                analyzeCode();
            }
        });
        
        // Auto-save to localStorage
        codeEditor.on('change', function() {
            localStorage.setItem('snakyfix_code', codeEditor.getValue());
        });
        
        // Restore code from localStorage
        const savedCode = localStorage.getItem('snakyfix_code');
        if (savedCode && !codeEditor.getValue().trim()) {
            codeEditor.setValue(savedCode);
        }
    }
}

// Enhanced error handling for AJAX requests
function handleAjaxError(error, context = 'operation') {
    console.error(`Error during ${context}:`, error);
    
    let message = `An error occurred during ${context}.`;
    
    if (error.status === 404) {
        message = 'The requested resource was not found.';
    } else if (error.status === 403) {
        message = 'You do not have permission to perform this action.';
    } else if (error.status === 500) {
        message = 'A server error occurred. Please try again later.';
    } else if (error.status === 0) {
        message = 'Network error. Please check your connection.';
    }
    
    showAlert(message, 'danger');
}

// Progress indicator functions
function showProgress(message = 'Processing...') {
    const progressHtml = `
        <div id="progress-indicator" class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2 text-muted">${message}</p>
        </div>
    `;
    
    const container = document.getElementById('results-container') || document.body;
    container.insertAdjacentHTML('beforeend', progressHtml);
}

function hideProgress() {
    const progressIndicator = document.getElementById('progress-indicator');
    if (progressIndicator) {
        progressIndicator.remove();
    }
}

// Enhanced download functionality
function downloadFile(url, filename) {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.style.display = 'none';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showAlert('Download started successfully!', 'success');
}

// Clipboard functionality
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(() => {
            showAlert('Copied to clipboard!', 'success');
        }).catch(err => {
            console.error('Failed to copy: ', err);
            fallbackCopyTextToClipboard(text);
        });
    } else {
        fallbackCopyTextToClipboard(text);
    }
}

function fallbackCopyTextToClipboard(text) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.top = '0';
    textArea.style.left = '0';
    textArea.style.position = 'fixed';
    
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    
    try {
        document.execCommand('copy');
        showAlert('Copied to clipboard!', 'success');
    } catch (err) {
        console.error('Fallback: Could not copy text: ', err);
        showAlert('Failed to copy to clipboard.', 'danger');
    }
    
    document.body.removeChild(textArea);
}

// Local storage helpers
function saveToLocalStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
        console.error('Failed to save to localStorage:', error);
    }
}

function loadFromLocalStorage(key, defaultValue = null) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : defaultValue;
    } catch (error) {
        console.error('Failed to load from localStorage:', error);
        return defaultValue;
    }
}

// Theme helpers
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-bs-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    document.documentElement.setAttribute('data-bs-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

function loadTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-bs-theme', savedTheme);
}

// Initialize theme on page load
document.addEventListener('DOMContentLoaded', function() {
    loadTheme();
    setupCodeEditor();
    
    // Setup tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Setup popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
});

// Debounce function for performance
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction() {
        const context = this;
        const args = arguments;
        
        const later = function() {
            timeout = null;
            if (!immediate) func.apply(context, args);
        };
        
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        
        if (callNow) func.apply(context, args);
    };
}

// Enhanced analytics (placeholder for future implementation)
function trackEvent(eventName, eventData = {}) {
    // This is a placeholder for analytics tracking
    console.log('Event tracked:', eventName, eventData);
    
    // You can integrate with analytics services here
    // Example: gtag('event', eventName, eventData);
}

// Service worker registration (for future PWA features)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
        // Uncomment when you have a service worker
        // navigator.serviceWorker.register('/sw.js')
        //     .then(function(registration) {
        //         console.log('SW registered: ', registration);
        //     })
        //     .catch(function(registrationError) {
        //         console.log('SW registration failed: ', registrationError);
        //     });
    });
}

// Export functions for use in other scripts
window.SnakyFix = {
    showAlert,
    copyToClipboard,
    downloadFile,
    handleAjaxError,
    showProgress,
    hideProgress,
    trackEvent,
    saveToLocalStorage,
    loadFromLocalStorage
};
