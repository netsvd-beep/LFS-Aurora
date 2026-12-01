import tempfile
import unittest
from pathlib import Path
from work_evidence import inspect_paths, has_verified_work
from vm_resource_guard import vm_admission

class WorkEvidenceTests(unittest.TestCase):
    def test_scoped_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'scope'
            root.mkdir()
            inside = root / 'artifact.txt'
            inside.write_text('test artifact')
            outside = Path(tmp) / 'outside.txt'
            outside.write_text('excluded')
            records = inspect_paths([inside, outside], root)
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]['size'], 13)
            self.assertEqual(len(records[0]['sha256']), 64)

    def test_prose_not_evidence(self):
        self.assertFalse(has_verified_work({'evidence': [{'kind': 'model_proposal', 'status': 'DONE'}]}))

    def test_unverified_record(self):
        self.assertFalse(has_verified_work({'evidence': [{'kind': 'verified_work_artifact', 'path': 'a', 'sha256': 'x', 'verification_passed': False}]}))

    def test_invalid_vm_request(self):
        self.assertFalse(vm_admission(memory_mib=1)[0])
        self.assertFalse(vm_admission(vcpus=0)[0])
