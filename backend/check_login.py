import requests

data = {'username': 'testuser1', 'password': 'testpassword', 'email': 'test1@example.com'}
response = requests.post('http://localhost:8000/auth/register', json=data)
print('Register:', response.text)

response = requests.post('http://localhost:8000/auth/login', json={'username': 'testuser1', 'password': 'testpassword'})
print('Login:', response.text)
