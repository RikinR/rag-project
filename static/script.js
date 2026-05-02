// DOM Elements
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');
const newChatBtn = document.getElementById('newChatBtn');
const loadingOverlay = document.getElementById('loadingOverlay');

// State
let conversation = [];
let currentSources = [];

// Event Listeners
sendBtn.addEventListener('click', sendMessage);
clearHistoryBtn.addEventListener('click', openConfirmModal);
newChatBtn.addEventListener('click', openConfirmModal);

// Auto-resize textarea
messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
});

// Send on Enter, new line on Shift+Enter
messageInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

/**
 * Send message and get response from backend
 */
async function sendMessage(customMessage = null) {
    const message = customMessage || messageInput.value.trim();
    
    if (!message) return;
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Remove welcome message on first message
    const welcomeMsg = document.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    // Display user message
    displayMessage(message, 'user');
    
    // Show loading
    showLoading();
    
    try {
        // Send to backend
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });
        
        if (!response.ok) {
            throw new Error('Failed to get response');
        }
        
        const data = await response.json();
        
        // Display AI response
        displayMessage(data.response, 'assistant');
    
        // Update conversation
        conversation = data.history;
        
    } catch (error) {
        console.error('Error:', error);
        displayMessage('Sorry, I encountered an error. Please try again.', 'assistant');
    } finally {
        hideLoading();
    }
}

/**
 * Display message in chat
 */
function displayMessage(text, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    if (role === 'assistant') {
        contentDiv.innerHTML = marked.parse(text);
    } else {
        contentDiv.textContent = text;
    }
    
    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

/**
 * Clear conversation history
 */
function openConfirmModal() {
    document.getElementById('confirmModal').classList.add('active');
}

function closeConfirmModal() {
    document.getElementById('confirmModal').classList.remove('active');
}

document.getElementById('modalCancelBtn').addEventListener('click', closeConfirmModal);
document.getElementById('modalConfirmBtn').addEventListener('click', () => {
    closeConfirmModal();
    clearHistory();
});

async function clearHistory() {
    
    try {
        const response = await fetch('/api/clear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        if (response.ok) {
            conversation = [];
            messagesContainer.innerHTML = `
                <div class="welcome-message">
                    <div class="welcome-icon">🧠</div>
                    <h2>Welcome to CompanyBrain</h2>
                    <p>Your AI-powered HR Policy Assistant</p>
                    <div class="example-questions">
                        <p class="label">Example questions you can ask:</p>
                        <div class="examples">
                            <button class="example-btn" onclick="sendMessage('What is the dress code policy?')">
                                Dress Code Policy
                            </button>
                            <button class="example-btn" onclick="sendMessage('How many vacation days do employees get?')">
                                Vacation Policy
                            </button>
                            <button class="example-btn" onclick="sendMessage('What is the overtime policy?')">
                                Overtime Policy
                            </button>
                            <button class="example-btn" onclick="sendMessage('Tell me about sick leave policy')">
                                Sick Leave
                            </button>
                        </div>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error clearing history:', error);
        alert('Failed to clear history');
    }
}

/**
 * Show loading indicator
 */
function showLoading() {
    loadingOverlay.classList.add('active');
    sendBtn.disabled = true;
}

/**
 * Hide loading indicator
 */
function hideLoading() {
    loadingOverlay.classList.remove('active');
    sendBtn.disabled = false;
}

/**
 * Initialize
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('CompanyBrain HR Assistant loaded');
    messageInput.focus();
});