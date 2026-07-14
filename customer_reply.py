import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_PROMPT

load_dotenv(override=True)


def get_config():
    api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", "")
    base_url = os.getenv("OPENAI_BASE_URL") or st.secrets.get("OPENAI_BASE_URL", "https://api.deepseek.com")
    model_name = os.getenv("OPENAI_MODEL") or st.secrets.get("OPENAI_MODEL", "deepseek-v4-flash")
    return api_key, base_url, model_name


def extract_json(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}") + 1

    if start != -1 and end != 0:
        json_text = text[start:end]
        return json.loads(json_text)

    raise ValueError("AI 返回的内容不是有效 JSON。")


def analyze_customer_message(customer_message, business_info, reply_style="专业友好"):
    api_key, base_url, model_name = get_config()

    if not api_key:
        raise ValueError("没有读取到 OPENAI_API_KEY，请检查本地 .env 或 Streamlit Secrets。")

    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=120,
        max_retries=2
    )

    user_prompt = f"""
客户问题：
{customer_message}

商家资料：
{business_info}

回复风格：
{reply_style}

请根据上面的客户问题和商家资料，输出一个 JSON 对象。
不要输出解释，不要输出 markdown，不要输出 JSON 以外的任何内容。

JSON 格式必须严格如下：
{{
  "intent": "客户意图",
  "urgency": "紧急程度",
  "reply": "推荐回复",
  "next_action": "下一步建议"
}}
"""

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3
    )

    result_text = response.choices[0].message.content.strip()
    result_json = extract_json(result_text)

    return {
        "intent": result_json.get("intent", "未知"),
        "urgency": result_json.get("urgency", "普通"),
        "reply": result_json.get("reply", ""),
        "next_action": result_json.get("next_action", "")
    }