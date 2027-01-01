from pathlib import Path
from functools import lru_cache

from tree_sitter import Parser
from tree_sitter_language_pack import get_language


LANGUAGE_NAMES = {
    "python": "python",
    "java": "java",
    "javascript": "javascript",
    "typescript": "typescript",
    "tsx": "tsx",
}

CLASS_NODE_TYPES = {
    "python": {"class_definition"},
    "java": {
        "class_declaration",
        "interface_declaration",
        "enum_declaration",
        "record_declaration",
    },
    "javascript": {"class_declaration"},
    "typescript": {"class_declaration"},
    "tsx": {"class_declaration"},
}

FUNCTION_NODE_TYPES = {
    "python": {"function_definition"},
    "java": {
        "method_declaration",
        "constructor_declaration",
    },
    "javascript": {
        "function_declaration",
        "generator_function_declaration",
        "method_definition",
    },
    "typescript": {
        "function_declaration",
        "generator_function_declaration",
        "method_definition",
        "method_signature",
    },
    "tsx": {
        "function_declaration",
        "generator_function_declaration",
        "method_definition",
    },
}

IMPORT_NODE_TYPES = {
    "python": {
        "import_statement",
        "import_from_statement",
    },
    "java": {"import_declaration"},
    "javascript": {"import_statement"},
    "typescript": {"import_statement"},
    "tsx": {"import_statement"},
}

CALL_NODE_TYPES = {
    "python": {"call"},
    "java": {
        "method_invocation",
        "object_creation_expression",
    },
    "javascript": {"call_expression", "new_expression"},
    "typescript": {"call_expression", "new_expression"},
    "tsx": {"call_expression", "new_expression"},
}




@lru_cache(maxsize=len(LANGUAGE_NAMES))
def get_language_parser(language : str):
    grammar = LANGUAGE_NAMES.get(language)
    
    if grammar is None:
        raise ValueError(f"Unsupported language : {language}")
    
    return Parser(get_language(grammar))


def get_node_name(node, source : bytes):
    name_node = node.child_by_field_name("name")

    if name_node is None:
        return None
    
    return source[
        name_node.start_byte:name_node.end_byte
    ].decode("utf-8", errors="replace")


def get_parent_class(node, source : bytes):
    parent = node.parent

    while parent is not None:
        if parent.type in {
            "class_definition",
            "class_declaration",
            "interface_declaration",
            "enum_declaration",
            "record_declaration"
        }:
            return get_node_name(parent, source)
        
        parent = parent.parent
    
    return None


def get_source_content(node, source : bytes):
    return source[
        node.start_byte:node.end_byte
    ].decode("utf-8", errors="replace")



def get_line_range(node):
    start_line = node.start_point.row+1
    end_point = node.end_point

    end_line = (
        end_point.row+1
        if end_point.column > 0
        else max(start_line, end_point.row)
    )

    return start_line, end_line


def parse_file(file_info : dict):
    file_path = Path(file_info["absolute_path"])
    language = file_info["language"]

    if not file_path.is_file():
        raise FileNotFoundError(file_path)
    
    source = file_path.read_bytes()

    try:
        source.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ValueError(f"File is not valid UTF-8 : {file_path}") from e
    
    parser = get_language_parser(language)
    tree = parser.parse(source)
    root_node = tree.root_node

    classes = CLASS_NODE_TYPES[language]
    functions = FUNCTION_NODE_TYPES[language]
    imports = IMPORT_NODE_TYPES[language]

    symbols = []
    import_statements = []

    call_sites = []

    def traverse(node, current_symbol=None):
        node_type = node.type
        active_symbol = current_symbol

        if node_type in imports:
            start_line, end_line = get_line_range(node)

            import_statements.append({
                "content" : get_source_content(node, source),
                "start_line" : start_line,
                "end_line" : end_line,
            })

        if node_type in classes:
            name = get_node_name(node, source)

            if name:
                start_line, end_line = get_line_range(node)

                active_symbol = {
                    "name" : name,
                    "symbol_type" : "class",
                }

                symbols.append({
                    "name" : name,
                    "symbol_type" : "class",
                    "parent_symbol" : get_parent_class(node, source),
                    "start_line" : start_line,
                    "end_line" : end_line,
                    "content" : get_source_content(node, source),
                })
        
        elif node_type in functions:
            name = get_node_name(node, source)

            if name:
                parent_class = get_parent_class(node, source)

                active_symbol = {
                    "name" : name,
                    "symbol_type" : (
                        "method" if parent_class else "function"
                    ),
                }

                start_line, end_line = get_line_range(node)

                symbols.append({
                    "name" : name,
                    "symbol_type" : (
                        "method" if parent_class else "function"
                    ),
                    "parent_symbol" : parent_class,
                    "start_line" : start_line,
                    "end_line" : end_line,
                    "content" : get_source_content(node, source),
                })

        
        if node_type in CALL_NODE_TYPES[language]:
            target = get_call_target(node, source, language)

            if target:
                call_sites.append({
                    "caller_name" : (
                        active_symbol["name"]
                        if active_symbol else None
                    ),
                    "caller_type" : (
                        active_symbol["symbol_type"]
                        if active_symbol else None
                    ),
                    "target_expression" : target,
                    "target_name" : target.split(".")[-1],
                    "line_number" : node.start_point.row+1,
                })
        
        for child in node.children:
            traverse(child, active_symbol)
    
    traverse(root_node)

    return {
        "file_path" : file_info["relative_path"],
        "language" : language,
        "symbols" : symbols,
        "imports" : import_statements,
        "call_sites" : call_sites,
        "has_syntax_errors" : root_node.has_error,
    }


def get_call_target(node, source : bytes, language : str):
    if language == "python":
        target_node = node.child_by_field_name("function")
    
    elif language == "java":
        target_node = (
            node.child_by_field_name("name")
            or node.child_by_field_name("type")
        )
    
    else:
        target_node = node.child_by_field_name("function")

        if target_node is None and node.type == "new_expression":
            target_node = node.child_by_field_name("constructor")
        
    
    if target_node is None:
        return None
    
    return source[
        target_node.start_byte:target_node.end_byte
    ].decode("utf-8", errors="replace")

    


# if __name__ == "__main__":
#     project_path = r"C:\Users\navan\Downloads\software_team\src\tools"

#     from codebase.indexing.repository_scanner import scan_repository

#     files = scan_repository(project_path)

#     for file_info in files:
#         try:
#             result = parse_file(file_info)

#             print(f"\nFILE : {result['file_path']}")
#             print(f"Language : {result['language']}")
#             print(f"Syntax errors : {result['has_syntax_errors']}")

#             for symbol in result["symbols"]:
#                 print(
#                     f"{symbol['symbol_type']} "
#                     f"{symbol['name']} "
#                     f"({symbol['start_line']}-"
#                     f"{symbol['end_line']})"
#                 )
            
#             for import_info in result["imports"]:
#                 print(f"Import : {import_info['content']}")
            
        
#         except Exception as e:
#             print(f"Failed to parse {file_info['relative_path']} : {e}")