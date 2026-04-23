document.addEventListener("DOMContentLoaded", () => {
    // ── Chatbot HTML ──
    const chatWidget = document.createElement("div");
    chatWidget.innerHTML = `
        <div id="chat-bubble" class="chat-bubble" title="Chat with Marrow-AI">
            <span class="cb-icon">🤖</span>
            <span class="cb-notify" id="cbNotify"></span>
        </div>
        <div id="chat-window" class="chat-window" style="display:none;">
            <div class="chat-header">
                <div class="ch-left">
                    <div class="ch-avatar">🤖</div>
                    <div>
                        <div class="ch-name">Marrow-AI</div>
                        <div class="ch-status"><span class="ch-dot"></span> Online</div>
                    </div>
                </div>
                <button id="close-chat" title="Close">✕</button>
            </div>
            <div id="chat-messages" class="chat-messages">
                <div class="message bot-message">
                    👋 Hi! I'm <strong>Marrow-AI</strong>. Ask me about cell types like <em>Benign</em>, <em>Pre-B</em>, <em>Pro-B</em>, or <em>Early Pre-B</em>.
                </div>
                <div class="chat-quick-pills">
                    <button class="quick-pill" data-q="What is Benign?">Benign</button>
                    <button class="quick-pill" data-q="Tell me about Pro-B">Pro-B</button>
                    <button class="quick-pill" data-q="What is accuracy?">Accuracy</button>
                </div>
            </div>
            <div class="chat-input-area">
                <input type="text" id="chat-input" placeholder="Ask about a cell type..." autocomplete="off">
                <button id="send-chat" title="Send">➤</button>
            </div>
        </div>
    `;
    document.body.appendChild(chatWidget);

    // ── Styles ──
    const style = document.createElement('style');
    style.innerHTML = `
        /* Bubble */
        .chat-bubble {
            position: fixed;
            bottom: 24px;
            right: 24px;
            width: 58px;
            height: 58px;
            background: linear-gradient(135deg, #ff9800, #ff6d00);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            cursor: pointer;
            box-shadow: 0 6px 24px rgba(255,152,0,0.45);
            z-index: 9999;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .chat-bubble:hover {
            transform: scale(1.1);
            box-shadow: 0 10px 30px rgba(255,152,0,0.55);
        }
        .cb-notify {
            position: absolute;
            top: 3px; right: 3px;
            width: 10px; height: 10px;
            background: #4ade80;
            border-radius: 50%;
            border: 2px solid #020817;
            display: none;
        }

        /* Window */
        .chat-window {
            position: fixed;
            bottom: 96px;
            right: 24px;
            width: 340px;
            height: 460px;
            border-radius: 20px;
            background: #0d1a2e;
            border: 1px solid rgba(255,255,255,0.08);
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            z-index: 9999;
        }

        /* Header */
        .chat-header {
            background: linear-gradient(135deg, #ff9800, #ff6d00);
            padding: 14px 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-shrink: 0;
        }
        .ch-left { display: flex; align-items: center; gap: 10px; }
        .ch-avatar {
            width: 36px; height: 36px;
            border-radius: 50%;
            background: rgba(255,255,255,0.2);
            display: flex; align-items: center; justify-content: center;
            font-size: 1.1rem;
        }
        .ch-name { font-size: 0.92rem; font-weight: 800; color: #fff; }
        .ch-status { font-size: 0.7rem; color: rgba(255,255,255,0.75); display: flex; align-items: center; gap: 5px; }
        .ch-dot { width: 6px; height: 6px; border-radius: 50%; background: #4ade80; display: inline-block; }
        .chat-header button {
            background: rgba(255,255,255,0.15);
            border: none;
            color: white;
            width: 28px; height: 28px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 0.8rem;
            display: flex; align-items: center; justify-content: center;
            transition: background 0.2s;
        }
        .chat-header button:hover { background: rgba(255,255,255,0.3); }

        /* Messages */
        .chat-messages {
            flex: 1;
            padding: 14px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 10px;
            scroll-behavior: smooth;
        }
        .chat-messages::-webkit-scrollbar { width: 4px; }
        .chat-messages::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 4px; }

        .message {
            padding: 10px 14px;
            border-radius: 14px;
            max-width: 85%;
            font-size: 0.85rem;
            line-height: 1.5;
        }
        .bot-message {
            background: rgba(255,255,255,0.07);
            border: 1px solid rgba(255,255,255,0.06);
            color: rgba(255,255,255,0.85);
            align-self: flex-start;
            border-radius: 4px 14px 14px 14px;
        }
        .user-message {
            background: linear-gradient(135deg, #ff9800, #ff6d00);
            color: white;
            align-self: flex-end;
            border-radius: 14px 14px 4px 14px;
        }
        .typing-msg {
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.06);
            color: rgba(255,255,255,0.4);
            align-self: flex-start;
            font-style: italic;
            font-size: 0.8rem;
        }

        /* Quick pills */
        .chat-quick-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            align-self: flex-start;
        }
        .quick-pill {
            padding: 5px 12px;
            border-radius: 30px;
            font-size: 0.75rem;
            font-weight: 600;
            background: rgba(255,152,0,0.1);
            border: 1px solid rgba(255,152,0,0.3);
            color: #fb923c;
            cursor: pointer;
            transition: background 0.2s;
        }
        .quick-pill:hover { background: rgba(255,152,0,0.2); }

        /* Input */
        .chat-input-area {
            padding: 12px 14px;
            border-top: 1px solid rgba(255,255,255,0.07);
            display: flex;
            gap: 8px;
            flex-shrink: 0;
            background: rgba(0,0,0,0.2);
        }
        #chat-input {
            flex: 1;
            padding: 10px 14px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.1);
            background: rgba(255,255,255,0.05);
            color: #fff;
            font-size: 0.88rem;
            font-family: inherit;
            margin: 0 !important;
            box-shadow: none !important;
        }
        #chat-input::placeholder { color: rgba(255,255,255,0.25); }
        #chat-input:focus { outline: none; border-color: rgba(255,152,0,0.4); }
        #send-chat {
            width: 40px; height: 40px;
            border-radius: 10px;
            border: none;
            background: linear-gradient(135deg, #ff9800, #ff6d00);
            color: white;
            font-size: 1rem;
            cursor: pointer;
            display: flex; align-items: center; justify-content: center;
            transition: transform 0.15s, box-shadow 0.15s;
            flex-shrink: 0;
        }
        #send-chat:hover { transform: scale(1.08); box-shadow: 0 4px 12px rgba(255,152,0,0.4); }
    `;
    document.head.appendChild(style);

    // ── Logic ──
    const bubble   = document.getElementById("chat-bubble");
    const chatWin  = document.getElementById("chat-window");
    const closeBtn = document.getElementById("close-chat");
    const sendBtn  = document.getElementById("send-chat");
    const input    = document.getElementById("chat-input");
    const messages = document.getElementById("chat-messages");

    bubble.addEventListener("click", () => {
        chatWin.style.display = "flex";
        bubble.querySelector('.cb-notify').style.display = 'none';
        input.focus();
    });
    closeBtn.addEventListener("click", () => chatWin.style.display = "none");

    function addMessage(text, isUser) {
        const msg = document.createElement("div");
        msg.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
        msg.innerHTML = text;
        messages.appendChild(msg);
        messages.scrollTop = messages.scrollHeight;
        return msg;
    }

    async function sendMessage(text) {
        text = text || input.value.trim();
        if (!text) return;
        addMessage(text, true);
        input.value = "";

        // Typing indicator
        const typing = document.createElement("div");
        typing.className = "message typing-msg";
        typing.textContent = "Marrow-AI is typing...";
        messages.appendChild(typing);
        messages.scrollTop = messages.scrollHeight;

        try {
            const res = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text })
            });
            const data = await res.json();
            typing.remove();
            addMessage(data.reply, false);
        } catch {
            typing.remove();
            addMessage("⚠️ Could not reach server.", false);
        }
    }

    sendBtn.addEventListener("click", () => sendMessage());
    input.addEventListener("keypress", e => { if (e.key === "Enter") sendMessage(); });

    // Quick pills
    document.querySelectorAll('.quick-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            document.querySelector('.chat-quick-pills')?.remove();
            sendMessage(pill.dataset.q);
        });
    });
});
