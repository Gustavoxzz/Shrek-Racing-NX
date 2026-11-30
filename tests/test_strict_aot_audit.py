import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/check_strict_aot.py'

@unittest.skipUnless(shutil.which('cc') and shutil.which('nm'), 'cc e nm necessários')
class StrictAotGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.source = self.root / 'generated.c'
        self.source.write_text('int generated(void) { return 0; }\n')
        self.binary = self.root / 'demo'

    def tearDown(self):
        self.tmp.cleanup()

    def build(self, code):
        src = self.root / 'host.c'; src.write_text(code)
        subprocess.run(['cc','-O0','-g',str(src),'-o',str(self.binary)],check=True)

    def run_gate(self):
        return subprocess.run(['python3',str(TOOL),'--binary',str(self.binary),'--source',str(self.source)],capture_output=True,text=True)

    def test_clean_binary_and_source(self):
        self.build('int main(void) { return 0; }\n')
        self.assertEqual(self.run_gate().returncode,0)

    def test_generated_fallback_is_rejected(self):
        self.build('int main(void) { return 0; }\n')
        self.source.write_text('void f(void) { sr_vfpu_interp(0, 0); }\n')
        self.assertEqual(self.run_gate().returncode,1)

    def test_linked_interpreter_is_rejected(self):
        self.build('void sr_guest_interp_run(void) {} int main(void) { sr_guest_interp_run(); return 0; }\n')
        result=self.run_gate();self.assertEqual(result.returncode,1);self.assertIn('sr_guest_interp_run',result.stdout)

    def test_stripped_binary_is_not_accepted_as_evidence(self):
        if not shutil.which('strip'): self.skipTest('strip ausente')
        self.build('int main(void) { return 0; }\n')
        subprocess.run(['strip','-s',str(self.binary)],check=True)
        self.assertEqual(self.run_gate().returncode,2)

if __name__ == '__main__': unittest.main()
