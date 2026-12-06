// ========== auth.js ==========
let isLoginMode = true;

// 从 localStorage 中读取 token，如果没有则为空
let token = localStorage.getItem("token") || "";

function toggleAuth() {
    isLoginMode = !isLoginMode;
    document.getElementById("auth-title").innerText = isLoginMode ? "登录系统" : "注册账号";
    document.getElementById("auth-btn").innerText = isLoginMode ? "登 录" : "注 册";
    document.getElementById("toggle-text").innerText = isLoginMode ? "没有账号？去注册" : "已有账号？去登录";
}

async function handleAuth() {
    const u = document.getElementById("username").value;
    const p = document.getElementById("password").value;
    if (!u || !p) return alert("请输入用户名和密码");
    const url = isLoginMode ? '/api/login' : '/api/register';

    try {
        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: u, password: p })
        });
        const data = await res.json();

        if (res.ok) {
            if (isLoginMode) {
                token = data.token; // 1. 赋值给当前文件的变量
                localStorage.setItem("token", token); // 2. 存入浏览器缓存（关键！）

                document.getElementById("auth-mask").style.display = "none"; // 隐藏登录遮罩
                document.getElementById("chat-box").innerHTML = `<div class="message bot">欢迎回来，${u}！有什么可以帮您？</div>`;
            } else {
                alert("注册成功，请登录！");
                toggleAuth();
            }
        } else {
            alert(data.detail);
        }
    } catch (e) {
        alert("网络请求失败");
    }
}