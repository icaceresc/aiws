"""Static, unambiguous control-method selection (no candidate imports)."""
import ast
import re

METHOD = re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,99}\Z')


def method_node(source, name):
    if not isinstance(name, str) or not METHOD.fullmatch(name) or not name.startswith('test_'):
        raise ValueError('invalid test method name')
    tree = ast.parse(source)
    matches = [(owner, node) for owner in tree.body if isinstance(owner, ast.ClassDef)
               for node in owner.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and node.name == name]
    if len(matches) != 1:
        raise ValueError('method must occur exactly once in a control class')
    owner, node = matches[0]
    if node.decorator_list or owner.decorator_list:
        raise ValueError('decorated control methods/classes cannot bind claims')
    for sibling in owner.body:
        if sibling is node:
            continue
        if any((isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store) and part.id == name)
               or (isinstance(part, ast.Attribute) and isinstance(part.ctx, ast.Store) and part.attr == name)
               for part in ast.walk(sibling)):
            raise ValueError('rebound control method name')
    return owner, node


def method_source(source, name):
    _, node = method_node(source, name)
    return ast.get_source_segment(source, node)


def method_names(value):
    names = value.split(',') if isinstance(value, str) else list(value)
    if not names or len(names) != len(set(names)) or any(
            not isinstance(name, str) or not METHOD.fullmatch(name) or not name.startswith('test_')
            for name in names):
        raise ValueError('expected distinct test_* method names')
    return names
