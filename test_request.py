import requests # type: ignore

url = 'http://127.0.0.1:5001/math'
data = {"message": "x + y = 10"}

response = requests.post(url, json=data)
print(response.json())
