/**
 * Resume Analyzer - Main Application JavaScript
 * Handles theme management, form submission, client-side interactions
 */

document.addEventListener('DOMContentLoaded', function () {
    // Initialize components
    initializeTheme();
    initializeFormHandling();
    initializeDeleteButtons();
    initializeHistorySearch();
    initializeCharts();
});

/**
 * Theme Management
 * Handles dark/light mode switching with localStorage persistence
 */
function initializeTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    const root = document.documentElement;
    const STORAGE_KEY = 'resume-analyzer-theme';
    
    function applyTheme(theme) {
        root.setAttribute('data-theme', theme);
        localStorage.setItem(STORAGE_KEY, theme);
        
        // Update Chart.js defaults for dark mode
        if (window.Chart && Chart.defaults) {
            const textColor = getComputedStyle(root).getPropertyValue('--chart-text').trim() || '#0f172a';
            Chart.defaults.color = textColor;
            
            // Redraw all existing charts
            Chart.helpers.each(Chart.instances, function (instance) {
                instance.update();
            });
        }
        
        // Update Bootstrap dark mode
        const isDark = theme === 'dark';
        document.documentElement.style.colorScheme = isDark ? 'dark' : 'light';
    }
    
    // Load saved theme or default to light
    const savedTheme = localStorage.getItem(STORAGE_KEY) || 'light';
    applyTheme(savedTheme);
    
    // Setup theme toggle listener
    if (themeToggle) {
        themeToggle.checked = savedTheme === 'dark';
        themeToggle.addEventListener('change', function () {
            const newTheme = themeToggle.checked ? 'dark' : 'light';
            applyTheme(newTheme);
            console.log('Theme changed to:', newTheme);
        });
    }
}

/**
 * Form Handling
 * Shows loading overlay during form submission
 */
function initializeFormHandling() {
    const form = document.getElementById('analysis-form');
    const loader = document.getElementById('loading-overlay');
    
    if (form && loader) {
        form.addEventListener('submit', function (e) {
            // Basic client-side validation
            const resumeInput = form.querySelector('input[name="resume"]');
            const jdInput = form.querySelector('textarea[name="jd"]');
            
            if (!resumeInput.files || !resumeInput.files.length) {
                e.preventDefault();
                showAlert('Please select a PDF file', 'warning');
                return false;
            }
            
            if (!jdInput.value.trim()) {
                e.preventDefault();
                showAlert('Please enter a job description', 'warning');
                return false;
            }
            
            // Show loading state
            loader.classList.remove('d-none');
            form.style.pointerEvents = 'none';
            form.style.opacity = '0.6';
        });
    }
}

/**
 * Delete Button Handler (Consolidated)
 * Handles deletion of analyses from any page
 */
function initializeDeleteButtons() {
    document.querySelectorAll('.delete-btn, .delete-btn-dashboard, .delete-btn-result').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            
            const analysisId = this.getAttribute('data-analysis-id');
            const analysisName = this.getAttribute('data-analysis-name') || 'this analysis';
            
            // Confirm deletion
            if (!confirm(`Are you sure you want to delete "${analysisName}"? This action cannot be undone.`)) {
                return;
            }
            
            // Show loading state
            const originalText = this.innerHTML;
            this.disabled = true;
            this.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Deleting...';
            
            // Send delete request
            fetch(`/delete/${analysisId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Remove row with animation
                    const row = btn.closest('.history-row, .list-group-item, .card');
                    if (row) {
                        row.style.transition = 'opacity 0.3s ease';
                        row.style.opacity = '0.5';
                        setTimeout(() => {
                            row.remove();
                            showAlert(`"${analysisName}" deleted successfully.`, 'success');
                            
                            // Reload page after 1 second to refresh stats
                            setTimeout(() => {
                                location.reload();
                            }, 1000);
                        }, 300);
                    }
                } else {
                    showAlert(`Error: ${data.message || 'Failed to delete'}`, 'danger');
                    btn.disabled = false;
                    btn.innerHTML = originalText;
                }
            })
            .catch(err => {
                console.error('Delete failed:', err);
                showAlert('Failed to delete. Please try again.', 'danger');
                btn.disabled = false;
                btn.innerHTML = originalText;
            });
        });
    });
}

/**
 * History Search
 * Client-side search and filtering for history page
 */
function initializeHistorySearch() {
    const searchInput = document.getElementById('history-search');
    
    if (searchInput) {
        searchInput.addEventListener('input', function () {
            const filter = searchInput.value.toLowerCase();
            const rows = document.querySelectorAll('.history-row');
            let visibleCount = 0;
            
            rows.forEach(function (row) {
                const content = row.textContent.toLowerCase();
                const matches = content.includes(filter);
                row.style.display = matches ? '' : 'none';
                if (matches) visibleCount++;
            });
            
            // Show empty message if no results
            const emptyMessage = document.getElementById('history-empty');
            if (emptyMessage) {
                emptyMessage.style.display = visibleCount === 0 ? 'block' : 'none';
            }
        });
    }
}

/**
 * Chart Initialization
 * Initialize and configure all Chart.js instances
 */
function initializeCharts() {
    // Skill Chart (Result Page)
    const skillChart = document.getElementById('skillChart');
    if (skillChart && window.Chart) {
        try {
            const matched = parseInt(skillChart.getAttribute('data-matched') || 0);
            const missing = parseInt(skillChart.getAttribute('data-missing') || 0);
            
            new Chart(skillChart, {
                type: 'doughnut',
                data: {
                    labels: ['Matched Skills', 'Missing Skills'],
                    datasets: [{
                        label: 'Skills',
                        data: [matched, missing],
                        backgroundColor: [
                            'rgba(20, 184, 166, 0.8)',
                            'rgba(239, 68, 68, 0.8)'
                        ],
                        borderColor: [
                            'rgba(20, 184, 166, 1)',
                            'rgba(239, 68, 68, 1)'
                        ],
                        borderWidth: 2,
                        hoverBorderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                font: { size: 12, weight: '600' },
                                padding: 15,
                                usePointStyle: true
                            }
                        }
                    }
                }
            });
        } catch (err) {
            console.error('Error initializing skill chart:', err);
        }
    }
    
    // Radar Chart (Compare Page)
    const radarChart = document.getElementById('radarChart');
    if (radarChart && window.Chart) {
        try {
            const comparison = window.comparisonData;
            if (comparison && comparison.radar && comparison.radar.length) {
                const labels = ['ATS', 'Match %', 'Quality', 'Matched Skills', 'Missing Skills'];
                
                new Chart(radarChart, {
                    type: 'radar',
                    data: {
                        labels: labels,
                        datasets: comparison.radar.map((item, index) => ({
                            label: item.name,
                            data: item.scores,
                            fill: true,
                            backgroundColor: `rgba(${50 + index * 50}, 123, 255, 0.15)`,
                            borderColor: `rgba(${50 + index * 50}, 123, 255, 1)`,
                            borderWidth: 2,
                            pointBackgroundColor: `rgba(${50 + index * 50}, 123, 255, 1)`,
                            pointBorderColor: '#fff',
                            pointBorderWidth: 2,
                            pointRadius: 5,
                            pointHoverRadius: 7
                        }))
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: {
                                    font: { size: 12, weight: '600' },
                                    padding: 15,
                                    usePointStyle: true
                                }
                            }
                        },
                        scales: {
                            r: {
                                beginAtZero: true,
                                max: 100,
                                ticks: {
                                    font: { size: 11 }
                                },
                                grid: {
                                    color: 'rgba(0, 0, 0, 0.1)'
                                }
                            }
                        }
                    }
                });
            }
        } catch (err) {
            console.error('Error initializing radar chart:', err);
        }
    }
    
    // Bar Chart (Compare Page)
    const barChart = document.getElementById('barChart');
    if (barChart && window.Chart) {
        try {
            const comparison = window.comparisonData;
            if (comparison && comparison.radar && comparison.radar.length) {
                new Chart(barChart, {
                    type: 'bar',
                    data: {
                        labels: comparison.names,
                        datasets: [
                            {
                                label: 'Match %',
                                data: comparison.radar.map(r => r.scores[1]),
                                backgroundColor: 'rgba(37, 99, 235, 0.7)',
                                borderColor: 'rgba(37, 99, 235, 1)',
                                borderWidth: 1
                            },
                            {
                                label: 'ATS Score',
                                data: comparison.radar.map(r => r.scores[0]),
                                backgroundColor: 'rgba(20, 184, 166, 0.7)',
                                borderColor: 'rgba(20, 184, 166, 1)',
                                borderWidth: 1
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: {
                                position: 'top',
                                labels: {
                                    font: { size: 12, weight: '600' },
                                    padding: 15,
                                    usePointStyle: true
                                }
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                max: 100,
                                ticks: {
                                    font: { size: 11 }
                                }
                            }
                        }
                    }
                });
            }
        } catch (err) {
            console.error('Error initializing bar chart:', err);
        }
    }
}

/**
 * Utility Functions
 */

/**
 * Show alert message
 * @param {string} message - Alert message
 * @param {string} type - Alert type (success, danger, warning, info)
 */
function showAlert(message, type = 'info') {
    const alertHTML = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        const alertElement = document.createElement('div');
        alertElement.innerHTML = alertHTML;
        container.insertBefore(alertElement, container.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            const alert = alertElement.querySelector('.alert');
            if (alert) {
                alert.style.transition = 'opacity 0.3s ease';
                alert.style.opacity = '0';
                setTimeout(() => alertElement.remove(), 300);
            }
        }, 5000);
    }
}

/**
 * Format currency
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

/**
 * Format percentage
 */
function formatPercentage(value, decimals = 0) {
    return (value).toFixed(decimals) + '%';
}

// Expose utility functions to window
window.showAlert = showAlert;
window.formatCurrency = formatCurrency;
window.formatPercentage = formatPercentage;

