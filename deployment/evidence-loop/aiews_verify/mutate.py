"""Literal mutation of the code under test (rule ``aiews-mutation-v1``, JP-AIEWS-09202-11).

Claim-level proof needs a control that fails when the claim is false, not only when another part of the system
breaks. The verifier therefore derives the falsification itself, from the claim's literal text, instead of trusting a
falsifier written by the agent that wrote the claim: every occurrence of the literal in the production sources
(``src/``) is changed (a mark inserted after its first character), and the bound control method runs again. The run
also reports which control lines raised the assertion (see ``runner.py``), so the engine can require that the failing
assertion is one that states the literal.

Occurrences are found with ``tokenize`` (no import of candidate code): inside string tokens and f-string literal parts
(substring), as integer tokens (numeric equality) or as identifiers (reported as ``name``, never mutated: renaming code
breaks imports instead of testing a value). String-only expression statements (docstrings) are never mutated: they do
not change behaviour, only what introspection can see.
"""
import ast
import io
import re
import tokenize

RULE = 'aiews-mutation-v1'
MARK = 'Q9mut'
MAX_LITERALS = 64
_IDENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*')
_HEX = re.compile(r'0x[0-9a-fA-F]+')
_DEC = re.compile(r'[0-9]+')


def _mutated(literal):
    """Insert the mark inside the literal so equality, prefix, suffix and containment checks all see the change."""
    return literal[:1] + MARK + literal[1:]


def literal_list(values):
    if (not isinstance(values, list) or len(values) > MAX_LITERALS
            or any(not isinstance(v, str) or not 2 <= len(v) <= 200 or '\n' in v for v in values)
            or len(values) != len(set(values))):
        raise ValueError('expected a JSON list of distinct literals (2-200 characters, at most 64)')
    return values


def numeric(literal):
    """Integer value of a hexadecimal or decimal literal (leading zeros allowed), else None."""
    if _HEX.fullmatch(literal):
        return int(literal, 16)
    if _DEC.fullmatch(literal):
        return int(literal, 10)
    return None


def _offsets(source):
    starts, total = [0], 0
    for line in source.splitlines(keepends=True):
        total += len(line)
        starts.append(total)
    return starts


def _docstrings(source):
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return []
    return [(node.lineno, node.end_lineno) for node in ast.walk(tree)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)]


def scan(source, literal):
    """(kind, spans): spans are (start, end, replacement) character offsets in `source`."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return 'unparsable', []
    starts = _offsets(source)
    value = numeric(literal)
    skipped = _docstrings(source)
    last = literal.rsplit('.', 1)[-1]
    spans, named = [], False
    middle = getattr(tokenize, 'FSTRING_MIDDLE', None)
    for tok in tokens:
        if any(first <= tok.start[0] <= end for first, end in skipped):
            continue
        begin = starts[tok.start[0] - 1] + tok.start[1]
        if tok.type == tokenize.STRING or (middle is not None and tok.type == middle):
            text = tok.string
            index = text.find(literal)
            while index >= 0:
                spans.append((begin + index, begin + index + len(literal), _mutated(literal)))
                index = text.find(literal, index + len(literal))
        elif tok.type == tokenize.NUMBER and value is not None:
            try:
                found = int(tok.string.replace('_', ''), 0)
            except ValueError:
                continue
            if found == value:
                replacement = hex(found + 1) if tok.string.lower().startswith('0x') else str(found + 1)
                spans.append((begin, begin + len(tok.string), replacement))
        elif tok.type == tokenize.NAME and _IDENT.fullmatch(literal) and tok.string == last:
            named = True
    if spans:
        return ('number' if value is not None else 'string'), spans
    return ('name' if named else 'absent'), []


def apply(source, spans):
    for start, end, replacement in sorted(spans, reverse=True):
        source = source[:start] + replacement + source[end:]
    return source


def mutate(production, literal):
    """(kind, occurrences, mutated_files) over production sources {path: bytes}; only `.py` files are scanned."""
    kinds, mutated, occurrences = set(), {}, 0
    for path, data in sorted(production.items()):
        if not path.endswith('.py'):
            continue
        try:
            source = data.decode('utf-8')
        except UnicodeDecodeError:
            kinds.add('unparsable')
            continue
        kind, spans = scan(source, literal)
        kinds.add(kind)
        if spans:
            occurrences += len(spans)
            mutated[path] = apply(source, spans).encode('utf-8')
    if mutated:
        kind = 'number' if 'number' in kinds else 'string'
    else:
        kind = 'name' if 'name' in kinds else 'absent'
    return kind, occurrences, mutated
