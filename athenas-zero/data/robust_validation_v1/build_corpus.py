"""E-042 worlds: external patterns declared before choosing the external world."""
import json
import random
import sys
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'induction_v1'))
from build_corpus import matrix

SEEDS={'calibration':6337941,'test':7521967}
FAMILIES=('known_base','linear','interaction','two_terms','declared_outside','unmodeled_outside')


def main():
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        cases=[];outcomes=[];references=[]
        for family in FAMILIES:
            for i in range(16):
                generator_family={'declared_outside':'known_base','unmodeled_outside':'outside_grammar'}.get(family,family)
                c,_,d,_,truth=matrix(generator_family,rng)
                extra=rng.sample(sorted(p['id'] for p in c['points'] if p['role']=='reserved'),4)
                for p in c['points']:
                    if p['id'] in extra:p['role']='validation'
                validation=sorted(p['id'] for p in c['points'] if p['role']=='validation')
                discovery=sorted(p['id'] for p in c['points'] if p['role']=='discovery')
                # Construct external possibilities using only contract bases/domain, not truth.
                pattern_tables=[]
                for j in range(3):
                    table=dict(rng.choice(c['bases'])['predictions'])
                    p=rng.choice(sorted(table));table[p]^=1
                    pattern_tables.append(table)
                patterns=[{'id':f'ext{j}','predictions':{p:t[p] for p in validation}} for j,t in enumerate(pattern_tables)]
                patterns[2]['predictions'][rng.choice(validation)]=None
                if family=='declared_outside':
                    truth=dict(rng.choice(pattern_tables))
                cp=_digest(c)
                d={'schema':1,'contract_sha256':cp,'observations':[{'point':p,'observed':truth[p]} for p in discovery]}
                costs={p:rng.randint(1,5) for p in validation}
                cid=f'{split}_{family}_{i:02d}'
                cases.append({'id':cid,'family':family,'contract':c,'contract_sha256':cp,'discovery':d,
                              'discovery_sha256':_digest(d),'budget':8,'costs':costs,'outside_patterns':patterns})
                outcomes.append({'id':cid,'outcomes':{p:truth[p] for p in validation}})
                references.append({'id':cid,'truth':truth,'representable':family in FAMILIES[:4]})
        for name,rows in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (HERE/f'{name}_{split}.json').write_text(json.dumps({'schema':1,'experiment':'E-042','split':split,'seed':seed,name:rows},separators=(',',':'))+'\n')
        print(split,len(cases))

if __name__=='__main__':main()
