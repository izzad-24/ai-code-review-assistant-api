from app.schemas.models import AgentState
from app.agents.analyzer import analyzer_node
from app.agents.issue_detector import issue_detector_node
from app.agents.improver import improver_node

sample_code = '''
def divide(a, b):
    result = a / b
    password = \"admin123\"
    return result
'''

# test pipeline
# initial state with code and language
state = AgentState(code=sample_code, language='python')
print('Initial state:', state.current_step)

# run analyzer agent
state_dict = state.model_dump()
state_dict.update(analyzer_node(state))
state = AgentState(**state_dict)
print('\n--- ANALYZER ---')
print('Summary    :', state.analysis.summary)
print('Quality    :', state.analysis.quality_score, '/ 10')
print('Complexity :', state.analysis.complexity)
print('Step       :', state.current_step)

# run issue detector agent
state_dict = state.model_dump()
state_dict.update(issue_detector_node(state))
state = AgentState(**state_dict)
print('\n--- ISSUE DETECTOR ---')
print('Total issues:', state.issues.total_issues)
for issue in state.issues.issues:
    print(f'  [{issue.severity}] {issue.category}: {issue.description}')
print('Step:', state.current_step)

# run improver agent
state_dict = state.model_dump()
state_dict.update(improver_node(state))
state = AgentState(**state_dict)
print('\n--- IMPROVER ---')
print('Improved code:')
print(state.improvement.improved_code)
print('\nChanges made:')
for change in state.improvement.changes_made:
    print(' -', change)
print('Step:', state.current_step)