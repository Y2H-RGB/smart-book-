// ========== chat.js ==========

// 获取 Token 的方法：优先从当前文件的变量找，找不到去浏览器缓存里找
function getToken() {
    return localStorage.getItem("token") || (typeof token !== 'undefined' ? token : "");
}

async function sendMessage() {
    const currentToken = getToken();

    if (!currentToken) return alert("请先登录！");

    const input = document.getElementById("user-input");
    const text = input.value.trim();
    if (!text) return;

    const chatBox = document.getElementById("chat-box");
    chatBox.innerHTML += `<div class="message user">${text}</div>`;
    input.value = "";

    const loadingId = "loading-" + Date.now();
    chatBox.innerHTML += `<div class="message bot" id="${loadingId}">正在查阅知识库...</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        // 注意这里：把原来的 http://localhost:8000 删掉了，直接写相对路径
        const response = await fetch('/api/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + currentToken // 使用获取到的 Token
            },
            body: JSON.stringify({ question: text })
        });

        if(response.status === 401) {
            alert("登录已过期，请重新登录");
            localStorage.removeItem("token"); // 清除过期 token
            location.reload();
            return;
        }

        // 🌟 流式读取
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let botMessageElement = document.getElementById(loadingId);
        botMessageElement.innerText = "";
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            const chunk = decoder.decode(value);
            const lines = chunk.split("\n");
            for (let line of lines) {
                if (line.startsWith("data: ")) {
                    try {
                        const data = JSON.parse(line.substring(6));
                        botMessageElement.innerText += data.text;
                        chatBox.scrollTop = chatBox.scrollHeight;
                    } catch(e) {}
                }
            }
        }
    } catch (error) {
        document.getElementById(loadingId).innerText = "网络请求失败。";
    }
}

function handleKeyPress(event) { if (event.key === "Enter") sendMessage(); }