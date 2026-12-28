import os
from pinecone import Pinecone
from dotenv import load_dotenv

from codebase.embeddings.embedding_model import EMBEDDING_DIMENSION

load_dotenv()


INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "agent-forge-codebase")


class PineconeStore():

    def __init__(self):
        api_key = os.getenv("PINECONE_API_KEY")

        if not api_key:
            raise ValueError("PINECONE_API_KEY is missing.")
        
        self.pc = Pinecone(api_key=api_key)
        self.index = self.initialize_index()

    def initialize_index(self):
        existing_indexes = {
            item.name
            for item in self.pc.indexes.list()
        }

        if INDEX_NAME not in existing_indexes:
            cloud = os.getenv("PINECONE_CLOUD", "aws")
            region = os.getenv("PINECONE_REGION", "us-east-1")

            schema = {
                "fields" : {
                    "embedding" : {
                        "type" : "dense_vector",
                        "dimension" : EMBEDDING_DIMENSION,
                        "metric" : "cosine",
                    }
                }
            }

            self.pc.indexes.create(
                name=INDEX_NAME,
                schema=schema,
                deployment={
                    "deployment_type" : "managed",
                    "cloud" : cloud,
                    "region" : region,
                },
            )
        
        return  self.pc.index(INDEX_NAME)
    

    def upsert_chunks(self, chunks, embeddings, namespace : str):
        if len(chunks)!=len(embeddings):
            raise ValueError("Chunks and embeddings mismatch.")
        
        if not chunks:
            return 0
        
        documents = []

        for chunk, embedding in zip(chunks, embeddings):
            if len(embedding) != EMBEDDING_DIMENSION:
                raise ValueError(
                    f"Invalid embedding dimension for "
                    f"{chunk.chunk_id}"
                )
            
            document = {
                "_id" : chunk.chunk_id,
                "embedding" : embedding,
                "project_id" : chunk.project_id,
                "file_path" : chunk.file_path,
                "language" : chunk.language,
                "symbol_name" : chunk.symbol_name,
                "symbol_type" : chunk.symbol_type,
                "start_line" : chunk.start_line,
                "end_line" : chunk.end_line,
                "content" : chunk.content,
            }

            if chunk.parent_symbol is not None:
                document["parent_symbol"] = (chunk.parent_symbol)
            
            documents.append(document)

        
        batch_size = 100

        for start in range(0, len(documents), batch_size):
            batch = documents[start:start+batch_size]

            self.index.documents.upsert(namespace=namespace, documents=batch)

        
        return len(documents)


if __name__=="__main__":
    from codebase.vector_store.namespace import get_user_namespace
    from codebase.embeddings.embedding_service import CodeEmbeddingService
    from codebase.schemas.code_chunk import CodeChunk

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

    embeddings = embedding_service.embed_chunks(chunks)

    store = PineconeStore()

    namespace = get_user_namespace(username="shiva", user_id="user-12345")

    count = store.upsert_chunks(chunks=chunks, embeddings=embeddings, namespace=namespace)

    print(f"Namespace : {namespace}")
    print(f"Vector uploaded : {count}")