import unittest
import tempfile
from pathlib import Path
import f02

class Tests(unittest.TestCase):
    def fixture(self):
        return {"authority":"advisory","source":{"url":"https://example.invalid"},
                "flows":[{"id":"F01","from":"A","to":"B","interface":"HTTPS","validation":"scope","example":{"id":"synthetic"}}],
                "tests":[{"id":"V01","stimulus":"invalid scope","expected":"deny","status":"not_run"}],
                "configuration":{"parameters":{"scope":"read"}}}
    def test_valid(self):
        self.assertEqual(f02.validate_contract(self.fixture()),[])
    def test_duplicate(self):
        data=self.fixture();data["flows"].append(data["flows"][0].copy())
        self.assertIn("flows: invalid or duplicate ID",f02.validate_contract(data))
    def test_claim(self):
        data=self.fixture();data["tests"][0]["status"]="passed"
        self.assertIn("V01: execution claim without evidence_ref",f02.validate_contract(data))
    def test_validation(self):
        data=self.fixture();data["flows"][0].pop("validation")
        self.assertIn("F01: missing validation",f02.validate_contract(data))
    def test_dry_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=Path("derived/test.json")
            self.assertEqual(f02.write_outputs(root,{p:"{}"},False),[str(p)])
            self.assertFalse((root/p).exists())
            self.assertEqual(f02.write_outputs(root,{p:"{}"},True),[str(p)])
            self.assertEqual(f02.write_outputs(root,{p:"{}"},True),[])
    def test_outside(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                f02.write_outputs(Path(tmp),{Path("../outside.json"):"{}"},True)
if __name__=="__main__":
    unittest.main()
