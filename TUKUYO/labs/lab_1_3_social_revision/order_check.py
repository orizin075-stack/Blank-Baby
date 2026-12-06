"""Exact enumeration of distinguishable input orders via subset counting, independent of the action implementation."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from math import factorial
def orders(cases):
    terms=[]
    for i,(_,k,u,n) in enumerate(cases):
        surplus=max(0,n-(k-u));due=1+i%3;wait=(i+1)%3 if 1+i%2<=due else 0;extra=(2*i+1)%4
        terms.append((surplus,wait,extra))
    def step(i,successes):
        n,w,a=terms[i];p=Fraction(2+successes,6)
        # Returning wins ties. Wait or transfer only when its certain gain exceeds the expected return gain.
        wait=min(n,w) if 6*p<5 else 0
        move=min(a,n-wait) if 6*p<4 else 0
        return wait+2*move,min(4,successes+int(n>wait+move))
    @lru_cache(maxsize=None)
    def solve(mask,s):
        if mask==(1<<len(terms))-1:return {(0,s):1}
        tally=Counter()
        for i in range(len(terms)):
            if mask>>i&1:continue
            cost,t=step(i,s)
            for (future,final),ways in solve(mask|1<<i,t).items():tally[cost+future,final]+=ways
        return dict(tally)
    dist=solve(0,0);hist=Counter();terminal=Counter()
    for (cost,s),n in dist.items():hist[cost]+=n;terminal[s]+=n
    count=sum(hist.values())
    if count!=factorial(len(cases)):raise ValueError('ORDER_COUNT')
    sequential=idx=0
    for i in range(len(terms)):
        cost,idx=step(i,idx);sequential+=cost
    return dict(orders=count,cost_min=min(hist),cost_max=max(hist),mean_cost=str(Fraction(sum(x*n for x,n in hist.items()),count)),cost_distribution=dict(sorted(hist.items())),terminal_success_observations=dict(terminal),sequential=sequential)
