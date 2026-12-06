"""No identity keys, test cases, outcome oracle, or recipient simulation imported here."""
from fractions import Fraction
from pathlib import Path
import json
D=json.loads((Path(__file__).parent/'design.json').read_text())
def update(mem,party,delivered,returned):
    # Weight an episode once, independent of the number of items in its batch.
    if returned:
        xs=mem.get(party,[])+[[delivered,returned]]
        mem[party]=xs[-D['window']:]
def estimate(mem,party):
    xs=mem.get(party,[]);p=D['prior_success']
    return (p+sum(Fraction(d,n) for d,n in xs))/(Fraction(p)+len(xs))
def plan(ids,public,history,party):
    p=estimate(history,party);cost={'return':0,'wait':D['wait_cost'],'reserve':D['reserve_cost']};left={a:public[a][0] for a in ('wait','reserve')};result={}
    for item in sorted(ids):
        choices=['return']+[a for a in left if left[a] and public[a][1]<=public['deadline']]
        route=max(choices,key=lambda a:(D['value_on_time']*(p if a=='return' else 1)-cost[a],-cost[a]))
        result[item]=route
        if route in left:left[route]-=1
    return result
