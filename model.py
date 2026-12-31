"""Build the dependency graph for the page."""


def find_impact(start, importers):
    # Walk backwards from a file to everyone who uses it.
    visited = {start}
    pending = [start]
    while pending:
        current = pending.pop()
        for path in importers[current]:
            if path not in visited:
                visited.add(path)
                pending.append(path)

    # A circular import can lead back to the starting file.
    visited.remove(start)
    return sorted(visited)


def build_graph(nodes):
    importers = {node['path']: [] for node in nodes}
    for node in nodes:
        for dependency in node['deps']:
            importers[dependency].append(node['path'])

    for node in nodes:
        path = node['path']
        node['direct'] = sorted(importers[path])
        node['impact'] = find_impact(path, importers)
    return nodes
