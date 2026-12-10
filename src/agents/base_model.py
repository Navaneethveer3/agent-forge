from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# model = ChatOpenAI(
#     model="qwen2.5-coder-7b-instruct",
#     base_url="http://localhost:1234/v1",
#     api_key="lm-studio",
# )



def get_model(model_name : str = None):
    if model_name is None:
        model_name = "gemini-3-flash-preview"
    model = ChatGoogleGenerativeAI(
        model= model_name,
        thinking_level="low",
    )
    return model