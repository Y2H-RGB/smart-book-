from openai import OpenAI
from config import DEEPSEEK_API_KEY
from database import get_all_books
import json

client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

book_knowledge_base = []


def init_vector_db():
    global book_knowledge_base
    books = get_all_books()
    if not books:
        return
    print("正在初始化知识库...")
    book_knowledge_base = [
        f"书名:{b['title']}，作者:{b['author']}，简介:{b['description']}"
        for b in books
    ]
    print(f"✅ 成功将 {len(books)} 本书录入内存知识库！")


def ask_llm_stream(question: str):
    # 1. 先查本地数据库
    matched_books = []
    q_lower = question.lower()
    for book in book_knowledge_base:
        book_lower = book.lower()
        if q_lower in book_lower or any(word in book_lower for word in q_lower.split()):
            matched_books.append(book)

    context = "\n".join(matched_books[:3]) if matched_books else ""

    # 2. 构建系统提示词
    if context:
        # 如果本地有，就限制它只用本地的
        system_prompt = f"你是一个图书助手。请根据以下本地图书信息回答用户问题。\n【图书信息】:\n{context}\n如果没找到，请如实说不知道。"
        tools = []  # 本地有，就不开联网
        model_name = "deepseek-chat"
        print("💡 本地库命中，使用本地数据回答...")
    else:
        # 🌟 如果本地没有，开启 DeepSeek 官方联网搜索！
        system_prompt = "你是一个智能助手。请根据你联网搜索到的实时信息，准确回答用户问题。"
        tools = [{"type": "deepseek_web_search"}]  # 开启官方联网插件
        model_name = "deepseek-flash"  # 联网必须用 flash 模型
        print("🌐 本地库未命中，正在呼叫 DeepSeek 官方联网搜索...")

    # 3. 请求大模型
    try:
        # 🌟 核心：把 stream 改成 True
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            tools=tools,
            stream=True,  # 👈 开启流式
            timeout=30
        )

        # 不断读取大模型吐出来的字
        for chunk in response:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                # 包装成 SSE 格式返回
                yield f"data: {json.dumps({'text': text}, ensure_ascii=False)}\n\n"

    except Exception as e:
        yield f"data: {json.dumps({'text': f'报错啦: {e}'}, ensure_ascii=False)}\n\n"