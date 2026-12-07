"""Two kinds of one thing, counted together: 'A library has 45 picture books and 38 storybooks. How many books are there
altogether?' Both kinds end with the name asked for (picture books, storybooks -> books). Written for the experiment by
the developer."""
import re
FORM=re.compile(r"^(?P<who>[A-Z][\w' ]*?) (?:has|have|had) (?P<a>\d+) (?P<k1>[a-z][a-z ]*?) and (?P<b>\d+) (?P<k2>[a-z][a-z ]*?)\. "
                r"How many (?P<thing>[a-z]+) (?:are there|does (?:it|he|she|the [a-z]+) have|do they have) (?:altogether|in all|in total)\?$")

def read(text):
    m=FORM.match(text.strip())
    if not m:return None
    thing=m.group('thing');k1=m.group('k1').strip();k2=m.group('k2').strip()
    if not thing.endswith('s') or k1==k2 or not (k1.endswith(thing) and k2.endswith(thing)):return None
    unit=thing[:-1];a=int(m.group('a'));b=int(m.group('b'))
    q=lambda name:{'name':name,'unit':unit,'integer':True,'signed':False,'about':''}
    return {'schema':'tukuyo.g4.fpl/1','lang':'en','text':text,'quantities':[q('first'),q('second'),q('total')],
            'facts':[{'eq':'first = %d'%a,'span':m.group('a')+' '+k1},{'eq':'second = %d'%b,'span':m.group('b')+' '+k2},
                     {'eq':'total = first + second','span':'How many '+thing}],
            'ask':'total','answer_unit':unit,'unused':[]}
