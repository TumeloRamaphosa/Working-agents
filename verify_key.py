#!/usr/bin/env python3
import openai, sys

key = "sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA"
print(f"Key length: {len(key)}")
print(f"Key prefix: {key[:8]}")

# Try OpenRouter with sk-nry- prefix
for url_label, url in [
    ("OpenRouter", "https://openrouter.ai/api/v1"),
    ("OpenAI-direct", "https://api.openai.com/v1"),
]:
    try:
        client = openai.OpenAI(api_key=key, base_url=url)
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo" if "openai" in url else "openrouter/anthropic/claude-3-sonnet",
            messages=[{"role": "user", "content": "Reply: OK"}],
            max_tokens=5,
            timeout=10
        )
        print(f"{url_label}: SUCCESS - {resp.choices[0].message.content}")
    except Exception as e:
        print(f"{url_label}: {str(e)[:120]}")

