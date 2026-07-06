import urllib.request
import urllib.error
import json

url = "https://integrate.api.nvidia.com/v1/chat/completions"
headers = {
    "Authorization": "Bearer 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",
    "Content-Type": "application/json"
}
payload = {
    "model": "meta/llama-3.1-70b-instruct",
    "messages": [{"role": "user", "content": "hi"}],
    "max_tokens": 10
}
data = json.dumps(payload).encode('utf-8')
req = urllib.request.Request(url, data=data, headers=headers)
try:
    response = urllib.request.urlopen(req, timeout=10)
    print("STATUS:", response.status)
    print("RESPONSE:", response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print("ERROR STATUS:", e.code)
    print("ERROR RESPONSE:", e.read().decode('utf-8'))
except Exception as e:
    print("ERROR:", e)
