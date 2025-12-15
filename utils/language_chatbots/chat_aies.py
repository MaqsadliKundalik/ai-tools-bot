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

def deepseak_chat(client: replicate.Client, msg : str, conversation_history : list[str]) -> str:
    
    # 1. Birinchi gpt-5-nano dan qaysi model kerakligini so'raymiz
    selected_model = choose_model_with_ai(client, msg)
    print(f"\033[32m[DEBUG] Selected model: {selected_model}\033[0m")
    
    if len(conversation_history) > MAX_HISTORY:
        conversation_history = conversation_history[-MAX_HISTORY:]
    
    assistant_response = ""
    sleep(2)
    # 2. Keyin tanlangan modeldan javob olamiz
    for event in client.stream(
        selected_model,
        input={
           "prompt": msg,
            "messages": conversation_history,
            "verbosity": "medium",
            "image_input": [],
            "system_prompt": "You are a helpful assistant. Maximum response length is 4096 characters.",
            "reasoning_effort": "high" if selected_model == "openai/gpt-5" else "minimal"
        },
    ):
        chunk = str(event)
        assistant_response += chunk
    
    conversation_history.append(f"Assistant: {assistant_response}")
    return assistant_response[:4096], conversation_history