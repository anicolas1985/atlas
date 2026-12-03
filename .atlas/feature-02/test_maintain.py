import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("maintain", Path(__file__).with_name("maintain.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git","init","-q",str(self.root)],check=True)
        self.old = self.root / "Original"
        self.old.mkdir()
        (self.old / "README.md").write_text("[Inicio](../README.md)\n",encoding="utf-8")
        (self.old / m.META).write_text(json.dumps({"id":"CAP-TEST","type":"capability","name":"Test"}),encoding="utf-8")
        (self.root / "README.md").write_text("[Ver](Original/README.md#titulo)\n",encoding="utf-8")
        m.git(self.root,"add",".")
        m.git(self.root,"-c","user.name=ATLAS","-c","user.email=atlas@example.invalid","commit","-qm","fixture")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rename(self):
        m.git(self.root,"mv","Original","Nuevo nombre")
        entities=m.discover(self.root)
        self.assertEqual(entities["CAP-TEST"]["path"],"Nuevo nombre/README.md")
        mapping=m.renamed(self.root,"HEAD")
        dry=m.process_links(self.root,mapping)
        self.assertEqual(len(dry["proposed_link_changes"]),1)
        self.assertIn("Original", (self.root/"README.md").read_text())
        applied=m.process_links(self.root,mapping,True)
        self.assertEqual(applied["unresolved_links"],[])
        self.assertIn("Nuevo%20nombre/README.md#titulo",(self.root/"README.md").read_text())
        self.assertIn("Nuevo%20nombre/README.md",m.index_text(entities,Path("Explorar/Por-ID.md")))
        self.assertEqual(m.process_links(self.root,{})["unresolved_links"],[])

    def test_duplicate_id(self):
        duplicate=self.root/"Duplicate"
        duplicate.mkdir()
        (duplicate/m.META).write_text((self.old/m.META).read_text())
        (duplicate/"README.md").write_text("")
        with self.assertRaises(ValueError):
            m.discover(self.root)

    def test_missing_link_and_code_fence(self):
        (self.root/"README.md").write_text("[bad](missing.md)\n~~~md\n[example](example.md)\n~~~\n")
        result=m.process_links(self.root,{})
        self.assertEqual(len(result["unresolved_links"]),1)

    def test_ambiguous_rename(self):
        m.git(self.root,"mv","Original","Moved")
        mapping=m.renamed(self.root,"HEAD")
        self.old.mkdir()
        (self.old/"README.md").write_text("different")
        result=m.process_links(self.root,mapping,True)
        self.assertTrue(any(e["reason"]=="ambiguous destination" for e in result["unresolved_links"]))
        self.assertIn("Original/README.md",(self.root/"README.md").read_text())

if __name__=="__main__":
    unittest.main()
