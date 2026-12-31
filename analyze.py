"""Read Python syntax without running the project."""
import ast


def module_names(files):
    # src/shop/cart.py might be imported as shop.cart or src.shop.cart.
    names = {}
    for path in files:
        name = path.removesuffix('.py').replace('/', '.').removesuffix('.__init__')
        parts = name.split('.')
        for i in range(len(parts)):
            alias = '.'.join(parts[i:])
            names.setdefault(alias, set()).add(path)
    return names


def import_names(item, path):
    if isinstance(item, ast.Import):
        for alias in item.names:
            yield [alias.name]

    if isinstance(item, ast.ImportFrom):
        package = item.module or ''
        if item.level:
            folders = path.split('/')[:-item.level]
            package = '.'.join(folders + [package]).strip('.')

        # "from shop import cart" could refer to shop/cart.py or a name in shop.
        for alias in item.names:
            yield [package + '.' + alias.name, package]


def analyze(files):
    names = module_names(files)
    results = []
    for path, code in files.items():
        dependencies = set()
        symbols = []
        error = ''
        try:
            tree = ast.parse(code)
            for item in ast.walk(tree):
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    symbols.append({'name': item.name, 'start': item.lineno,
                                    'end': item.end_lineno})

                for choices in import_names(item, path):
                    for name in choices:
                        matches = names.get(name, set())
                        if len(matches) == 1:
                            dependencies.update(matches)
                            break
        except (SyntaxError, ValueError, RecursionError) as problem:
            error = str(problem)

        dependencies.discard(path)
        symbols.sort(key=lambda symbol: symbol['start'])
        results.append({'path': path, 'code': code, 'symbols': symbols,
                        'deps': sorted(dependencies), 'error': error})
    return results
