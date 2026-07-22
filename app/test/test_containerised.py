import httpx, json

response = httpx.get('http://localhost:8000/health')
print('Status:', response.status_code)
print('Body  :', response.json())

payload = {
    'code': '''def divide(a, b):
    result = a / b
    password = \"admin123\"
    return result''',
    'language': 'python',
    'context': 'A utility function for basic arithmetic'
}

print('\nSending request to /review endpoint...')
response = httpx.post('http://localhost:8000/review', json=payload, timeout=60.0)
print('Status:', response.status_code)

data = response.json()
print('Quality score:', data['analysis']['quality_score'], '/ 10')
print('Issues found :', data['issues']['total_issues'])
print('Changes made :', len(data['improvement']['changes_made']))