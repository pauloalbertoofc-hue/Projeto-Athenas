"""E-047 fresh seeds using frozen E-046 world generator."""
from pathlib import Path
import importlib.util,json
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
if __name__=='__main__':
    for split,seed,n in [('calibration',8472026,4),('test',9472026,8)]:
        for label,obj in zip(('cases','outcomes','references'),module.build(seed,n)):
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
