#!/usr/bin/env python3
import openai
client = openai.OpenAI(
    api_key="sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA",
    base_url="https://openrouter.ai/api/v1"
)
try:
    resp = client.chat.completions.create(
        model="openrouter/google/gemini-pro-1.5",
        messages=[{"role": "user", "content": "Reply: OK"}],
        max_tokens=10
    )
    print(f"SUCCESS: {resp.choices[0].message.content}")
except Exception as e:
    print(f"ERROR: {e}")

