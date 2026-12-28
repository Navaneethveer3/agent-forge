import hashlib

from codebase.schemas.code_chunk import CodeChunk

def generate_chunk_id(project_id : str, file_path : str, symbol_type : str, symbol_name : str,
                    parent_symbol : str | None, start_line : int):
    
    identity = (
        f"{project_id}:"
        f"{file_path}:"
        f"{symbol_type}:"
        f"{parent_symbol or ''}:"
        f"{symbol_name}:"
        f"{start_line}"
    )

    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def chunk_parsed_file(project_id : str, parsed_file : dict):
    chunks = []

    file_path = parsed_file["file_path"]
    language = parsed_file["language"]

    for symbol in parsed_file["symbols"]:
        chunk_id = generate_chunk_id(
            project_id=project_id,
            file_path=file_path,
            symbol_type=symbol["symbol_type"],
            symbol_name=symbol["name"],
            parent_symbol=symbol["parent_symbol"],
            start_line=symbol["start_line"],
        )

        chunk = CodeChunk(
            chunk_id=chunk_id,
            project_id=project_id,
            file_path=file_path,
            language=language,
            symbol_name=symbol["name"],
            symbol_type=symbol["symbol_type"],
            parent_symbol=symbol["parent_symbol"],
            start_line=symbol["start_line"],
            end_line=symbol["end_line"],
            content=symbol["content"],
        )

        chunks.append(chunk)
    

    imports = parsed_file.get("imports", [])

    if imports:
        imports_content = "\n".join(item["content"] for item in imports)

        start_line = min(item["start_line"] for item in imports)

        end_line = max(item["end_line"] for item in imports)

        chunk_id = generate_chunk_id(
            project_id=project_id,
            file_path=file_path,
            symbol_type="imports",
            symbol_name="imports",
            parent_symbol=None,
            start_line=start_line,
        )

        import_chunk = CodeChunk(
            chunk_id=chunk_id,
            project_id=project_id,
            file_path=file_path,
            language=language,
            symbol_name="imports",
            symbol_type="imports",
            parent_symbol=None,
            start_line=start_line,
            end_line=end_line,
            content=imports_content,
        )

        chunks.append(import_chunk)
    

    return chunks



if __name__=="__main__":
    from codebase.indexing.repository_scanner import scan_repository
    from codebase.indexing.language_parser import parse_file
    
    project_path = r"C:\Users\navan\Downloads\software_team\src\tools"

    project_id = "agent-forge-test"

    files = scan_repository(project_path)

    all_chunks = []

    for file_info in files:
        try:
            parsed_file = parse_file(file_info)

            chunks = chunk_parsed_file(project_id=project_id, parsed_file=parsed_file)

            all_chunks.extend(chunks)

        
        except Exception as e:
            print(
                f"Failed to process "
                f"{file_info['relative_path']} : {e}"
            )
    
    for chunk in all_chunks:
        print("\n----------------------------")

        print("Chunk ID:", chunk.chunk_id)
        print("File:", chunk.file_path)
        print("Language:", chunk.language)
        print("Symbol:", chunk.symbol_name)
        print("Type:", chunk.symbol_type)
        print("Parent:", chunk.parent_symbol)
        print("Lines:", chunk.start_line, "-", chunk.end_line)

        print("Content:")
        print(chunk.content)
    
    print("\nTotal chunks : ", len(all_chunks))