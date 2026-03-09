
import requests

data = {'username': 'testuser', 'password': 'testpassword', 'email': 'test@example.com'}
response = requests.post('http://localhost:8000/auth/register', json=data)
print('Register:', response.text)

response = requests.post('http://localhost:8000/auth/login', json={'username': 'testuser', 'password': 'testpassword'})
print('Login:', response.text)

