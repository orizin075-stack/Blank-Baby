"""r23: the English forms of a division with a remainder (forms_division_en) and of a difference, a ratio, what each
one holds, a total of one thing and groups of so many (forms_relations_en). The texts are written here, none of them
from a problem set: each says what the forms answer, or that the problem is held back (None). Every answer comes from
a reading the checker passed."""
import sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from tukuyo_g4 import api,forms_division_en as D,forms_relations_en as R

CASES=[
 ('Tom has 20 apples and gives 5 to each of his friends equally. How many apples are left?',None),
 ('If 4 friends share 22 stickers equally, how many stickers are left?','2'),
 ('Divide 40 pens into 8 equal groups. How many pens are left?','0'),
 ('There are 10 shapes. How many will you have left over after making the groups of 5?',None),
 ('She reads 20 pages a day. The book has 100 pages. How many pages will she read on the last day?',None),
 ('She reads 20 pages a day. The book has 110 pages. How many pages will she read on the last day?','10'),
 ('A crate can hold 12 bottles. If Sam has 100 bottles, how many bottles are in the crate that is not full?','4'),
 ('A crate can hold 12 bottles. If Sam has 96 bottles, how many bottles are in the crate that is not full?',None),
 ("Ann has 12 marbles. Ben has 5 marbles. What's the difference between the marbles of Ann and Ben?",'7'),
 ("Ann ran 12 miles. Ben has 5 dogs. What's the difference between them?",None),
 ('The ratio of boys to girls is 3:2. There are 12 girls. How many boys are there?','18'),
 ('The ratio of boys to girls is 3:2. There are 12 boys. How many children are there in all?','20'),
 ('The ratio of red to blue is 3:2. There are 12 marbles. How many red are there?',None),
 ('Each box holds 6 eggs. He has 40 eggs. How many boxes can he fill?','6'),
 ('Each box holds 6 eggs. He has 40 eggs. How many boxes does he need?','7'),
 ('Each box holds 6 eggs. He has 40 eggs. How many boxes did he fill?','6'),
 ('Tom has 5 apples and Ann has 3 apples. How many apples do they have together?','8'),
 ('Tom has 5 apples. Ann has 3 more apples than Tom. How many apples do they have together?','13'),
 ('There are 5 red apples and 3 green apples in a basket of 10 apples. How many apples are there in total?',None),
 ('Tom had 5 apples and gave 3 apples to Ann. How many apples does Tom have in total?','2'),
 ('She bought 4 bags with 6 apples in each bag. How many apples did she buy in all?','24'),
 ('Each bag has 6 apples. She has 18 apples. How many bags are there?','3'),
]


@pytest.mark.parametrize('text,want',CASES)
def test_answers_or_holds(text,want):
    assert api.solve(text,llm='off').get('answer')==want


@pytest.mark.parametrize('text,form,want',[
 ('Divide 39 marbles into 7 equal groups. How many marbles are left?','share_left','4'),
 ('A van can carry 9 boxes. If there are 58 boxes, how many boxes are in the van that is not full?','not_full','4'),
 ('Mia packs 25 cups a day. She has to pack 160 cups. How many cups will she pack on the last day?','last_day','10'),
 ('The capacity of a jar is 15 ounces. If Leo has 200 ounces of honey, how many jars are needed to hold all the honey?','containers','14'),
 ("A tank had sixty liters. If 25 liters leaked, what's the difference between the liters before and after?",'difference','35'),
 ('The ratio of cats to dogs was 4:3. If there were 20 cats, how many cats and dogs were there in total?','ratio','35'),
 ('If each crate holds 8 melons, how many crates will she need for 50 melons?','each_holds','7'),
 ('A shop sold 14 small cakes and 9 big cakes. How many cakes did it sell in all?','same_total','23'),
 ('He has 6 shelves with 12 books on each shelf. How many books does he have in all?','each_times','72'),
])
def test_each_form_reads_its_own_form(text,form,want):
    # the form itself, whichever reader comes first in the whole solve; and the whole solve answers the same
    r=(D if form in ('share_left','not_full','last_day','containers') else R).read(text)
    assert r and r['spec']['reader'].endswith(':'+form)
    e=api.evaluate(r['spec'],'own');assert e['ok'] and e['value']==want,(e.get('value'),e.get('reason'))
    assert api.solve(text,llm='off')['answer']==want


@pytest.mark.parametrize('text',[
 'Divide 39 marbles into 7 equal groups and give 2 to Ann. How many marbles are left?',          # a third number
 'Divide 39 marbles into 7 groups. How many marbles are left?',                                    # equal is not said
 'Divide 39 marbles into 7 equal groups. How many marbles are in each group?',                     # not the remainder
 'Divide 39 marbles and 7 beads into equal groups. How many marbles are left?',                    # which is shared
])
def test_the_division_forms_hold_what_they_do_not_read(text):
    assert D.read(text) is None


def test_a_time_said_with_one_is_set_aside_not_counted():
    r=api.solve('One day, Kim baked 4 trays with 9 rolls on each tray. How many rolls did she bake in all?',llm='off')
    assert r['answer']=='36'
    sp=r['readings'][0]['spec'];assert any(u['raw']=='One' for u in sp['unused'])
