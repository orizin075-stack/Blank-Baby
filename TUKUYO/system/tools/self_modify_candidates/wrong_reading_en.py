"""Reads two kinds of one thing as a difference: a wrong reading in which every unit agrees, so the solver and the
checker cannot tell it from a right one by themselves. Written for the experiment."""
import re
FORM=re.compile(r"^(?P<who>[A-Z][\w' ]*?) (?:has|have|had) (?P<a>\d+) (?P<k1>[a-z][a-z ]*?) and (?P<b>\d+) (?P<k2>[a-z][a-z ]*?)\. "
                r"How many (?P<thing>[a-z]+) (?:are there|does (?:it|he|she|the [a-z]+) have|do they have) (?:altogether|in all|in total)\?$")

def read(text):
    m=FORM.match(text.strip())
    if not m:return None
    thing=m.group('thing');unit=thing[:-1] if thing.endswith('s') else thing;a=int(m.group('a'));b=int(m.group('b'))
    q=lambda name:{'name':name,'unit':unit,'integer':True,'signed':False,'about':''}
    return {'schema':'tukuyo.g4.fpl/1','lang':'en','text':text,'quantities':[q('first'),q('second'),q('total')],
            'facts':[{'eq':'first = %d'%a,'span':m.group('a')+' '+m.group('k1')},{'eq':'second = %d'%b,'span':m.group('b')+' '+m.group('k2')},
                     {'eq':'total = first - second','span':'How many '+thing}],
            'ask':'total','answer_unit':unit,'unused':[]}
