from app.schemas.models import AgentState
from app.graph.pipeline import pipeline

sample_code = '''
def divide(a, b):
    result = a / b
    password = \"admin123\"
    return result
'''

print('Invoking pipeline...')
initial_state = AgentState(code=sample_code, language='python')
result = pipeline.invoke(initial_state)

# Helper: works whether result is a dict or Pydantic model
def get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)

print('Final step :', get(result, 'current_step'))
print('Error      :', get(result, 'error'))

analysis = get(result, 'analysis')
if analysis:
    print('\n=== ANALYSIS ===')
    print('Summary   :', analysis.summary)
    print('Quality   :', analysis.quality_score, '/ 10')
    print('Complexity:', analysis.complexity)

issues = get(result, 'issues')
if issues:
    print('\n=== ISSUES ===')
    print('Total found:', issues.total_issues)
    for issue in issues.issues:
        print(f'  [{issue.severity}] {issue.category}: {issue.description}')

improvement = get(result, 'improvement')
if improvement:
    print('\n=== IMPROVEMENT ===')
    print('Changes made:')
    for change in improvement.changes_made:
        print(' -', change)
    print('\nImproved code:')
    print(improvement.improved_code)