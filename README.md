# Repoverse

Explore a Python project before changing it. Select a module to see what it imports, who imports it, and how far a change might travel.

![Repoverse exploring its own Python modules](preview.png)

## Run locally

Use Python 3.12 and a modern browser. No pip install, GitHub token, database or build step is needed.

```sh
python -B server.py --open
```

On Windows, double-click **Start.cmd**. Open http://127.0.0.1:8787 if the browser doesn't launch. Stop the server with Ctrl+C.

1. Start with the offline demo. Select **fetch.py** to see its importers.
2. Search for **unpack** and select the result to jump to its source range.
3. Enter **pallets/click** to explore a public GitHub project. Check the skipped-file count before drawing conclusions.

## Design

```mermaid
flowchart LR
  A[GitHub HEAD archive] --> B[In-memory Python sources]
  B --> C[Python AST]
  C --> D[Import index and symbol ranges]
  D --> E[Browser graph and source view]
  E --> F[Reverse dependency traversal]
```

The resolver indexes module paths and their unique suffixes to handle src layouts. It tries a submodule before falling back to the imported package. The browser builds a reverse adjacency list once per scan. Traversing reachable importers takes O(V + E) time in the worst case. A visited set prevents cycles from counting the starting file.

The default search matches file paths and symbol names. Optional experimental AI features use an existing local Ollama server on port 11434. Set REPOVERSE_MODEL to an installed local model name before launch. Explanation needs generation support and semantic ranking needs embeddings. Ranking compares the first 80 symbol snippets using vector dot products. Explanations use up to 5,000 characters from the selected range. Check generated claims against the displayed source. No model is bundled.

## Boundaries

- Local single-user tool. Keep it on loopback. Use trusted public projects. The analyzer reads ZIP entries in memory without extracting or executing project code. Parsing still consumes CPU and memory.
- Maximum 12 MB download, 100 Python files, 120 KB per file and 2 MB total source. UTF-8 decoding replaces invalid bytes. The map displays up to six neighbors per side.
- Static imports approximate dependencies. Conditional imports, namespace packages, dynamic loading, duplicate paths and skipped files can affect results. Impact measures reachability, not actual breakage.
- GitHub receives the requested project path. The demo works offline.

## Tests and benchmark

```sh
python -B -m unittest -v
python -B benchmark.py
```

The benchmark reports median analysis time over 11 runs on a generated 100-module import chain. It excludes network, UI and model latency.
