// Global Frontend Scripts
document.addEventListener("DOMContentLoaded", function() {
    // Add micro-animations or custom behaviors here
    
    // Auto-dismiss Flash Alerts
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert:not(.alert-danger)');
        alerts.forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
});
