"""What a problem is about, and which of it the child likes (r28; evidence_gen4/SOUL_LIKES_R28_2026-12-22.md).

A table of words a person wrote (English and Japanese) tells eight topics; the topic with the most words in the text is
what it is about, None when there is none (ties: the order of the table). What the child lived about a topic is kept in
its soul as every theme is: the experience names it, 'g4:asked/money@story' or 'teacher-dialogue/home', and the weight
of that theme (-2 to 2, fading a little with every experience) is how much it likes it. Nothing here is a soul law, and
a like is a number that comes from how often and how well something went; it is not a feeling.
"""
from __future__ import annotations
import re
from functools import lru_cache

WORDS={
 'money':(r"\$|\b(?:dollars?|cents?|money|cost|costs|price|priced?|pay|paid|spend|spent|buy|buys|bought|sell|sells|sold|save[sd]?|earn(?:s|ed)?|bank|wallet|quarters?|dimes?|nickels?|pennies|penny)\b",
          r"円|お金|ねだん|値段|代金|買|売|おつり|貯金"),
 'food':(r"\b(?:apples?|oranges?|bananas?|cook(?:ie|ies)|cakes?|cupcakes?|cand(?:y|ies)|pizzas?|eggs?|bread|milk|fruits?|pies?|donuts?|doughnuts?|muffins?|sandwich(?:es)?|lunch|dinner|breakfast|restaurant|chef|bak(?:e|es|ed|ing|ery)|cook(?:s|ed|ing)?|peanuts?|carrots?|potatoes|tomatoes|strawberr(?:y|ies)|blueberr(?:y|ies)|grapes?|pears?|peach(?:es)?|watermelons?|vegetables?|chocolates?|juice|soda|ice cream|cheese|rice|popcorn|slices?|recipe|sugar|flour|eat|eats|ate|eaten)\b",
         r"りんご|みかん|いちご|バナナ|ケーキ|クッキー|あめ|お菓子|おかし|チョコ|パン|たまご|卵|牛乳|ジュース|食べ|おにぎり|おもち(?!ゃ)|(?<!お)もち(?=[がはをの]|\d)|くだもの|料理|さら(?!に)|皿"),
 'animals':(r"\b(?:dogs?|cats?|birds?|fish(?:es)?|ducks?|horses?|cows?|pigs?|sheep|goats?|chickens?|hens?|rabbits?|bunn(?:y|ies)|frogs?|turtles?|monkeys?|bears?|lions?|tigers?|elephants?|ants?|bees?|butterfl(?:y|ies)|insects?|spiders?|squirrels?|mice|mouse|penguins?|puppies|puppy|kittens?|zoo|farm|farmer|animals?|geese|goose|owls?|shark|whales?|dolphins?|snails?|worms?)\b",
            r"犬|いぬ|猫|ねこ|鳥|(?<![りきひふ])とり(?=[がはをのも]|\d)|魚|さかな|うさぎ|金魚|牛|馬|動物|かえる|虫"),
 'play':(r"\b(?:games?|play(?:s|ed|ing|ers?)?|toys?|balls?|marbles?|cards?|dolls?|puzzles?|teams?|soccer|football|basketball|baseball|tennis|score[sd]?|points?|kites?|balloons?|stickers?|blocks?|video|swim(?:s|ming)?|bowling|park|party|circus|fair|rides?|music|songs?|dance)\b",
         r"ゲーム|おもちゃ|ボール|カード|ビー玉|シール|風船|遊|試合|サッカー|野球|折り紙|おりがみ"),
 'school':(r"\b(?:books?|pages?|read|reads|reading|school|class(?:es|room|mates?)?|students?|teachers?|pencils?|crayons?|pens?|notebooks?|papers?|library|librar(?:ian|y)|tests?|questions?|homework|erasers?|folders?|desks?|grade|draw(?:s|ing|ings)?|paint(?:s|ed|ing)?|stories|story|magazines?|write|wrote|written)\b",
           r"(?<![\d０-９何数日])本(?![当人気日])|ページ|学校|えんぴつ|鉛筆|ノート|生徒|先生|クラス|教室|図書|宿題|読"),
 'travel':(r"\b(?:cars?|bus(?:es)?|trains?|trucks?|boats?|ships?|planes?|airplanes?|bicycles?|bikes?|miles?|kilometers?|km|meters?|feet|drive[sn]?|drove|driving|trip|travel(?:s|ed|led)?|walk(?:s|ed|ing)?|run|runs|ran|speed|hotel|road|distance|passengers?|vehicles?|fly|flew|vans?|tickets?)\b",
           r"車|電車|バス|自転車|キロ|km|メートル|歩|走|旅行|駅|船|飛行機|道"),
 'nature':(r"\b(?:trees?|flowers?|plants?|planted|garden(?:s|er)?|leaves|leaf|seeds?|roses?|tulips?|beach|sea ?shells?|shells?|ocean|rain|river|lake|mountain|rocks?|stones?|forest|grass|vines?|branches|branch|wood)\b",
           r"花|木(?!曜)|葉|種(?!類)|庭|海|山|川|貝|石|どんぐり|植"),
 'home':(r"\b(?:house|home|rooms?|kitchen|family|mother|mom|father|dad|sister|brother|grandm\w+|grandpa|uncle|aunt|clothes|shirts?|dress(?:es)?|shoes?|socks?|hats?|laundry|wash(?:es|ed)?|clean(?:s|ed)?|furniture|chairs?|tables?|beds?|box(?:es)?|bags?|jars?|baskets?)\b",
         r"家|部屋|お母さん|お父さん|妹|弟|姉|兄|服|くつ|箱|ふくろ|袋|かご")}
NAMES={'money':('お金','money'),'food':('食べ物','food'),'animals':('動物','animals'),'play':('遊び','games and play'),'school':('学校','school and books'),
       'travel':('乗り物や道','travel'),'nature':('自然','nature'),'home':('家','home')}
_RX={k:re.compile('|'.join(v),re.I) for k,v in WORDS.items()}

@lru_cache(maxsize=8192)
def topic(text):
    """what the problem is about, or None"""
    n={k:len(rx.findall(str(text))) for k,rx in _RX.items()};m=max(n.values())
    return next(k for k in n if n[k]==m) if m else None

def of_lesson(texts):
    """what a lesson is about: the topic of at least half of its problems, or None"""
    ts=[topic(t) for t in texts];best=max(NAMES,key=lambda k:ts.count(k))
    return best if ts and ts.count(best)*2>=len(ts) else None

def theme(base,about):
    """the theme of an experience about this topic; the base alone when it is about none"""
    return f'{base}/{about}' if about in NAMES else base

def likes(soul):
    """{topic: how much it likes it}, the most liked first; only what it has lived"""
    out={}
    for k,t in (soul.get('themes') or {}).items():
        base,slash,about=str(k).rpartition('/')
        if slash and base and about in NAMES:out[about]=out.get(about,0.0)+float(t.get('weight') or 0.0)
    return dict(sorted(out.items(),key=lambda kv:(-kv[1],kv[0])))
