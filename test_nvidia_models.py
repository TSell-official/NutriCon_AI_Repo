import urllib.request
import urllib.error
import json

url = "https://integrate.api.nvidia.com/v1/models"
headers = {
    "Authorization": "Bearer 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",
    "Content-Type": "application/json"
}
req = urllib.request.Request(url, headers=headers)
try:
    response = urllib.request.urlopen(req)
    data = json.loads(response.read().decode('utf-8'))
    for m in data.get("data", []):
        if "llama" in m["id"].lower():
            print(m["id"])
except Exception as e:
    print("ERROR:", e)
