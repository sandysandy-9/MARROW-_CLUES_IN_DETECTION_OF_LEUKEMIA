document.addEventListener("DOMContentLoaded", () => {
    console.log("Marrow-OS JavaScript Loaded");

    // Theme Toggle Logic
    const themeToggleBtn = document.getElementById("theme-toggle");
    const htmlElement = document.documentElement;
    
    // Check saved preference
    const savedTheme = localStorage.getItem("theme");
    if (savedTheme) {
        htmlElement.setAttribute("data-theme", savedTheme);
        updateIcon(savedTheme);
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", () => {
            const currentTheme = htmlElement.getAttribute("data-theme");
            const newTheme = currentTheme === "dark" ? "light" : "dark";
            
            htmlElement.setAttribute("data-theme", newTheme);
            localStorage.setItem("theme", newTheme);
            updateIcon(newTheme);
        });
    }

    function updateIcon(theme) {
        if (themeToggleBtn) {
            themeToggleBtn.textContent = theme === "dark" ? "☀️" : "🌙";
        }
    }

    // Flash Messages Auto-Dismiss
    setTimeout(() => {
        let alerts = document.querySelectorAll(".flash-messages");
        alerts.forEach(alert => {
            alert.style.opacity = "0";
            setTimeout(() => alert.style.display = "none", 500); // Wait for fade out
        });
    }, 3000);
});
