"""After-edit spot checks; not used for tuning. No external LLM."""
from tukuyo_g4 import api
import json
rows=[
("Mabel had 42 stickers yesterday. She lost 6 stickers today. How many stickers does Mabel have now?",36),
("Yesterday, Ren had 27 plums. Today he ate 8 plums. How many plums did Ren have yesterday?",27),
("Yesterday, Mel had 33 cherries. Today she sold 17 cherries. How many cherries does she have today?",16),
("Kira has 17 flowers today. She has 5 fewer flowers than yesterday. How many flowers did Kira have yesterday?",22),
("Nolan has 23 books now. He had 54 books yesterday. How many books does he have now?",23),
("Yesterday Val had 9 badges. Today Val has 13 badges. How many badges did Val have yesterday?",9),
("Nia has 23 cards. She bought 5 cards yesterday. How many cards does Nia have now?",23),
("Jules had 22 pens yesterday. He used 10 pens today. How many pens does he have left?",12),
("Eli had 19 gems yesterday. He lost 2 gems today. How many gems does she have left?",None),
("Tori had 23 oranges yesterday. She ate 5 oranges today. How many oranges does Remy have now?",None),
("Kai has 4 cards. He has 8 more cards than yesterday. How many cards did Kai have yesterday?",None),
("Maya had 10 rubies yesterday. How many rubies does she have today?",None),
("Noel has 19 books. He received 4 books. How many books does she have now?",None),
("Zara had some tokens yesterday. She bought 18 tokens today. How many tokens does she have now?",None),
("Gina had 12 stickers yesterday. She sold 7 stickers today. How many tickets does she have now?",None),
("Pia has 8 pens. Luca has 5 pens. How many pens does he have?",None),
("Yesterday, Rowan had 15 badges. Today Rowan sold 2 badges and received 1 badge. How many badges does Rowan have now?",14),
("Jo had 60 postcards yesterday. This morning Jo bought 7 postcards. How many postcards does Jo have now?",67),
("Yesterday, Sol had 41 rubies. Today Sol used 9 rubies. How many rubies does Sol have now?",32),
("Evie has 90 stones today, which is 15 more than yesterday. How many stones did Evie have yesterday?",75),
("Nico had 31 stamps on Friday. On Saturday he used 6 stamps. How many stamps did Nico have on Friday?",31),
("There were 8 pens yesterday. Today there are 13 pens. How many pens are there today?",13),
("Mira now owns 10 dolls. She owns 4 more dolls than yesterday. How many dolls did Mira own yesterday?",6),
("Omar had 40 seeds yesterday. He lost 6 seeds today and then bought 5 seeds. How many seeds does Omar have now?",39)]
for text,gold in rows:
    r=api.solve(text,llm='off',learn=False)
    print(json.dumps(dict(text=text,gold=gold,actual=r['value'],reason=r.get('reason'))))
