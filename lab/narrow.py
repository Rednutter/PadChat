"""Post-hoc narrower alternative. Requires a second in-game cue for ambiguous words."""
import re
from candidate import correct
def narrow(text,profile,route='chat'):
    if profile=='Trade' and not re.search(r'\b(stack|stacks|gold|auction|herbs|ore|potions?|alchemy)\b',text,re.I):
        return text
    if profile=='Dungeon' and re.search(r'\bads\b',text,re.I) and not re.search(r'\b(boss|tank|pulling|healer|raid|aggro|mob|mobs)\b',text,re.I):
        return text
    if profile=='Dungeon' and re.search(r'\bcool downs?\b',text,re.I) and not re.search(r'\b(on|your|my|our|their) cool downs?\b',text,re.I):
        return text
    return correct(text,profile,route)
if __name__=='__main__':
    from guards import examples
    from score import get,errors,summarize
    import csv
    assert all(narrow(t,p)==t for p,t in examples)
    with open('narrow.csv','w',encoding='utf8',newline='') as file:
        wr=csv.writer(file)
        wr.writerow(['split','i','condition','reference','heard','narrow','before','after'])
        for split in ['dev','holdout','commands','australia']:
            rows=get(split)
            for r in rows:
                y=narrow(r['hyp'],r['profile'])
                r['newerr']=errors(r['ref'],y)
                wr.writerow([split,r['i'],r['condition'],r['ref'],r['hyp'],y,r['err'],r['newerr']])
            summarize(split,[r for r in rows if r['n']])
