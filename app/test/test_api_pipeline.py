import httpx
import json

url = 'http://localhost:8000/review'

payload = {
    'code': '''def divide(a, b):
    result = a / b
    password = \"admin123\"
    return result''',
    'language': 'python',
    'context': 'A utility function for basic arithmetic'
}

print('Sending request to', url)
response = httpx.post(url, json=payload, timeout=60.0)

print('Status code:', response.status_code)

data = response.json()

print('\n=== ANALYSIS ===')
print('Summary   :', data['analysis']['summary'])
print('Quality   :', data['analysis']['quality_score'], '/ 10')
print('Complexity:', data['analysis']['complexity'])

print('\n=== ISSUES ===')
print('Total:', data['issues']['total_issues'])
for issue in data['issues']['issues']:
    print(f'  [{issue["severity"]}] {issue["category"]}: {issue["description"]}')

print('\n=== IMPROVEMENT ===')
print('Changes made:')
for change in data['improvement']['changes_made']:
    print(' -', change)
print('\nImproved code:')
print(data['improvement']['improved_code'])