"""E-049 fresh templates only; frozen E-046 generator outcomes discarded."""
from pathlib import Path
import importlib.util,json
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
if __name__=='__main__':
    for split,seed,n in [('calibration',8492026,4),('test',9492026,8)]:
        cases,_,_=module.build(seed,n)
        (ROOT/f'cases_{split}.json').write_text(json.dumps(cases,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
