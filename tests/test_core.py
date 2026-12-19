import tempfile, unittest
from pathlib import Path
from html_a11y_check.__main__ import check
class Tests(unittest.TestCase):
    def test_accessible_page(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.html"; p.write_text('<html lang="en"><h1>Hi</h1><img alt="" src="x"><label for="q">Q</label><input id="q"><button>Go</button></html>')
            self.assertFalse(check(p))
    def test_duplicate_ids_point_back_to_the_first_line(self):
        findings = check(Path(__file__).parent / "fixtures" / "duplicate.html")
        self.assertEqual([item["rule"] for item in findings], ["duplicate-id", "duplicate-id"])
        self.assertEqual([item["line"] for item in findings], [4, 5])
        for item in findings:
            self.assertEqual(item["severity"], "error")
            self.assertIn("line 3", item["message"])

    def test_distinct_ids_and_label_references_are_valid(self):
        self.assertEqual(check(Path(__file__).parent / "fixtures" / "unique.html"), [])

    def test_findings(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.html"; p.write_text('<html><h1>A</h1><h3>B</h3><img src="x"><input><button></button></html>')
            rules={x["rule"] for x in check(p)}; self.assertTrue({"document-language","heading-order","image-alt","form-label","empty-control"}<=rules)
if __name__ == "__main__": unittest.main()
