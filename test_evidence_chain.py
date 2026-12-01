import hashlib,json,os,tempfile,time,unittest
from pathlib import Path
from evidence_chain import VERSION,canonical,current,digest,review_current

class CausalChain(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
  self.base=Path(self.tmp.name); self.model=self.base/'model.json'; self.model.write_text('A')
  self.r={'run_id':'r1','project_id':'linux-vm-01','model_run_id':'m1','last_model_artifact':str(self.model),'peer_review_run_id':'review1'}
  self.make_verification('v1')
 def make_verification(self,name):
  p=self.base/(name+'.json'); obj={'run_id':'r1','project_id':'linux-vm-01','model_run_id':self.r['model_run_id'],'model_artifact':str(self.model),'model_artifact_sha256':digest(self.model),'verified_at':'2026-10-14T00:00:00Z','verifier_version':VERSION,'verification_input_digest':canonical({'run_id':'r1','project_id':'linux-vm-01','model_run_id':self.r['model_run_id'],'model_artifact_sha256':digest(self.model)}),'checks':{'ok':True},'verified':True}
  blob=json.dumps(obj).encode(); fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o444)
  with os.fdopen(fd,'wb') as f:f.write(blob)
  self.r['current_verification']={'artifact':str(p),'model_run_id':self.r['model_run_id'],'verified':True,'digest':hashlib.sha256(blob).hexdigest()}
 def test_new_model_invalidates_old_verification(self):
  self.assertTrue(current(self.r)); self.r['model_run_id']='m2'; self.assertFalse(current(self.r))
 def test_immutable_path_cannot_be_recreated(self):
  with self.assertRaises(FileExistsError):os.open(self.r['current_verification']['artifact'],os.O_WRONLY|os.O_CREAT|os.O_EXCL)
 def test_review_v1_rejected_after_v2(self):
  child={'run_id':'review1','parent_artifact':str(self.model),'parent_verification':dict(self.r['current_verification'])}
  self.assertTrue(review_current(self.r,child)); self.make_verification('v2'); self.assertFalse(review_current(self.r,child))
 def test_valid_chain_reaches_arbiter_gate(self):
  child={'run_id':'review1','parent_artifact':str(self.model),'parent_verification':dict(self.r['current_verification'])}
  self.assertTrue(current(self.r) and review_current(self.r,child))
 def test_mutated_model_invalidates(self):
  self.model.write_text('B'); self.assertFalse(current(self.r))
 def test_mutated_verification_invalidates(self):
  Path(self.r['current_verification']['artifact']).write_text('{}'); self.assertFalse(current(self.r))
if __name__=='__main__':unittest.main()
