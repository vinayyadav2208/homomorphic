
from fastapi import FastAPI, Form
from fastapi.testclient import TestClient

app = FastAPI()

@app.post('/test')
def test(title: str = Form(...), description: str = Form(None)):
    return {'desc': description}

client = TestClient(app)
response = client.post('/test', data={'title': 'my title'})
print('Response:', response.json())

