// Determine WebSocket protocol based on current protocol
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}//${window.location.host}/ws`;

let ws = null;
let isConnected = false;

const chatBox = document.getElementById('chatBox');
const commandInput = document.getElementById('commandInput');
const sendBtn = document.getElementById('sendBtn');
const requestForm = document.getElementById('requestForm');
const statusElement = document.getElementById('status');

// Initialize WebSocket connection
function initWebSocket() {
    try {
        ws = new WebSocket(wsUrl);

        ws.onopen = () => {
            isConnected = true;
            updateStatus(true);
            console.log('WebSocket connected');
        };

        ws.onmessage = (event) => {
            handleServerMessage(JSON.parse(event.data));
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            addMessage(
                'Error connecting to server. Please refresh the page.',
                'bot',
                true
            );
        };

        ws.onclose = () => {
            isConnected = false;
            updateStatus(false);
            console.log('WebSocket disconnected');
            // Try to reconnect after 3 seconds
            setTimeout(initWebSocket, 3000);
        };
    } catch (error) {
        console.error('Failed to create WebSocket:', error);
        updateStatus(false);
    }
}

// Handle messages from server
function handleServerMessage(message) {
    if (message.type === 'status') {
        // Show loading status
        addMessage(message.message, 'bot');
    } else if (message.type === 'response') {
        // Display the response
        displayResponse(message);
    } else if (message.type === 'error') {
        // Display error
        addMessage(message.error || 'An error occurred', 'bot', true);
    }
}

// Display HTTP response
function displayResponse(response) {
    let responseHtml = '';

    // Status code
    const statusClass =
        response.status_code >= 200 && response.status_code < 300
            ? ''
            : 'error';
    responseHtml += `<div class="response-status ${statusClass}">Status: ${response.status_code || 'No Response'}</div>`;

    // Headers
    if (response.headers && Object.keys(response.headers).length > 0) {
        responseHtml += '<div class="response-headers">';
        responseHtml += '<h4>Headers:</h4>';
        for (const [key, value] of Object.entries(response.headers)) {
            responseHtml += `<div class="header-item"><span class="header-key">${escapeHtml(key)}:</span> <span>${escapeHtml(String(value))}</span></div>`;
        }
        responseHtml += '</div>';
    }

    // Body
    if (response.body) {
        responseHtml += `<div><strong>Body:</strong></div>`;
        responseHtml += `<div class="response-block">${escapeHtml(response.body)}</div>`;
    }

    // Error
    if (response.error) {
        responseHtml += `<div class="response-status error">${escapeHtml(response.error)}</div>`;
    }

    addMessage(responseHtml, 'bot', false, true);
}

// Add message to chat
function addMessage(content, sender = 'bot', isError = false, isHtml = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message ${isError ? 'error' : ''}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    if (isHtml) {
        contentDiv.innerHTML = content;
    } else {
        contentDiv.textContent = content;
    }

    messageDiv.appendChild(contentDiv);

    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
    });

    messageDiv.appendChild(timeDiv);
    chatBox.appendChild(messageDiv);

    // Scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Send request to server
function sendRequest(e) {
    e.preventDefault();

    const command = commandInput.value.trim();

    if (!command) {
        return;
    }

    if (!isConnected) {
        addMessage('Not connected to server. Please try again.', 'bot', true);
        return;
    }

    // Display user message
    addMessage(command, 'user');

    // Clear input
    commandInput.value = '';

    // Disable send button
    sendBtn.disabled = true;

    try {
        // Send to server
        ws.send(JSON.stringify({ command: command }));
    } catch (error) {
        console.error('Error sending message:', error);
        addMessage('Error sending request. Please try again.', 'bot', true);
        sendBtn.disabled = false;
    }

    // Re-enable button after a short delay
    setTimeout(() => {
        sendBtn.disabled = false;
        commandInput.focus();
    }, 100);
}

// Update connection status
function updateStatus(connected) {
    if (connected) {
        statusElement.textContent = 'Connected';
        statusElement.className = 'status-connected';
        commandInput.disabled = false;
        sendBtn.disabled = false;
    } else {
        statusElement.textContent = 'Disconnected';
        statusElement.className = 'status-disconnected';
        commandInput.disabled = true;
        sendBtn.disabled = true;
    }
}

// Escape HTML special characters
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Event listeners
requestForm.addEventListener('submit', sendRequest);

// Focus input on load
commandInput.focus();

// Initialize WebSocket on page load
window.addEventListener('load', () => {
    initWebSocket();
});

// Clean up on page unload
window.addEventListener('beforeunload', () => {
    if (ws) {
        ws.close();
    }
});
