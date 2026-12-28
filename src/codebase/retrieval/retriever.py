from codebase.embeddings.embedding_service import CodeEmbeddingService
from codebase.vector_store.pinecone_store import PineconeStore


class CodeRetriever:

    def __init__(self, embedding_service : CodeEmbeddingService, vector_store : PineconeStore):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
    
    def retrieve(self, query : str, namespace : str, project_id : str, top_k : int = 10,
                language : str | None = None, symbol_type : str | None = None, 
                min_score : float | None = None):

        if not query.strip():
            raise ValueError("Search query cannot be empty.")
        
        query_embedding = (self.embedding_service.embed_query(query))

        filters = {}

        if language:
            filters["language"] = {"$eq" : language}
        
        if symbol_type:
            filters["symbol_type"] = {"$eq" : symbol_type}
        
        results = self.vector_store.search_chunks(
            query_embedding=query_embedding,
            namespace=namespace,
            project_id=project_id,
            top_k=top_k,
            filters=filters or None,
        )

        if min_score is not None:
            results = [
                result
                for result in results
                if result["score"] >= min_score
            ]
        
        return results
    





if __name__=="__main__":
    from codebase.vector_store.namespace import get_user_namespace

    embedding_service = CodeEmbeddingService()
    vector_store = PineconeStore()

    retriever = CodeRetriever(embedding_service=embedding_service, vector_store=vector_store)

    namespace = get_user_namespace(username="shiva", user_id="user-12345")

    results = retriever.retrieve(
        query="Find the implementation of the divide method",
        namespace=namespace,
        project_id="test-project",
        top_k=5,
    )

    for result in results:
        print("\n-----------------------------")

        print("File:", result["file_path"])
        print("Symbol:", result["symbol_name"])
        print("Type:", result["symbol_type"])
        print("Parent:", result["parent_symbol"])

        print(
            "Lines:",
            result["start_line"],
            "-",
            result["end_line"],
        )

        print("Similarity:", result["score"])
        print("Code:\n", result["content"])