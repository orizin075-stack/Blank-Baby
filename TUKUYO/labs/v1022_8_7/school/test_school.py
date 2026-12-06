import json, unittest, threading, http.server
from school import make,check,parse,fetch,SchoolError,Individual
class SchoolTests(unittest.TestCase):
 def setUp(self):
  self.lesson=make('ac'*12,['donation','arrival']);self.rows=self.answer()
 def answer(self):
  import re
  arr=[]
  for task in self.lesson['questions']:
   _,per,n,a=map(int,re.findall(r'\d+',task['question']))
   arr.append(dict(id=task['id'],answer=per*n+(a if '入荷' in task['question'] else -a)))
  return dict(lesson_id=self.lesson['lesson_id'],answers=arr)
 def test_valid(self):self.assertEqual(len(check(self.lesson,self.rows)),4)
 def test_wrong_or_partial_never_calls_learner(self):
  from unittest.mock import Mock
  for mutate in (lambda a:a['answers'].pop(),lambda a:a['answers'][0].update(answer=False),lambda a:a['answers'][0].update(answer=0),lambda a:a['answers'][1].update(id=a['answers'][0]['id']),lambda a:a.update(facts=['hello']),lambda a:a.update(lesson_id='another')):
   obj=Mock();bad=self.answer();mutate(bad)
   with self.assertRaises(SchoolError):Individual.apply(obj,self.lesson,[self.rows,bad])
   self.assertFalse(obj.mock_calls)
 def test_edited_prompt_refused(self):
  self.lesson['questions'][0]['question']='別の問題'
  with self.assertRaises(SchoolError):check(self.lesson,self.rows)
 def test_duplicate_field(self):
  with self.assertRaises(SchoolError):parse(b'{"answer":12,"answer":16}')
 def test_lan_http_refused(self):
  with self.assertRaises(SchoolError):fetch(self.lesson,'model','http://192.0.2.1:11434',1)
 def test_transport(self):
  with self.subTest('native wire protocol'):
   class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(s):
     req=json.loads(s.rfile.read(int(s.headers['Content-Length'])));self.assertEqual(s.path,'/api/chat');self.assertIs(req['stream'],False);self.assertEqual(req['format'],'json');p=json.loads(req['messages'][0]['content']);self.assertEqual(p,self.lesson)
     s.send_response(200);s.end_headers();s.wfile.write(json.dumps(dict(done=True,message=dict(role='assistant',content=json.dumps(self.rows)))).encode())
   with http.server.HTTPServer(('127.0.0.1',0),H) as serv:
    t=threading.Thread(target=serv.handle_request,daemon=True);t.start()
    self.assertEqual(fetch(self.lesson,'local-model',f'http://127.0.0.1:{serv.server_port}',3),self.rows);t.join()
if __name__=='__main__':unittest.main()
