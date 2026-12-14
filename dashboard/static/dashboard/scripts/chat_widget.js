document.addEventListener('DOMContentLoaded', function() {
    const chatSearchInput = document.getElementById('chat-search');
    const chatUsersList = document.getElementById('chat-users-list');
    const chatEmptyState = document.getElementById('chat-empty-state');
    const chatActiveState = document.getElementById('chat-active-state');
    const chatMessages = document.getElementById('chat-messages');
    const chatInput = document.getElementById('chat-input');
    const chatSendBtn = document.getElementById('chat-send-btn');
    const chatUserName = document.getElementById('chat-user-name');
    const chatUserAvatar = document.getElementById('chat-user-avatar');
    
    let activeUserId = null;
    let pollInterval = null;
    let lastMessageCount = 0;

    if (!chatSearchInput) return; // Exit if widget not on page

    // Function to fetch and render user list
    function loadUserList(query = '', autoOpenFirst = false) {
        fetch(`/dashboard/api/chat/search/?q=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                chatUsersList.innerHTML = '';
                if (data.users && data.users.length > 0) {
                    data.users.forEach((user, index) => {
                        const userEl = document.createElement('div');
                        userEl.className = 'd-flex align-items-center p-2 border-bottom user-chat-item position-relative';
                        userEl.style.cursor = 'pointer';
                        userEl.dataset.userId = user.id;
                        let userAvatarHtml = '';
                        if (user.avatar && user.avatar !== '') {
                            userAvatarHtml = `<img src="${user.avatar}" alt="Avatar" class="rounded-circle me-3" style="width:40px; height:40px; object-fit: cover; border: 1px solid #e9edef;">`;
                        } else {
                            userAvatarHtml = `
                                <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center me-3" style="width:40px; height:40px; font-weight:bold; font-size: 1.1rem; background-color: #007bff !important;">
                                    ${user.name.charAt(0).toUpperCase()}
                                </div>
                            `;
                        }

                        userEl.innerHTML = `
                            ${userAvatarHtml}
                            <div class="flex-grow-1">
                                <div class="fw-bold text-dark" style="font-size: 0.9rem;">${user.name}</div>
                                <div class="text-muted" style="font-size:0.75rem;">${user.role}</div>
                            </div>
                            <div class="unread-badge bg-success text-white rounded-circle d-none align-items-center justify-content-center position-absolute" style="right: 15px; width: 20px; height: 20px; font-size: 0.7rem; font-weight: bold;">0</div>
                        `;
                        userEl.addEventListener('click', () => openChat(user));
                        chatUsersList.appendChild(userEl);
                        
                        // Auto-open first chat if requested
                        if (autoOpenFirst && index === 0 && !activeUserId) {
                            openChat(user);
                        }
                    });
                    
                    // Call pollNotifications immediately to update badges for newly loaded users
                    pollNotifications();
                } else {
                    chatUsersList.innerHTML = '<div class="text-muted small text-center p-3">No chats found.</div>';
                }
            })
            .catch(err => console.error("Error fetching users:", err));
    }

    // 1. Search Users
    chatSearchInput.addEventListener('input', function() {
        const query = this.value.trim();
        loadUserList(query, false);
    });

    // Initial load of recent chats
    loadUserList('', true);

    let activeUserAvatar = null;

    // 2. Open Chat Window
    function openChat(user) {
        // Only reset if we actually switched users
        if (activeUserId !== user.id) {
            lastMessageCount = 0;
        }
        
        activeUserId = user.id;
        activeUserAvatar = user.avatar; // Store for rendering inside messages
        chatUserName.textContent = user.name;
        
        if (user.avatar && user.avatar !== '') {
            chatUserAvatar.innerHTML = `<img src="${user.avatar}" alt="Avatar" class="rounded-circle w-100 h-100" style="object-fit: cover;">`;
            chatUserAvatar.className = "rounded-circle me-2 flex-shrink-0";
            chatUserAvatar.style.width = "28px";
            chatUserAvatar.style.height = "28px";
            chatUserAvatar.style.border = "1px solid #e9edef";
            chatUserAvatar.style.backgroundColor = "transparent";
            chatUserAvatar.style.color = "transparent";
        } else {
            chatUserAvatar.innerHTML = user.name.charAt(0).toUpperCase();
            chatUserAvatar.className = "bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center me-2 flex-shrink-0";
            chatUserAvatar.style.width = "28px";
            chatUserAvatar.style.height = "28px";
            chatUserAvatar.style.fontWeight = "bold";
            chatUserAvatar.style.fontSize = "0.75rem";
            chatUserAvatar.style.border = "none";
        }
        
        chatEmptyState.classList.add('d-none');
        chatActiveState.classList.remove('d-none');
        chatActiveState.classList.add('d-flex');
        
        chatMessages.innerHTML = '<div class="text-center text-muted small p-3">Loading messages...</div>';
        
        loadMessages();
    }

    // 4. Load Messages
    function loadMessages() {
        if (!activeUserId) return;
        
        fetch(`/dashboard/api/chat/history/${activeUserId}/`)
            .then(response => response.json())
            .then(data => {
                if (data.messages) {
                    const currentCount = data.messages.length;
                    
                    // Only re-render if there are new messages
                    if (currentCount !== lastMessageCount) {
                        chatMessages.innerHTML = '';
                        data.messages.forEach(msg => {
                            const isMe = msg.sender_id !== activeUserId;
                            const msgEl = document.createElement('div');
                            msgEl.className = `d-flex mb-2 ${isMe ? 'justify-content-end' : 'justify-content-start'}`;
                            
                            // WhatsApp ticks logic
                            let ticksHtml = '';
                            if (isMe) {
                                if (msg.is_read) {
                                    // Double blue tick
                                    ticksHtml = `<i class="fa-solid fa-check-double ms-1" style="color: #53bdeb; font-size: 0.7rem;"></i>`;
                                } else {
                                    // Single grey tick
                                    ticksHtml = `<i class="fa-solid fa-check ms-1" style="color: #8696a0; font-size: 0.7rem;"></i>`;
                                }
                            }
                            
                            // Render incoming avatar
                            let avatarHtml = '';
                            if (!isMe) {
                                if (activeUserAvatar && activeUserAvatar !== '') {
                                    avatarHtml = `<img src="${activeUserAvatar}" alt="Avatar" class="rounded-circle me-2 flex-shrink-0" style="width:28px; height:28px; object-fit: cover; align-self: flex-end; margin-bottom: 2px;">`;
                                } else {
                                    avatarHtml = `
                                        <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center me-2 flex-shrink-0" style="width:28px; height:28px; font-weight:bold; font-size: 0.75rem; align-self: flex-end; margin-bottom: 2px;">
                                            ${chatUserName.textContent.charAt(0).toUpperCase()}
                                        </div>
                                    `;
                                }
                            }
                            
                            msgEl.innerHTML = `
                                ${avatarHtml}
                                <div class="p-2 rounded shadow-sm" style="max-width: 75%; ${isMe ? 'background-color: #dcf8c6; color: #303030; border-bottom-right-radius: 0 !important;' : 'background-color: #ffffff; color: #303030; border-bottom-left-radius: 0 !important;'}">
                                    <div class="small" style="word-wrap: break-word;">${msg.content}</div>
                                    <div class="text-end text-muted d-flex justify-content-end align-items-center" style="font-size: 0.65rem; margin-top: 2px;">
                                        <span>${msg.timestamp}</span>
                                        ${ticksHtml}
                                    </div>
                                </div>
                            `;
                            chatMessages.appendChild(msgEl);
                        });
                        chatMessages.scrollTop = chatMessages.scrollHeight;
                        lastMessageCount = currentCount;
                    }
                }
            })
            .catch(err => console.error("Error loading messages:", err));
    }

    // 5. Send Message
    function sendMessage() {
        const content = chatInput.value.trim();
        if (!content || !activeUserId) return;
        
        chatInput.value = '';
        const currentUserId = document.body.dataset.userId; // Ensure body has data-user-id={{ request.user.id }}
        
        // Optimistic UI update with single grey tick
        const tempMsgEl = document.createElement('div');
        tempMsgEl.className = 'd-flex mb-2 justify-content-end';
        tempMsgEl.innerHTML = `
            <div class="p-2 rounded shadow-sm opacity-75" style="max-width: 80%; background-color: #dcf8c6; color: #303030; border-bottom-right-radius: 0 !important;">
                <div class="small" style="word-wrap: break-word;">${content}</div>
                <div class="text-end text-muted d-flex justify-content-end align-items-center" style="font-size: 0.65rem; margin-top: 2px;">
                    <span>Sending...</span>
                    <i class="fa-solid fa-check ms-1" style="color: #8696a0; font-size: 0.7rem;"></i>
                </div>
            </div>
        `;
        chatMessages.appendChild(tempMsgEl);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

        fetch('/dashboard/api/chat/send/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                receiver_id: activeUserId,
                content: content
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                loadMessages(); // Reload actual state
            } else {
                console.error("Failed to send message:", data.error);
                tempMsgEl.remove(); // Remove optimistic on fail
                alert("Failed to send message.");
            }
        })
        .catch(err => {
            console.error("Error sending:", err);
            tempMsgEl.remove();
        });
    }

    // 6. Notification System
    let notifiedMessageIds = new Set();
    
    function pollNotifications() {
        fetch('/dashboard/api/chat/unread/')
            .then(response => response.json())
            .then(data => {
                // Update unread badges in the user list
                document.querySelectorAll('.user-chat-item').forEach(el => {
                    const uid = parseInt(el.dataset.userId);
                    const badge = el.querySelector('.unread-badge');
                    if (data.unread_per_sender && data.unread_per_sender[uid] && uid !== activeUserId) {
                        badge.textContent = data.unread_per_sender[uid];
                        badge.classList.remove('d-none');
                        badge.classList.add('d-flex');
                    } else {
                        badge.classList.add('d-none');
                        badge.classList.remove('d-flex');
                    }
                });

                if (data.total_unread > 0) {
                    // Try to show browser notification
                    if (Notification.permission === 'granted') {
                        // In a real app we'd track the exact new message ID to avoid spamming
                        // For simplicity, we just rely on active chat to clear the unread count
                    } else if (Notification.permission !== 'denied') {
                        Notification.requestPermission();
                    }
                }
            })
            .catch(err => console.error("Notification polling error:", err));
    }
    
    // Request permission on load
    if ("Notification" in window && Notification.permission !== "denied") {
        Notification.requestPermission();
    }
    
    // Start global notification polling every 5 seconds
    setInterval(pollNotifications, 5000);
    
    // Also poll active chat messages if we have one, otherwise loadMessage won't be called
    setInterval(() => {
        if (activeUserId) loadMessages();
    }, 3000);

    if (chatSendBtn) {
        chatSendBtn.addEventListener('click', sendMessage);
    }

    if (chatInput) {
        chatInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }

    // 7. Emoji Picker
    const emojiBtn = document.getElementById('chat-emoji-btn');
    let pickerEl = null;
    
    // Most popular emojis
    const EMOJIS = ["😀","😁","😂","🤣","😊","😇","😉","😍","😘","😋","😎","😢","😭","😡","👍","👎","👏","🤝","🙏","🔥","✨","🎉","💯","❤️","💔"];
    
    if (emojiBtn && chatInput) {
        emojiBtn.addEventListener('click', () => {
            if (pickerEl) {
                // Toggle visibility
                pickerEl.style.display = pickerEl.style.display === 'none' ? 'block' : 'none';
            } else {
                // Create custom static picker dynamically
                pickerEl = document.createElement('div');
                pickerEl.className = 'shadow rounded bg-white p-2 border';
                pickerEl.style.position = 'absolute';
                pickerEl.style.bottom = '50px';
                pickerEl.style.left = '10px';
                pickerEl.style.width = '200px';
                pickerEl.style.zIndex = '9999';
                pickerEl.style.display = 'grid';
                pickerEl.style.gridTemplateColumns = 'repeat(5, 1fr)';
                pickerEl.style.gap = '5px';
                
                EMOJIS.forEach(emoji => {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = 'btn btn-light btn-sm p-1';
                    btn.style.fontSize = '1.2rem';
                    btn.textContent = emoji;
                    btn.addEventListener('click', () => {
                        chatInput.value += emoji;
                        chatInput.focus();
                    });
                    pickerEl.appendChild(btn);
                });
                
                document.getElementById('chat-active-state').appendChild(pickerEl);
            }
        });
        
        // Hide picker when clicking outside
        document.addEventListener('click', (e) => {
            if (pickerEl && e.target !== emojiBtn && !emojiBtn.contains(e.target) && !pickerEl.contains(e.target)) {
                pickerEl.style.display = 'none';
            }
        });
    }
    
    // Add hover effect style dynamically
    const style = document.createElement('style');
    style.innerHTML = `
        .user-chat-item:hover {
            background-color: #f5f6f6;
        }
        #chat-messages::-webkit-scrollbar {
            width: 5px;
        }
        #chat-messages::-webkit-scrollbar-thumb {
            background: rgba(0,0,0,0.2);
            border-radius: 10px;
        }
        #chat-users-list::-webkit-scrollbar {
            width: 5px;
        }
        #chat-users-list::-webkit-scrollbar-thumb {
            background: rgba(0,0,0,0.1);
            border-radius: 10px;
        }
    `;
    document.head.appendChild(style);
});
