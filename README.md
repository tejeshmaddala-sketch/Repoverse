# Repoverse

Repoverse shows how Python files in a project use each other. You can search for a function, read its code and see which other files might be affected if you change it.

![The demo showing imports and Python source](preview.png)

## Run it

Download and unzip the project. With Python 3.12 installed, double-click **Start.cmd** on Windows or run this command in the project folder.

```sh
python server.py --open
```

The page opens at http://127.0.0.1:8787. Press Ctrl+C in the terminal to stop it. No extra packages or account needed.

## Try the demo

1. The demo starts on `server.py`. Look for `from analyze import analyze` in the source.
2. Follow the arrow to `analyze.py`. Now the left side lists files that import it.
3. Search for `find_impact` and click the result. The set called `visited` keeps the search from looping if two files import each other.

To try a public Python project, enter `pallets/click` and click **Open project**.

## How it works

- `fetch.py` reads Python files from a GitHub ZIP in memory.
- `analyze.py` uses Python's built-in syntax parser to find imports, classes and functions.
- `model.py` follows imports backwards to find files that might need testing.
- `server.py` sends the results to the browser. The page uses HTML, CSS and JavaScript.

The demo works offline. Opening another project sends its name to GitHub. Use trusted public projects. Repoverse reads source without running it. It can miss dynamic imports, ambiguous names and files outside the scan limits (12 MB archive, 100 Python files, 120 KB per file and 2 MB total source). A link means a possible dependency, not proof that a change will break anything.

Run `python -m unittest` to check the examples or `python benchmark.py` to time the parser.
