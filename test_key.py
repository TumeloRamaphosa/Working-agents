#!/usr/bin/env python3
import requests
import json

key = "sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA"
print(f"Key length: {len(key)}")

# Test with requests
resp = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    json={
        "model": "openrouter/google/gemini-pro-1.5",
        "messages": [{"role": "user", "content": "Reply: OK"}],
        "max_tokens": 5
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
print(f"Response: {resp.text[:300]}")

