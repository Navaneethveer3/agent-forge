from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# model = ChatOpenAI(
#     model="qwen2.5-coder-7b-instruct",
#     base_url="http://localhost:1234/v1",
#     api_key="lm-studio",
# )

model = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    thinking_level="low",
)


def get_model():
    return model