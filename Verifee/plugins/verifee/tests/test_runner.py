import importlib.util, pathlib, tempfile, unittest, unittest.mock as m, types, json, sys
P=pathlib.Path
spec=importlib.util.spec_from_file_location('runner',P(__file__).parents[1]/'scripts/verifee.py'); v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.d=P(self.tmp.name); self.proj=self.d/'proj'; self.proj.mkdir(); (self.proj/'lean-toolchain').write_text('test'); (self.proj/'lakefile.toml').write_text('name="test"'); self.src=self.d/'paper.md'; self.src.write_text('lemma'); self.out=self.d/'output'; self.patch=m.patch.object(v,'HOME',self.d/'cache'); self.patch.start()
 def tearDown(self): self.patch.stop(); self.tmp.cleanup()
 def init(self): return v.init(types.SimpleNamespace(source=self.src,output=self.out,project=self.proj,mode='full'))
 def test_quick_no_process_and_cache(self):
  with m.patch.object(v,'run',side_effect=AssertionError):
   self.assertFalse(v.environment(self.proj)['cache_hit']); self.assertTrue(v.environment(self.proj)['cache_hit'])
 def test_source_lock(self):
  self.init(); self.src.write_text('changed'); self.assertRaises(ValueError,self.init)
 def test_path_escape(self): self.assertRaises(ValueError,v.within,self.d,'../outside')
 def test_nonempty(self):
  self.out.mkdir(); (self.out/'keep').write_text('x'); self.assertRaises(ValueError,self.init)
 def test_audit(self):
  self.init(); (self.out/'lean/F.lean').write_text('theorem foo : True := by trivial'); a=types.SimpleNamespace(output=self.out,file='F.lean',names=['foo'],timeout=1)
  for msg,expected in [("'foo' does not depend on any axioms",True),("'foo' depends on axioms: [sorryAx]",False),('unparseable',False)]:
   with m.patch.object(v,'run',return_value={'output':msg,'exit_code':0,'timeout':False,'seconds':0}): self.assertEqual(v.audit(a)['kernel_audit_pass'],expected)
 def test_timeout(self):
  result=v.run([sys.executable,'-c','import time; time.sleep(5)'],self.d,0.05); self.assertTrue(result['timeout'])
 def test_report(self):
  self.init(); v.report(types.SimpleNamespace(output=self.out)); self.assertTrue((self.out/'reports/REPORT.md').exists())
if __name__=='__main__': unittest.main()
