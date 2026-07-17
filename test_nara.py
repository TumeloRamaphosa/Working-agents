#!/usr/bin/env python3
import openai
import httpx

key = "sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA"

# Method 1: Using httpx directly (bypasses openai SDK issues)
print("=== Testing with httpx ===")
try:
    resp = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        json={
            "model": "openrouter/google/gemini-pro-1.5",
            "messages": [{"role": "user", "content": "Reply with exactly: WORKING"}],
            "max_tokens": 10
        },
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://studex-os.ai",
            "X-Title": "Studex OS"
        },
        timeout=15
    )
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.json()}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=== Testing with OpenAI SDK (explicit header) ===")
try:
    client = openai.OpenAI(
        api_key=key,
        base_url="https://openrouter.ai/api/v1",
        http_client=httpx.Client(headers={"Authorization": f"Bearer {key}"})
    )
    # Actually this won't work differently. Let's use direct httpx approach
except Exception as e:
    print(f"SDK approach error: {e}")

