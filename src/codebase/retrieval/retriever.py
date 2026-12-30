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



    def retrieve_with_context(self, query : str, namespace : str, project_id : str,
                            top_k : int = 5, context_top_k : int = 10):

        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        query_embedding = self.embedding_service.embed_query(query)

        initial_results = self.vector_store.search_chunks(
            query_embedding=query_embedding,
            namespace=namespace,
            project_id=project_id,
            top_k=top_k,
        )

        expanded_results = []
        seen_chunks = set()

        def add_results(results, context_role):

            for result in results:
                chunk_id = result["chunk_id"]

                if chunk_id in seen_chunks:
                    continue

                seen_chunks.add(chunk_id)

                result["context_role"] = context_role

                expanded_results.append(result)
            

        add_results(initial_results, "primary")

        for result in initial_results:
            file_path = result["file_path"]
            symbol_type = result["symbol_type"]
            parent_symbol = result.get("parent_symbol")

            import_results = self.vector_store.search_chunks(
                query_embedding=query_embedding,
                namespace=namespace,
                project_id=project_id,
                top_k=1,
                filters={
                    "file_path" : {"$eq" : file_path},
                    "symbol_type" : {"$eq" : "imports"},
                },
            )

            add_results(import_results, "file_imports")

            if symbol_type == "method" and parent_symbol:
                sibling_results = (
                    self.vector_store.search_chunks(
                        query_embedding=query_embedding,
                        namespace=namespace,
                        project_id=project_id,
                        top_k=context_top_k,
                        filters={
                            "file_path" : {"$eq" : file_path},
                            "parent_symbol" : {"$eq" : parent_symbol},
                            "symbol_type" : {"$eq" : "method"}
                        },
                    )
                )

                add_results(sibling_results, "related_method")

            elif symbol_type == "class":

                method_results = (
                    self.vector_store.search_chunks(
                        query_embedding=query_embedding,
                        namespace=namespace,
                        project_id=project_id,
                        top_k=context_top_k,
                        filters={
                            "file_path" : {"$eq" : file_path},
                            "parent_symbol" : {"$eq" : result["symbol_name"]},
                            "symbol_type" : {"$eq" : "method"},
                        },
                    )
                )

                add_results(method_results, "class_method")

        
        return expanded_results
    

    def hybrid_retrieve(self, query : str, namespace : str, project_id : str, top_k : int = 10,
                        language : str = None, symbol_type : str = None):
        
        if not query.strip():
            raise ValueError("Search query cannot be empty.")
        
        query_embedding = self.embedding_service.embed_query(query)

        filters = {}

        if language:
            filters["language"] = {"$eq" : language}
        
        if symbol_type:
            filters["symbol_type"] = {"$eq" : symbol_type}
        
        return self.vector_store.hybrid_search_chunks(
            query=query,
            query_embedding=query_embedding,
            namespace=namespace,
            project_id=project_id,
            top_k=top_k,
            filters=filters or None,
        )

    
    def retrieve_and_rerank(self, query : str, namespace : str, project_id : str,
                        candidate_k : int = 20, top_n : int = 5):
        
        if top_n > candidate_k:
            raise ValueError("top_n cannot exceed candidate_k.")
        
        candidates = self.hybrid_retrieve(
            query=query,
            namespace=namespace,
            project_id=project_id,
            top_k=candidate_k,
        )

        if not candidates:
            return []
        
        results = self.vector_store.rerank_chunks(
            query=query,
            candidates=candidates,
            top_n=top_n,
        )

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