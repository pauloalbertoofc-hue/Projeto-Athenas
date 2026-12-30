"""E-041: new worlds, separately stored simulator and blind references."""
import json
import random
import sys
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'induction_v1'))
from build_corpus import matrix,FAMILIES

SEEDS={'calibration':4222221,'test':5518943}


def main():
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        cases=[];outcomes=[];references=[]
        for family in FAMILIES:
            for i in range(16):
                c,_,d,_,truth=matrix(family,rng)
                extra=rng.sample(sorted(p['id'] for p in c['points'] if p['role']=='reserved'),4)
                for p in c['points']:
                    if p['id'] in extra:p['role']='validation'
                cp=_digest(c);d['contract_sha256']=cp
                available=sorted(p['id'] for p in c['points'] if p['role']=='validation')
                costs={p:rng.randint(1,5) for p in available}
                cid=f'{split}_{family}_{i:02d}'
                cases.append({'id':cid,'family':family,'contract':c,'contract_sha256':cp,
                              'discovery':d,'discovery_sha256':_digest(d),'budget':6,'costs':costs})
                outcomes.append({'id':cid,'outcomes':{p:truth[p] for p in available}})
                references.append({'id':cid,'truth':truth,'representable':family not in ('lookup_patch','outside_grammar')})
        for name,rows in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (HERE/f'{name}_{split}.json').write_text(json.dumps({'schema':1,'experiment':'E-041','split':split,'seed':seed,name:rows},separators=(',',':'))+'\n')
        print(split,len(cases))

if __name__=='__main__':main()
