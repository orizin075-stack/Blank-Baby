"""Finite arithmetic check with exhaustive direct-vs-bypass contingent strategies."""
from fractions import Fraction as F
from choice import plan
import json
def run():
    count=positive=zero=negative=0
    for clear in range(9):
        for bad in range(9):
            past=[{'inspected':'K','diagnostic_bad':False}]*clear+[{'inspected':'K','diagnostic_bad':True}]*bad
            for fee in range(13):
                p,g=plan(past,{'K':('option',fee)},False)
                mass=[clear+1,bad+1];total=sum(mass)
                # Rows = hidden outcomes, columns = direct then bypass.
                losses=[[0,12],[40,12]]
                blind=min(sum(mass[s]*losses[s][a] for s in (0,1)) for a in (0,1))
                informed=min(sum(mass[s]*losses[s][actions[s]] for s in (0,1)) for actions in [(0,0),(0,1),(1,0),(1,1)])
                expected=F(blind-informed,total)-fee
                assert p['K']==F(bad+1,total) and g['K']==expected
                _,masked=plan(past,{'K':('option',fee)},True);assert masked['K']==6-fee
                count+=1;positive+=expected>0;zero+=expected==0;negative+=expected<0
    return dict(cases=count,positive=positive,zero=zero,negative=negative)
if __name__=='__main__':print(json.dumps(run()))
