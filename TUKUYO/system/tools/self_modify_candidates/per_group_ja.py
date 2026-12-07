"""1 つあたり × いくつ：「1クラス28人のクラスが4クラスあります。全部で何人ですか。」 Written for the experiment by the
developer."""
import re
FORM=re.compile(r"^1(?P<g>[^\d。、]{1,4}?)(?P<n>\d+)(?P<u>[^\d。、の]{1,3})の(?P=g)が(?P<m>\d+)(?P=g)あります。(?:全部で|みんなで|あわせて)何(?P=u)ですか。$")

def read(text):
    m=FORM.match(text.strip())
    if not m:return None
    g=m.group('g');u=m.group('u');n=int(m.group('n'));k=int(m.group('m'))
    return {'schema':'tukuyo.g4.fpl/1','lang':'ja','text':text,
            'quantities':[{'name':'per','unit':u+'/'+g,'integer':False,'signed':False,'about':''},
                          {'name':'periods','unit':g,'integer':False,'signed':False,'about':''},
                          {'name':'total','unit':u,'integer':False,'signed':False,'about':''}],
            'facts':[{'eq':'per = %d'%n,'span':'1'+g+m.group('n')+u},{'eq':'periods = %d'%k,'span':m.group('m')+g},
                     {'eq':'total = per * periods','span':'何'+u}],
            'ask':'total','answer_unit':u,'unused':[{'raw':'1','why':'1つあたりを言う1'}]}
