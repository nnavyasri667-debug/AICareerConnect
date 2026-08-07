/**
 * chat.js — AI Chat Interface Logic
 * ====================================
 * Handles sending messages, displaying responses,
 * auto-growing textarea, suggestion chips, and
 * new session creation.
 */

document.addEventListener('DOMContentLoaded', () => {
    const messageInput = document.getElementById('message-input');
    const sendBtn = document.getElementById('send-btn');
    const chatMessages = document.getElementById('chat-messages');
    const newSessionBtn = document.getElementById('new-session-btn');
    const inputStatus = document.getElementById('input-status');

    // ─── Send message on button click or Enter key ───
    sendBtn.addEventListener('click', () => sendMessage());

    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // ─── Auto-resize textarea ───
    messageInput.addEventListener('input', () => {
        messageInput.style.height = 'auto';
        messageInput.style.height = Math.min(messageInput.scrollHeight, 150) + 'px';
    });

    // ─── Suggestion chips ───
    document.querySelectorAll('.chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const message = chip.dataset.message;
            if (message) {
                messageInput.value = message;
                sendMessage();
            }
        });
    });

    // ─── New session ───
    if (newSessionBtn) {
        newSessionBtn.addEventListener('click', async () => {
            try {
                const response = await fetch('/chat/api/new-session', { method: 'POST' });
                if (response.ok) {
                    window.location.reload();
                }
            } catch (error) {
                console.error('Failed to create new session:', error);
            }
        });
    }

    // ─── Scroll to bottom on load ───
    scrollToBottom();

    /**
     * Send a message to the AI backend.
     */
    async function sendMessage(inputMethod = 'text') {
        const message = messageInput.value.trim();
        if (!message) return;

        // Clear input
        messageInput.value = '';
        messageInput.style.height = 'auto';

        // Remove welcome screen if visible
        const welcome = document.getElementById('chat-welcome');
        if (welcome) welcome.remove();

        // Add user message to UI
        appendMessage('user', message, inputMethod);

        // Show typing indicator
        const typingId = showTypingIndicator();
        setStatus('AI is thinking...');

        try {
            const response = await fetch('/chat/api/send', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message, input_method: inputMethod }),
            });

            const data = await response.json();

            // Remove typing indicator
            removeTypingIndicator(typingId);

            if (response.ok) {
                appendMessage('assistant', data.response);
                setStatus('');

                // Offer TTS for the response
                if (window.SpeechHelper && data.response) {
                    window.SpeechHelper.lastResponse = data.response;
                }
            } else {
                appendMessage('assistant', `⚠️ Error: ${data.error || 'Something went wrong.'}`);
                setStatus('');
            }
        } catch (error) {
            removeTypingIndicator(typingId);
            appendMessage('assistant', '⚠️ Network error. Please try again.');
            setStatus('');
            console.error('Send message error:', error);
        }
    }

    /**
     * Append a message bubble to the chat.
     */
    function appendMessage(role, content, inputMethod = 'text') {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${role}`;
        messageDiv.style.animation = 'fadeIn 0.3s ease';

        const avatar = role === 'user' ? '👤' : '🤖';
        const time = new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
        const speechBadge = inputMethod === 'speech'
            ? '<span class="badge badge-speech">🎤 Voice</span>'
            : '';

        // For assistant messages, add a TTS button
        const ttsButton = role === 'assistant'
            ? `<button class="btn btn-ghost btn-sm tts-btn" onclick="window.SpeechHelper?.speak('${escapeForAttr(content)}')" title="Listen">🔊</button>`
            : '';

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-text">${escapeHtml(content)}</div>
                <div class="message-meta">
                    ${time} ${speechBadge} ${ttsButton}
                </div>
            </div>
        `;

        chatMessages.appendChild(messageDiv);
        scrollToBottom();
    }

    /**
     * Show a typing indicator.
     */
    function showTypingIndicator() {
        const id = 'typing-' + Date.now();
        const div = document.createElement('div');
        div.className = 'message message-assistant';
        div.id = id;
        div.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="message-text" style="display: flex; gap: 4px; align-items: center;">
                    <span class="spinner"></span>
                    <span style="color: var(--text-muted); font-size: 0.85rem;">Thinking...</span>
                </div>
            </div>
        `;
        chatMessages.appendChild(div);
        scrollToBottom();
        return id;
    }

    /**
     * Remove a typing indicator by ID.
     */
    function removeTypingIndicator(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    /**
     * Set the input status text.
     */
    function setStatus(text) {
        if (inputStatus) inputStatus.textContent = text;
    }

    /**
     * Scroll chat to the bottom.
     */
    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    /**
     * Escape HTML to prevent XSS.
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Escape text for use in HTML attributes.
     */
    function escapeForAttr(text) {
        return text.replace(/'/g, "\\'").replace(/\n/g, ' ').substring(0, 500);
    }

    // Expose sendMessage for speech.js integration
    window.ChatApp = { sendMessage };
});
