import io
import re
import zipfile
from urllib.request import urlopen

LIMIT = 12_000_000


def repository(url):
    match = re.fullmatch(r'(?:https://github\.com/)?([a-zA-Z0-9_-]+/[\w.-]+)/?', url.strip(), re.ASCII)
    if not match:
        raise ValueError('Enter a public GitHub project as owner/repo.')
    slug = match[1].removesuffix('.git')
    if slug.split('/')[1] in ('', '.', '..'):
        raise ValueError('Invalid repository name.')
    return slug


def download(slug):
    with urlopen('https://codeload.github.com/' + slug + '/zip/HEAD', timeout=18) as response:
        data = response.read(LIMIT+1)
    if len(data) > LIMIT:
        raise ValueError('Archive exceeds 12 MB. Try a smaller project.')
    return unpack(data)


def unpack(data):
    files = {}
    total = skipped = 0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for item in sorted(archive.infolist(), key=lambda i: (i.filename.count('/'), i.filename)):
            path = item.filename.partition('/')[2]
            if not path.endswith('.py'):
                continue
            if (len(files) >= 100 or item.file_size > 120000 or total + item.file_size > 2000000
                    or set(path.split('/')) & {'vendor', '.venv', 'venv', 'node_modules', '..'}):
                skipped += 1
                continue
            total += item.file_size
            files[path] = archive.read(item).decode('utf-8-sig', 'replace')
    if not files:
        raise ValueError('No supported Python files found.')
    return files, skipped

