const chatBox = document.getElementById('chatBox');
const promptInput = document.getElementById('promptInput');
const sendBtn = document.getElementById('sendBtn');
const apiKeyInput = document.getElementById('apiKey');

// Auto-resize textarea
promptInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
});

// Handle Enter to send
promptInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

sendBtn.addEventListener('click', sendMessage);

function addMessage(content, type, meta = null) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${type}-message`;
    
    let innerHTML = `<div class="message-content">${content.replace(/\n/g, '<br>')}</div>`;
    
    if (meta) {
        const sourceClass = meta.source ? meta.source.toLowerCase() : '';
        innerHTML += `
            <div class="message-meta">
                <span class="badge ${sourceClass}">Source: ${meta.source || 'Unknown'}</span>
                ${meta.model ? `<span class="badge">Model: ${meta.model}</span>` : ''}
            </div>
        `;
    }
    
    msgDiv.innerHTML = innerHTML;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function addLoadingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.id = 'loadingIndicator';
    indicator.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
    chatBox.appendChild(indicator);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function removeLoadingIndicator() {
    const indicator = document.getElementById('loadingIndicator');
    if (indicator) indicator.remove();
}

async function sendMessage() {
    const text = promptInput.value.trim();
    if (!text) return;
    
    const apiKey = apiKeyInput.value.trim();
    if (!apiKey) {
        addMessage("Please enter a Team API Key in the top right to continue.", 'system');
        return;
    }

    // Add user message to UI
    addMessage(text, 'user');
    promptInput.value = '';
    promptInput.style.height = 'auto';
    
    // Add loading indicator
    addLoadingIndicator();

    try {
        const response = await fetch('/v1/chat/completions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'x-api-key': apiKey
            },
            body: JSON.stringify({
                messages: [{ role: 'user', content: text }]
            })
        });

        const data = await response.json();
        removeLoadingIndicator();

        if (response.ok) {
            addMessage(data.response, 'assistant', {
                source: data.source,
                model: data.model
            });
        } else {
            addMessage(`Error: ${data.detail}`, 'system');
        }
    } catch (error) {
        removeLoadingIndicator();
        addMessage(`Connection failed: ${error.message}`, 'system');
    }
}
