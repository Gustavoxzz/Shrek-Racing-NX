import importlib.util
from pathlib import Path
import tempfile
import unittest

MODULE=Path(__file__).resolve().parents[1]/'tools/inventory_vfpu_fallbacks.py'
spec=importlib.util.spec_from_file_location('inventory_vfpu',MODULE)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

class InventoryTest(unittest.TestCase):
    def test_classifies_calls_and_tracks_unparsed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fixture.c'
            p.write_text('void f_08810000(CpuState *s) {\n'
                         'sr_begin(s, 0x08810000u, 0xd8000000u); sr_vfpu_interp(s,0xd8000000u);\n'
                         'sr_begin(s, 0x08810004u, 0xf8000000u); sr_vfpu_interp(s,0xf8000000u);\n'
                         'sr_vfpu_interp(s,variable);\n}\n')
            got=mod.inventory(Path(d))
            self.assertEqual(got['calls_by_family'],{'lv.q':1,'sv.q':1})
            self.assertEqual(got['unique_pcs'],2)
            self.assertEqual(got['calls_by_function'],{'f_08810000':2})
            self.assertEqual(got['unparsed_calls'],1)
    def test_requires_sources(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):mod.inventory(Path(d))
if __name__=='__main__':unittest.main()
