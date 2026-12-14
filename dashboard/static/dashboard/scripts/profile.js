document.addEventListener('DOMContentLoaded', function () {
    const fileInput = document.getElementById('profile-image-input');
    const avatarImg = document.getElementById('profile-avatar-img');
    const placeholder = document.getElementById('profile-avatar-placeholder');
    const container = document.querySelector('.avatar-container');
    const saveBtn = document.getElementById('save-avatar-btn');

    if (fileInput) {
        fileInput.addEventListener('change', function () {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function (e) {
                    if (avatarImg) {
                        avatarImg.src = e.target.result;
                    } else if (container) {
                        // Create image element if it was a placeholder
                        const newImg = document.createElement('img');
                        newImg.src = e.target.result;
                        newImg.alt = "Profile Image";
                        newImg.className = "avatar-image";
                        newImg.id = "profile-avatar-img";
                        
                        if (placeholder) {
                            placeholder.style.display = 'none';
                        }
                        container.insertBefore(newImg, container.firstChild);
                    }
                    if (saveBtn) {
                        saveBtn.style.display = 'inline-block';
                    }
                }
                reader.readAsDataURL(file);
            }
        });
    }
});
