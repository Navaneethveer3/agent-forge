from langchain_google_genai import GoogleGenerativeAIEmbeddings

MODEL_NAME = "gemini-embedding-001"

EMBEDDING_DIMENSION = 768



def get_document_embedding_model():
    return GoogleGenerativeAIEmbeddings(
        model=MODEL_NAME,
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=EMBEDDING_DIMENSION,
    )



def get_query_embedding_model():
    return GoogleGenerativeAIEmbeddings(
        model=MODEL_NAME,
        task_type="RETRIEVAL_QUERY",
        output_dimensionality=EMBEDDING_DIMENSION,
    )