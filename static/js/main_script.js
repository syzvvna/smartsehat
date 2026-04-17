const chatArea     = document.getElementById('chatArea');
const chatMessages = document.getElementById('chatMessages');

function sendChat() {
    const input = document.getElementById('chatInput');
    const text  = input.value.trim();
    if (!text) return;

    appendMessage('user', text);
    input.value = '';
    showTyping();

    fetch('/chat', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ user_input: text })
    })
    .then(r => r.json())
    .then(data => {
        removeTyping();
        appendMessage('bot', data.chatbot_response);
    })
    .catch(() => {
        removeTyping();
        appendMessage('bot', 'Sorry, something went wrong. Please try again.');
    });
}

function sendQuick(text) {
    document.getElementById('chatInput').value = text;
    sendChat();
}

function checkEnter(e) {
    if (e.key === 'Enter') sendChat();
}

function appendMessage(sender, text) {
    const wrapper = document.createElement('div');
    wrapper.className = `flex msg-appear ${sender === 'user' ? 'justify-end' : 'justify-start'}`;

    const bubble = document.createElement('div');
    bubble.className = sender === 'user'
        ? 'user-bubble px-4 py-3 max-w-sm text-sm text-white leading-relaxed'
        : 'bot-bubble px-4 py-3 max-w-sm text-sm text-gray-700 leading-relaxed';
    bubble.innerHTML = formatText(text);

    wrapper.appendChild(bubble);
    chatMessages.appendChild(wrapper);
    chatArea.scrollTop = chatArea.scrollHeight;
}

function formatText(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
}

function showTyping() {
    const wrapper = document.createElement('div');
    wrapper.id = 'typingIndicator';
    wrapper.className = 'flex justify-start';
    wrapper.innerHTML = `
        <div class="bot-bubble px-4 py-3">
            <div class="flex gap-1 items-center h-4">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
            </div>
        </div>`;
    chatMessages.appendChild(wrapper);
    chatArea.scrollTop = chatArea.scrollHeight;
}

function removeTyping() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}
