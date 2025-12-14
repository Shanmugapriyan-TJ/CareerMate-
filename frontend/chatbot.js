/* ===== UPDATED chatbot.js ===== */
const CHAT_API_URL = "http://localhost:8000/chat";
let chatHistory = [];

// Initialization to handle various load states
function initChatWidget() {
    console.log("Initialize Chat Widget...");
    const chatToggleBtn = document.getElementById("chatToggleBtn");

    if (!chatToggleBtn) {
        console.error("Chat Toggle Button not found in DOM");
        return;
    }

    const chatWindow = document.getElementById("chatWindow");
    const closeChatOps = document.getElementById("closeChatOps");
    const chatMessages = document.getElementById("chatMessages");
    const chatInput = document.getElementById("chatInput");
    const sendMessageBtn = document.getElementById("sendMessageBtn");

    console.log("Chat Widget Elements Found. Attaching listeners.");

    // Toggle Window Logic
    function toggleChat(e) {
        console.log("Toggle Chat Clicked");
        if (e) e.stopPropagation();
        const isOpen = chatWindow.classList.contains("open");

        if (isOpen) {
            chatWindow.classList.remove("open");
        } else {
            chatWindow.classList.add("open");
            // slight delay to allow transition or visibility render
            setTimeout(() => chatInput.focus(), 50);
        }
    }

    chatToggleBtn.addEventListener("click", toggleChat);

    const sidebarChatBtn = document.getElementById("sidebarChatBtn");
    if (sidebarChatBtn) {
        sidebarChatBtn.addEventListener("click", (e) => {
            e.preventDefault(); // Prevent anchor navigation
            toggleChat(e);
        });
    }

    if (closeChatOps) {
        closeChatOps.addEventListener("click", (e) => {
            chatWindow.classList.remove("open");
            e.stopPropagation();
        });
    }

    // Send Message Logic
    async function sendMessage() {
        const text = chatInput.value.trim();
        if (!text) return;

        // Clear input immediately
        chatInput.value = "";

        // Add user message to UI
        appendMessage("user", text);

        // Add to history
        chatHistory.push({ "role": "user", "content": text });

        // Show typing indicator
        const loadingId = appendTypingIndicator();

        // Simulate small delay for natural feeling
        await new Promise(r => setTimeout(r, 600));

        try {
            const response = await fetch(CHAT_API_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    history: chatHistory,
                    query: text
                })
            });

            // Remove typing indicator
            const loader = document.getElementById(loadingId);
            if (loader) loader.remove();

            if (!response.ok) throw new Error("Server error");

            const data = await response.json();
            const botReply = data.response;

            // Update history
            chatHistory.push({ "role": "assistant", "content": botReply });

            appendMessage("bot", botReply);

        } catch (error) {
            console.error(error);
            const loader = document.getElementById(loadingId);
            if (loader) loader.remove();

            appendMessage("bot", "Sorry, I'm having trouble connecting to the server.");
        }
    }

    if (sendMessageBtn) {
        sendMessageBtn.addEventListener("click", sendMessage);
    }

    if (chatInput) {
        chatInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter") {
                e.preventDefault(); // Prevent odd behavior in some forms
                sendMessage();
            }
        });
    }

    function appendMessage(role, text) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${role}`;
        msgDiv.textContent = text;

        chatMessages.appendChild(msgDiv);
        scrollToBottom();
    }

    function appendTypingIndicator() {
        const msgDiv = document.createElement("div");
        msgDiv.className = "message bot";
        msgDiv.innerHTML = `
            <div class="typing-dots">
                <div class="dot"></div>
                <div class="dot"></div>
                <div class="dot"></div>
            </div>
        `;
        const id = "loading-" + Date.now();
        msgDiv.id = id;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
        return id;
    }

    function scrollToBottom() {
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }
}

// Robust Initialization
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initChatWidget);
} else {
    initChatWidget();
}
