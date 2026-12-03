import copy
import json
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from rilium_cast.core import ROOT, ValidationError, validate_actor, validate_cast, analyze_script, prompt, reference_prompts, compare_identity, identity_lock, casting_book, validate_project
from rilium_cast.adapters import get_adapter, ImageRequest
from rilium_cast.web import make_server

class CastingTests(unittest.TestCase):
    def setUp(self):
        self.actors=json.loads((ROOT/'examples/actors.json').read_text(encoding='utf-8'))
        self.actor=copy.deepcopy(self.actors[0])
        self.script=(ROOT/'examples/script.txt').read_text(encoding='utf-8')

    def test_examples_and_duplicate_ids(self):
        self.assertEqual(len(validate_cast(self.actors)),2)
        with self.assertRaises(ValidationError): validate_cast([self.actor,self.actor])

    def test_schema_rejects_bad_profiles(self):
        for mutation in [lambda a:a.update(age=True),lambda a:a.update(age=17),lambda a:a.update(fictional=False),lambda a:a.update(id='../escape'),lambda a:a.update(name=' '),lambda a:a.update(extra='value'),lambda a:a['identity'].pop('hair'),lambda a:a.update(wardrobe=[])]:
            a=copy.deepcopy(self.actor);mutation(a)
            with self.assertRaises(ValidationError):validate_actor(a)

    def test_script_evidence_and_scenes(self):
        result=analyze_script(self.script)
        self.assertEqual([r['name'] for r in result['roles']],['林舟','乔月'])
        self.assertEqual(len(result['scenes']),2)
        self.assertEqual(result['roles'][0]['dialogue_count'],2)
        for role in result['roles']:
            self.assertEqual(role['scenes'],[1,2])
            for evidence in role['evidence']:
                self.assertEqual(self.script.splitlines()[evidence['line']-1].strip(),evidence['text'])

    def test_english_and_no_dialogue(self):
        result=analyze_script('INT. SHOP - NIGHT\nMIRA: Stay.\nEXT. ROAD - DAWN\nMIRA: Go.')
        self.assertEqual(result['roles'][0]['scenes'],[1,2])
        self.assertEqual(analyze_script('一个人安静地走过街道。')['roles'],[])
        with self.assertRaises(ValidationError): analyze_script(' ')

    def test_prompt_preserves_identity_and_wardrobe(self):
        result=prompt(self.actor,'雨夜','close-up','curious',1)
        for value in self.actor['identity'].values(): self.assertIn(value,result['positive'])
        self.assertIn(self.actor['wardrobe'][1],result['positive'])
        self.assertEqual(result['identity_lock'],identity_lock(self.actor))
        self.assertEqual(result['status'],'prompt_only')
        with self.assertRaises(ValidationError):prompt(self.actor,'room',wardrobe_index=-1)
        with self.assertRaises(ValidationError):prompt(self.actor,'')

    def test_identity_drift_and_copy(self):
        b=copy.deepcopy(self.actor)
        self.assertTrue(compare_identity(self.actor,b)['matches'])
        b['identity']['hair']='white long hair'
        result=compare_identity(self.actor,b)
        self.assertFalse(result['matches']);self.assertNotEqual(result['baseline_lock'],result['candidate_lock'])
        b=copy.deepcopy(self.actor);b['wardrobe'][0]='new costume'
        self.assertTrue(compare_identity(self.actor,b)['matches'])

    def test_reference_prompts_and_disabled_backend(self):
        self.assertEqual(len(reference_prompts(self.actor)),6)
        result=get_adapter().generate(ImageRequest('test'))
        self.assertEqual(result['image_paths'],[]);self.assertEqual(result['status'],'not_connected')
        with self.assertRaises(ValueError):get_adapter('unknown')

    def test_project_roundtrip_and_bad_import(self):
        project={'format':'rilium-cast-project','version':1,'name':'Test','script':self.script,'actors':self.actors,'baseline':copy.deepcopy(self.actors),'scene':'shop','shot':'close-up','emotion':'calm'}
        restored=json.loads(json.dumps(project))
        self.assertEqual(validate_project(restored),project)
        restored['actors'][0]['identity']['hair']='new hair'
        self.assertFalse(compare_identity(restored['baseline'][0],restored['actors'][0])['matches'])
        for key,value in [('version',True),('name',''),('script',None),('actors',[]),('baseline',[])]:
            broken=copy.deepcopy(project);broken[key]=value
            with self.assertRaises(ValidationError):validate_project(broken)
        broken=copy.deepcopy(project);broken['extra']='x'
        with self.assertRaises(ValidationError):validate_project(broken)

    def test_export_escapes_untrusted_text(self):
        self.actor['name']='<script>alert(1)</script>'
        book=casting_book([self.actor],self.script,title='<img src=x onerror=alert(1)>')
        self.assertNotIn('<script>',book);self.assertNotIn('<img src=x',book)
        self.assertIn('&lt;script&gt;',book);self.assertIn('No images generated',book)
        self.assertIn('林舟',book)

class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url='http://127.0.0.1:'+str(cls.server.server_port)
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,path,body=None,token=True):
        headers={'Content-Type':'application/json'}
        if token:headers['X-Rilium-Token']=self.server.token
        request=Request(self.url+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        return urlopen(request,timeout=5)
    def test_home_and_health(self):
        with self.request('/') as r:
            text=r.read().decode();self.assertIn(self.server.token,text);self.assertNotIn('__TOKEN__',text)
        with self.request('/health') as r:self.assertEqual(json.load(r)['status'],'ok')
    def test_api_workflow(self):
        with self.request('/api/examples') as r:example=json.load(r)
        for path,body in [('validate',{'actors':example['actors']}),('analyze',{'script':example['script']}),('prompt',{'actor':example['actors'][0],'scene':'rainy shop'}),('references',{'actor':example['actors'][0]}),('compare',{'baseline':example['actors'][0],'candidate':example['actors'][0]}),('image',{})]:
            with self.request('/api/'+path,body) as r:self.assertEqual(r.status,200);json.load(r)
        with self.request('/api/book',example) as r:self.assertIn('No images generated',r.read().decode())
    def test_rejects_invalid_and_unauthorized_requests(self):
        for path,body,token,code in [('/api/analyze',{'script':''},True,400),('/api/book',{'actors':[]},True,400),('/api/image',{},False,403),('/api/missing',{},True,404),('/api/analyze',[],True,400)]:
            with self.assertRaises(HTTPError) as caught:self.request(path,body,token)
            self.assertEqual(caught.exception.code,code)

if __name__=='__main__': unittest.main()
