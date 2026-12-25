import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from sensor_labels import annotate


class Tests(unittest.TestCase):
    def run_csv(self, raw, manifest):
        out = io.StringIO(newline="")
        annotate(io.StringIO(raw, newline=""), out, manifest)
        return list(csv.reader(io.StringIO(out.getvalue(), newline="")))

    def test_duplicate_input_titles_get_distinct_units(self):
        rows = self.run_csv("time,GPU Core,GPU Core\n1735120000,45.5,100\n", [
            {"header":"time"}, {"header":"GPU Core","unit":"°C"}, {"header":"GPU Core","unit":"%"}])
        self.assertEqual(rows, [["time","GPU Core [°C]","GPU Core [%]"], ["1735120000","45.5","100"]])

    def test_same_units_use_stable_ids(self):
        rows = self.run_csv('Probe,Probe\n"1,0",\n', [
            {"header":"Probe","unit":"°C","id":"inlet"}, {"header":"Probe","unit":"°C","id":"outlet"}])
        self.assertEqual(rows, [["Probe [°C] (inlet)", "Probe [°C] (outlet)"], ["1,0",""]])

    def test_no_guesses_or_collisions(self):
        with self.assertRaisesRegex(ValueError,"collide"):
            self.run_csv("A,A\n", [{"header":"A"},{"header":"A"}])

    def test_stale_manifest_rejected(self):
        with self.assertRaisesRegex(ValueError,"differs"):
            self.run_csv("a,b\n", [{"header":"b"},{"header":"a"}])

    def test_cli_preserves_input_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"out.csv"
            command=[sys.executable,"sensor_labels.py","examples/input.csv","examples/columns.json",str(out)]
            first=subprocess.run(command,capture_output=True)
            self.assertEqual(first.returncode,0,first.stderr)
            result=out.read_bytes()
            self.assertIn(b"GPU Core [%]",result)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            self.assertEqual(out.read_bytes(),result)

    def test_cli_does_not_create_output_for_truncated_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"bad.csv"
            out=Path(tmp)/"out.csv"
            src.write_text("time,GPU Core,GPU Core\n1735,45\n")
            run=subprocess.run([sys.executable,"sensor_labels.py",str(src),"examples/columns.json",str(out)],capture_output=True)
            self.assertNotEqual(run.returncode,0)
            self.assertIn(b"wrong number",run.stderr)
            self.assertFalse(out.exists())
