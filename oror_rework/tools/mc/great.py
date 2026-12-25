"""great.py: the great castles (growth/<country>/castle.nbt; realm/Plan, Realm.grand), one module to a country."""
import importlib, os
HERE = os.path.dirname(os.path.abspath(__file__)); ALL = {}
for m in ('kara', 'wa', 'heian', 'snow', 'west', 'jungle', 'dark', 'sand', 'terra', 'ash', 'ice'):
    if os.path.exists(os.path.join(HERE, 'palace_%s.py' % m)): ALL.update(importlib.import_module('palace_' + m).CASTLES)
