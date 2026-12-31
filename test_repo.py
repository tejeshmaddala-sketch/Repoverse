import io
import unittest
import zipfile

from analyze import analyze
from fetch import repository, unpack


class Tests(unittest.TestCase):
    def test_cycle(self):
        a, b = analyze({'pkg/a.py':'from . import b', 'pkg/b.py':'import pkg.a'})
        self.assertEqual(a['deps'], ['pkg/b.py'])
        self.assertEqual(b['deps'], ['pkg/a.py'])

    def test_symbols(self):
        node, = analyze({'x.py':'async def hello():\n    return 1'})
        self.assertEqual(node['symbols'][0]['end'], 2)

    def test_parse_error(self):
        self.assertTrue(analyze({'x.py':'def bad('})[0]['error'])

    def test_archive(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as z:
            z.writestr('main/a.py', 'raise Exception()')
            z.writestr('main/../escape.py', '')
            z.writestr('main/large.py', 'x'*120001)
        self.assertEqual(unpack(data.getvalue()), ({'a.py':'raise Exception()'}, 2))

    def test_url(self):
        self.assertEqual(repository('https://github.com/a/b.git'), 'a/b')
        for url in ('https://example.org/a/b', 'a/..', 'http://localhost'):
            with self.assertRaises(ValueError):
                repository(url)


class ImpactTests(unittest.TestCase):
    def test_cycle_and_indirect_import(self):
        from model import build_graph
        files = {'a.py': 'import b', 'b.py': 'import a', 'c.py': 'import b'}
        a, b, c = build_graph(analyze(files))
        self.assertEqual(a['direct'], ['b.py'])
        self.assertEqual(a['impact'], ['b.py', 'c.py'])
        self.assertEqual(c['impact'], [])
