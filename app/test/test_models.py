from app.schemas.models import CodeReviewRequest, SupportedLanguage

# Valid request
req = CodeReviewRequest(code='def hello(): return 42', language='python')
print('Valid request:', req.model_dump())

# This should FAIL — code too short
try:
    bad = CodeReviewRequest(code='x', language='python')
except Exception as e:
    print('\nCaught expected error:', type(e).__name__)