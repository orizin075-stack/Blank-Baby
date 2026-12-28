"""python3 raws.py <city> <out.raw>: a city as metro.City.raw writes it, for Try.java (the far view tried alone)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import metro
m = __import__(sys.argv[1]); c = m.build(); c = c[0] if isinstance(c, tuple) else c; c.raw(sys.argv[2], metro.table()); print(sys.argv[1], len(c.places))
