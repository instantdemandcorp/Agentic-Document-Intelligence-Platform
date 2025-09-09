import requests

headers = {
    'Content-Type': 'application/x-www-form-urlencoded',
}

data = '{"model":"llama3.1","prompt":"Hello"}'

response = requests.post('http://localhost:11434/api/generate', headers=headers, data=data)
print(response.text)