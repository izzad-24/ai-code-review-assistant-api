from app.config import settings
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

print('Model:', settings.groq_model)
print('Key loaded:', settings.groq_api_key[:8] + '...')

llm = ChatGroq(
    api_key=settings.groq_api_key,
    model=settings.groq_model,
    temperature=settings.groq_temperature
)

response = llm.invoke([HumanMessage(content='Reply with exactly: Groq connection successful')])
print('Response:', response.content)