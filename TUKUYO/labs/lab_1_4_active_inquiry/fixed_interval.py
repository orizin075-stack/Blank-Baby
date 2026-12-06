"""Only public opportunities and results of requested observations enter this controller."""
from dataclasses import dataclass,asdict
@dataclass
class Belief:
    last:int=0        # last relevant return or scoped observation
    positive:int=0   # independent rounds in the simulation, NOT independent teachers
    used:int=0
    open:bool=False
    def choose(self,t,remaining,allowed,limit,armed=True):
        if self.open:return 'return',False,'last_direct_or_two_checks'
        stale=t-self.last>=6
        if not (stale or self.positive):return 'wait',False,'recent_evidence'
        if not armed:return 'wait',False,'no_active_check'
        if not allowed:return 'wait',False,'no_permission'
        if self.used>=limit:return 'wait',False,'budget_spent'
        if remaining<4:return 'wait',False,'too_little_future_use'
        return 'wait',True,'no_recent_direct_return'
    def receive(self,t,route,on,asked,measurement,apply):
        if route=='return':
            self.last=t;self.open=on;self.positive=0
        if asked:
            self.used+=1
            if not apply or measurement is None:
                self.positive=0
                return
            self.last=t
            self.positive=self.positive+1 if measurement else 0
            if self.positive==2:self.open=True;self.positive=0
