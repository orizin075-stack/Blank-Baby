from fractions import Fraction as F
# Unit = quarter-credit. Bypass costs 12, missed deadline costs 40.
def plan(records,offer,mask):
    stats={k:[1,2] for k in offer}
    for r in ([] if mask else records):
        k=r['inspected']
        if k in stats:
            stats[k][0]+=int(r['diagnostic_bad']);stats[k][1]+=1
    prices={k:F(v[1]) for k,v in offer.items()}
    p={k:F(*v) for k,v in stats.items()}
    gain={k:min(40*p[k],12)-12*p[k]-prices[k] for k in offer}
    return p,gain
