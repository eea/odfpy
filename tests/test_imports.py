import subprocess
import sys
import unittest


class TestImports(unittest.TestCase):
    def test_imports_leave_module_search_path_unchanged(self):
        # Other tests may already have imported odf during collection.
        subprocess.check_call([sys.executable, '-c', '''
import sys
before = sys.path[:]
from odf import dr3d, draw, easyliststyle, odf2xhtml, opendocument, text
assert sys.path == before, (before, sys.path)
assert odf2xhtml.load is opendocument.load
'''])
