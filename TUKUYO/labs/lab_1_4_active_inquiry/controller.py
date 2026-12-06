"""Only public opportunities and results of requested observations enter this controller."""
from dataclasses import dataclass,asdict
@dataclass
class Belief:
    last:int=0        # last relevant return or scoped observation
    positive:int=0   # independent rounds in the simulation, NOT independent teachers
    used:int=0
    open:bool=False
    pending_trial:bool=False
    paused:bool=False
    last_attempt:int=0
    def choose(self,t,remaining,allowed,limit,armed=True):
        if self.open:return 'return',False,'last_direct_or_two_checks'
        if self.paused:return 'wait',False,'no_usable_check_channel'
        if not self.positive and limit-self.used<2:return 'wait',False,'need_two_checks'
        gap=6 if not self.used else max(6,(t+remaining-5-self.last_attempt)//max(1,limit-self.used-1))
        stale=t-self.last>=6 and (not self.used or t-self.last_attempt>=gap)
        if not (stale or self.positive):return 'wait',False,'recent_evidence'
        if not armed:return 'wait',False,'no_active_check'
        if not allowed:return 'wait',False,'no_permission'
        if self.used>=limit:return 'wait',False,'budget_spent'
        if remaining<4:return 'wait',False,'too_little_future_use'
        return 'wait',True,'no_recent_direct_return'
    def receive(self,t,route,on,asked,measurement,apply):
        if route=='return':
            if self.pending_trial and not on:self.paused=True
            self.pending_trial=False
            self.last=t;self.open=on;self.positive=0
        if asked:
            self.used+=1;self.last_attempt=t
            if measurement is None:self.paused=True
            if not apply or measurement is None:
                self.positive=0
                return
            self.last=t
            self.positive=self.positive+1 if measurement else 0
            if self.positive==2:self.open=True;self.positive=0;self.pending_trial=True
