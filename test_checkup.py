import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from csv_safety_checkup import inspect_csv
from csv_safety_checkup import main

class CSVTests(unittest.TestCase):
    def codes(self, data, **kwargs):
        return {x["code"] for x in inspect_csv(data, **kwargs)["findings"]}

    def test_clean_quoted_multiline_utf8(self):
        report = inspect_csv('name,note\r\n"Fictional, person","two\nlines"\r\n'.encode())
        self.assertEqual(report["records"], 2)
        self.assertEqual(report["warning_count"], 0)

    def test_formula_and_signed_number(self):
        report = inspect_csv(b"name,value\nexample,=1+1\nexample,-12.5\n")
        self.assertEqual(report["warning_count"], 1)
        self.assertEqual({f["code"] for f in report["findings"]}, {"formula-like", "signed-number"})

    def test_full_width_whitespace_control_and_bom(self):
        self.assertIn("formula-like", self.codes('\ufeffa,b\nx,  ＝1+1\n'.encode()))
        self.assertIn("leading-control", self.codes(b'a,b\nx,"\tplain"\n'))
        self.assertIn("control-character", self.codes(b"a,b\nx,\x1b[31m\n"))

    def test_uneven_records(self):
        self.assertIn("uneven-record", self.codes(b"a,b\nx,y,z\n"))

    def test_delimiter_explicit(self):
        report = inspect_csv(b"a;b\nx;=1+1\n", delimiter=";")
        self.assertEqual(report["findings"][0]["column"], 2)

    def test_malformed_and_unsupported(self):
        for data in (b'a,b\n"unterminated', b"\xff", b"a\x00b", b"x" * (5*1024*1024+1)):
            with self.assertRaises((ValueError, UnicodeError)):
                inspect_csv(data)
        with self.assertRaises(ValueError):
            inspect_csv(b"a,b", delimiter=":")

    def test_reports_omit_cell_contents(self):
        report = json.dumps(inspect_csv(b"name,value\nSECRET,=PRIVATE_FORMULA()"))
        self.assertNotIn("SECRET", report)
        self.assertNotIn("PRIVATE_FORMULA", report)

    def test_findings_cap_still_counts_warnings(self):
        data = b"a,b\n" + b"x,-1\n"*1001 + b"x,=1+1\n"
        report = inspect_csv(data)
        self.assertTrue(report["truncated"])
        self.assertEqual(len(report["findings"]), 1000)
        self.assertEqual(report["warning_count"], 1)

    def test_cli_no_overwrite_and_json(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/"input.csv"
            output = Path(folder)/"report.json"
            source.write_bytes(b"a,b\nx,=1+1\n")
            self.assertEqual(main([str(source), "--json", "--output", str(output)]), 1)
            self.assertEqual(json.loads(output.read_text())["records"], 2)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(source), "--output", str(source)]), 2)
            self.assertEqual(source.read_bytes(), b"a,b\nx,=1+1\n")
            self.assertEqual(output.read_bytes()[:1], b"{")

if __name__ == "__main__":
    unittest.main()

