"""Static analysis only. Repository code never runs."""
import ast
from pathlib import PurePosixPath


def module(path):
    return path.removesuffix('.py').replace('/', '.').removesuffix('.__init__')


def imports(tree, path):
    package = path.split('/')[:-1]
    for item in ast.walk(tree):
        if isinstance(item, ast.Import):
            yield from (alias.name for alias in item.names)
        if isinstance(item, ast.ImportFrom):
            base = package[:len(package)+1-item.level] if item.level else []
            name = '.'.join(base + ([item.module] if item.module else []))
            for alias in item.names:
                yield name + '.' + alias.name, name


def symbols(tree):
    for item in ast.walk(tree):
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield dict(name=item.name, start=item.lineno, end=item.end_lineno,
                       doc=ast.get_docstring(item) or '',
                       kind='class' if isinstance(item, ast.ClassDef) else 'function')


def analyze(files):
    nodes = []
    aliases = {}
    for path in files:
        parts = module(path).split('.')
        for i in range(len(parts)):
            aliases.setdefault('.'.join(parts[i:]), set()).add(path)
    for path, code in files.items():
        deps = set()
        definitions = []
        error = ''
        try:
            tree = ast.parse(code)
            definitions = sorted(symbols(tree), key=lambda s: s['start'])
            for entry in imports(tree, path):
                for name in (entry if isinstance(entry, tuple) else [entry]):
                    options = aliases.get(name, set())
                    if len(options) == 1:
                        deps.update(options)
                        break
        except (SyntaxError, ValueError, RecursionError) as exc:
            error = str(exc)
        nodes.append(dict(path=path, name=PurePosixPath(path).name, code=code,
                          symbols=definitions, deps=sorted(deps-{path}), error=error))
    return nodes

