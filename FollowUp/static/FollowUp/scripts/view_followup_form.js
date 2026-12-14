document.addEventListener("DOMContentLoaded", () => {
    const printButton = document.getElementById("print-followup-record");
    if (printButton) printButton.addEventListener("click", () => window.print());
});
