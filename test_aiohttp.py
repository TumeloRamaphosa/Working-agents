#!/usr/bin/env python3
import asyncio
import aiohttp
import json

async def test():
    key = "sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA"
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://studex-os.ai",
        "X-Title": "Studex OS"
    }
    
    payload = {
        "model": "openrouter/google/gemini-pro-1.5",
        "messages": [{"role": "user", "content": "Reply: OK"}],
        "max_tokens": 5
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            text = await resp.text()
            print(f"Status: {resp.status}")
            print(f"Headers sent: {dict(resp.request_info.headers) if hasattr(resp, 'request_info') else 'N/A'}")
            print(f"Response: {text[:300]}")

asyncio.run(test())

