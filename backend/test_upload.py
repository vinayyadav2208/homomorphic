
import requests

with open('dummy.mp4', 'wb') as f:
    f.write(b'dummy content')

url = 'http://localhost:8000/videos/upload'
files = {'file': ('dummy.mp4', open('dummy.mp4', 'rb'), 'video/mp4')}
data = {'title': 'Test Video', 'owner_id': 'test-owner-123'}

response = requests.post(url, files=files, data=data)
print(response.status_code)
print(response.text)

