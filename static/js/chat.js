const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");
const chatJobId = document.currentScript?.dataset.jobId || "";

function displayMessage(message, type) {
    const messageElement = document.createElement("div");

    messageElement.classList.add("message", type);
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}

async function sendMessage(question) {

    if (!question.trim()) {
        return;
    }

    displayMessage(question, "user-message");

    questionInput.value = "";
    sendButton.disabled = true;

    const loadingMessage = displayMessage(
        "CodeShield is searching the knowledge base...",
        "bot-message"
    );

    try {

        const response = await fetch("/api/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question,
                job_id: chatJobId ? Number(chatJobId) : null
            })
        });

        const result = await response.json();

        loadingMessage.remove();

        if (!response.ok) {
            throw new Error(result.error || "Request failed.");
        }

        const answer = result.answer || "No answer was generated.";

        displayMessage(answer, "bot-message");

        if (result.sources && result.sources.length > 0) {
            displayMessage(
                "Retrieved sources:\n" + result.sources.join("\n"),
                "bot-message"
            );
        }

    } catch (error) {

        loadingMessage.textContent =
            "Error: " + error.message;

    } finally {
        sendButton.disabled = false;
        questionInput.focus();
    }
}

async function loadChatHistory() {
    if (!chatJobId) {
        return;
    }

    try {
        const response = await fetch("/api/chat/history/" + chatJobId);
        if (!response.ok) {
            return;
        }

        const result = await response.json();
        for (const message of result.messages || []) {
            displayMessage(
                message.content,
                message.role === "question" ? "user-message" : "bot-message"
            );
        }
    } catch (error) {
        console.error("Unable to load chat history", error);
    }
}

chatForm.addEventListener("submit", function(event) {
    event.preventDefault();
    sendMessage(questionInput.value);
});

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", function() {
        sendMessage(this.textContent.trim());
    });
});

loadChatHistory();
