document.addEventListener("DOMContentLoaded", function() {
    const renderContainers = document.querySelectorAll('.captcha-render-container');
    
    renderContainers.forEach(container => {
        const block = container.closest('.captcha-block');
        const img = container.querySelector('img.captcha');
        const hiddenInput = container.querySelector('input[type="hidden"]');
        const textInput = container.querySelector('input[type="text"]');
        
        const imgDest = block.querySelector('.captcha-image-dest');
        const inputDest = block.querySelector('.captcha-input-dest');
        
        if(img && textInput && imgDest && inputDest) {
            // Style the text input like other form controls
            textInput.className = "form-control";
            textInput.placeholder = "Enter characters shown in image";
            
            // Move elements
            imgDest.appendChild(img);
            
            // Replace the placeholder span with the actual inputs
            inputDest.replaceWith(hiddenInput, textInput);
            
            // Remove the container
            container.remove();
        }
        
        // Refresh functionality
        const refreshBtn = block.querySelector('.refresh-captcha-btn');
        if(refreshBtn && img && hiddenInput) {
            refreshBtn.addEventListener('click', function(e) {
                e.preventDefault();
                const icon = refreshBtn.querySelector('i');
                if(icon) {
                    icon.style.transition = 'transform 0.4s';
                    icon.style.transform = 'rotate(360deg)';
                    setTimeout(() => {
                        icon.style.transition = 'none';
                        icon.style.transform = 'rotate(0deg)';
                    }, 400);
                }
                
                fetch('/captcha/refresh/', { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
                .then(res => res.json())
                .then(data => {
                    img.src = data.image_url;
                    hiddenInput.value = data.key;
                })
                .catch(err => console.error("Error refreshing captcha:", err));
            });
        }
    });
});
