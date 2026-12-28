from codebase.embeddings.embedding_model import (
    get_document_embedding_model,
    get_query_embedding_model
)
from codebase.schemas.code_chunk import CodeChunk

from dotenv import load_dotenv

load_dotenv()



def build_embedding_text(chunk : CodeChunk):

    return f"""
    LANGUAGE : {chunk.language}
    FILE : {chunk.file_path}
    Symbol Type : {chunk.symbol_type}
    Symbol Name : {chunk.symbol_name}
    Parent Symbol : {chunk.parent_symbol or "None"}
    Source Code :
    {chunk.content}
    """.strip()


class CodeEmbeddingService():
    def __init__(self):
        self.document_model = get_document_embedding_model()
        self.query_model = get_query_embedding_model()

    def embed_chunks(self, chunks : list[CodeChunk], batch_size : int = 50):
        if not chunks:
            return []
        
        embedding_texts = [
            build_embedding_text(chunk)
            for chunk in chunks
        ]

        embeddings = []

        for start in range(0, len(embedding_texts), batch_size):

            batch = embedding_texts[start:start+batch_size]

            batch_embeddings = (
                self.document_model.embed_documents(batch, batch_size=batch_size)
            )

            embeddings.extend(batch_embeddings)
        


        if len(embeddings)!=len(chunks):
            raise RuntimeError("Embedding count does not match chunk count.")
        
        return embeddings
    

    def embed_query(self, query : str):
        return self.query_model.embed_query(query)
    


if __name__=="__main__":
    
    chunks = [
        CodeChunk(
            chunk_id="test-001",
            project_id="test-project",
            file_path="calculator.py",
            language="python",
            symbol_name="divide",
            symbol_type="method",
            parent_symbol="Calculator",
            start_line=10,
            end_line=12,
            content="""
    def divide(self, a, b):
        return a / b
    """,
        ),
        CodeChunk(
            chunk_id="test-002",
            project_id="test-project",
            file_path="calculator.py",
            language="python",
            symbol_name="add",
            symbol_type="method",
            parent_symbol="Calculator",
            start_line=5,
            end_line=6,
            content="""
    def add(self, a, b):
        return a + b
    """,
        ),
    ]

    embedding_service = CodeEmbeddingService()

    vectors = embedding_service.embed_chunks(chunks)

    print(f"Number of vectors : {len(vectors)}")
    print(f"Vector dimension : {len(vectors[0])}")

    query = "Where is the division operation implemented?"

    query_vector = embedding_service.embed_query(query)

    print(f"Query vector dimension : {len(query_vector)}")