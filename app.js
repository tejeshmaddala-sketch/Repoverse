const get = id => document.getElementById(id);
let files = [];
let current;

async function openProject(url) {
  get("message").textContent = "Reading Python files…";
  get("open").disabled = get("demo").disabled = true;
  try {
    const response = await fetch("/scan", { method: "POST", body: url });
    if (!response.ok) throw new Error(await response.text());

    const project = await response.json();
    files = project.files;
    get("project").textContent = project.name;
    get("count").textContent = files.length + " files · " + project.skipped + " skipped";
    get("message").textContent = "";
    get("search").value = "";
    document.querySelector("main").hidden = false;
    const first = files.find(file => file.path === "server.py" || file.deps.length);
    showFile(url ? first || files[0] : files.find(file => file.path === "server.py"));
  } catch (error) {
    get("message").textContent = error.message;
  } finally {
    get("open").disabled = get("demo").disabled = false;
  }
}

function fileButton(file, symbolIndex = -1) {
  const button = document.createElement("button");
  button.textContent = file.path;
  if (symbolIndex >= 0) {
    button.textContent = file.symbols[symbolIndex].name + " · " + file.path;
  }
  if (file === current) button.className = "selected";
  button.onclick = () => showFile(file, symbolIndex);
  return button;
}

function search() {
  const query = get("search").value.trim().toLowerCase();
  const results = get("results");
  results.replaceChildren();
  for (const file of files) {
    if (file.path.toLowerCase().includes(query)) results.append(fileButton(file));
    if (!query) continue;
    file.symbols.forEach((symbol, index) => {
      if (symbol.name.toLowerCase().includes(query)) results.append(fileButton(file, index));
    });
  }
  if (!results.children.length) results.textContent = "No matches";
}

function listFiles(id, paths, emptyText) {
  const box = get(id);
  box.replaceChildren();
  for (const path of paths) {
    const file = files.find(item => item.path === path);
    box.append(fileButton(file));
  }
  if (!paths.length) box.textContent = emptyText;
}

function showFile(file, symbolIndex = -1) {
  current = file;
  search();
  get("current").textContent = file.path;
  listFiles("users", file.direct, "No importers");
  listFiles("imports", file.deps, "No local imports");
  const direct = file.direct.length;
  const indirect = file.impact.length - direct;
  get("impact").textContent = direct + " direct importers and " + indirect + " indirect importers.";
  listFiles("affected", file.impact, "No other files found using this one.");

  const menu = get("symbol");
  menu.replaceChildren(new Option("Whole file", -1));
  file.symbols.forEach((symbol, index) => {
    menu.add(new Option(symbol.name + " · line " + symbol.start, index));
  });
  menu.value = symbolIndex;
  showSource();
}

function showSource() {
  const lines = current.code.split("\n");
  const symbol = current.symbols[get("symbol").value];
  const start = symbol ? symbol.start : 1;
  const end = symbol ? symbol.end : lines.length;
  get("location").textContent = current.error || current.path + " · lines " + start + "–" + end;
  // Python counts lines from 1, but JavaScript arrays start at 0.
  get("source").textContent = lines.slice(start - 1, end).join("\n");
  get("source").scrollTop = 0;
}

document.querySelector("form").onsubmit = event => {
  event.preventDefault();
  openProject(get("url").value.trim());
};
get("search").oninput = search;
get("symbol").onchange = showSource;
get("demo").onclick = () => openProject("");
openProject("");

