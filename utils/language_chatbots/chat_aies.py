import replicate
from config import REPLICATE_API_TOKEN
from time import sleep

MAX_HISTORY = 10  # Oxirgi 10 ta xabar (5 juft savol-javob)

def choose_model_with_ai(client: replicate.Client, msg: str) -> str:
    """
    GPT-5-nano dan qaysi model ishlatish kerakligini so'raydi
    """
    analysis_prompt = f"""Analyze this user question and choose the best model:
- openai/gpt-5-nano: for simple questions, greetings, basic info
- openai/gpt-5-mini: for medium complexity (writing, translation, explanations)
- openai/gpt-5: for complex tasks (code, debugging, analysis, algorithms, architecture)

User question: "{msg}"

Respond with ONLY the model name (openai/gpt-5-nano, openai/gpt-5-mini, or openai/gpt-5). Nothing else."""

    selected_model = ""
    for event in client.stream(
        "openai/gpt-5-nano",
        input={
            "prompt": analysis_prompt,
            "system_prompt": "You are a model selector. Respond only with the model name.",
            "reasoning_effort": "minimal",
            "verbosity": "low"
        },
    ):
        selected_model += str(event)
    
    # Modelni tozalash va validatsiya
    selected_model = selected_model.strip()
    valid_models = ["openai/gpt-5-nano", "openai/gpt-5-mini", "openai/gpt-5"]
    
    # Agar javobda model nomi bo'lsa, uni topish
    for model in valid_models:
        if model in selected_model:
            return model
    
    # Default: gpt-5-nano
    return "openai/gpt-5-nano"

def generate_suggestions(client: replicate.Client, user_msg: str, ai_response: str) -> list[str]:
    """
    Nano model yordamida keyingi savol uchun 3 ta taklif generatsiya qiladi
    """
    suggestions_prompt = f"""Based on this conversation, generate 3 short follow-up questions (max 50 characters each) the user might ask next.

User: "{user_msg}"
Assistant: "{ai_response[:500]}"

Rules:
- Each question on new line
- Short and clear (max 50 chars)
- Natural and relevant
- In the same language as user's question

Example format:
How does this work?
Show me an example
What are alternatives?"""

    suggestions_text = ""
    for event in client.stream(
        "openai/gpt-5-nano",
        input={
            "prompt": suggestions_prompt,
            "system_prompt": "You generate 3 follow-up questions. One per line. Short and clear.",
            "reasoning_effort": "minimal",
            "verbosity": "low"
        },
    ):
        suggestions_text += str(event)
    
    # Satrlarni ajratish va tozalash
    lines = [line.strip() for line in suggestions_text.strip().split('\n') if line.strip()]
    
    # Faqat birinchi 3 tasini olish va 50 belgidan oshsa qisqartirish
    suggestions = []
    for line in lines[:3]:
        # Raqamlar va bullet pointlarni olib tashlash
        clean_line = line.lstrip('0123456789.-*• ').strip()
        if clean_line and len(clean_line) > 5:  # Juda qisqa savollarni chiqarib tashlash
            suggestions.append(clean_line[:70])  # Max 70 belgi
    
    # Agar 3 tadan kam bo'lsa, default taklif qo'shish
    while len(suggestions) < 3:
        defaults = ["Batafsil tushuntir", "Misol ko'rsat", "Davom et"]
        for default in defaults:
            if default not in suggestions and len(suggestions) < 3:
                suggestions.append(default)
    
    return suggestions[:3]

def deepseak_chat(client: replicate.Client, msg : str, conversation_history : list[str]) -> tuple[str, list[str], list[str]]:
    
    # 1. Birinchi gpt-5-nano dan qaysi model kerakligini so'raymiz
    selected_model = choose_model_with_ai(client, msg)
    print(f"\033[32m[DEBUG] Selected model: {selected_model}\033[0m")
    
    if len(conversation_history) > MAX_HISTORY:
        conversation_history = conversation_history[-MAX_HISTORY:]
    
    # Conversation history ni Replicate API formatiga o'tkazish
    formatted_messages = []
    for msg_str in conversation_history:
        if msg_str.startswith("User: "):
            formatted_messages.append({
                "role": "user",
                "content": msg_str.replace("User: ", "", 1)
            })
        elif msg_str.startswith("Assistant: "):
            formatted_messages.append({
                "role": "assistant",
                "content": msg_str.replace("Assistant: ", "", 1)
            })
    
    assistant_response = ""
    
    sleep(60)  # Rate limit uchun kichik pauza
    # 2. Keyin tanlangan modeldan javob olamiz
    for event in client.stream(
        selected_model,
        input={
           "prompt": msg,
            "messages": formatted_messages,
            "verbosity": "medium",
            "image_input": [],
            "system_prompt": "You are a helpful assistant. Maximum response length is 4096 characters.",
            "reasoning_effort": "high" if selected_model == "openai/gpt-5" else "minimal"
        },
    ):
        chunk = str(event)
        assistant_response += chunk
    
    # Tarixga yangi xabarlarni qo'shish
    conversation_history.append(f"User: {msg}")
    conversation_history.append(f"Assistant: {assistant_response}")
    
    # 3. Keyingi savol variantlarini generatsiya qilish (rate limit bo'lsa skip)
    try:
        sleep(5)  # Suggestions uchun pauza
        suggestions = generate_suggestions(client, msg, assistant_response)
    except Exception as e:
        print(f"\033[33m[WARNING] Suggestions generation failed: {e}\033[0m")
        # Default suggestions
        suggestions = ["Batafsil tushuntir", "Misol ko'rsat", "Davom et"]
    
    return assistant_response[:4096], conversation_history, suggestions