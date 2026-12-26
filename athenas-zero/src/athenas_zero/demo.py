"""Self-contained fictional diamond example, no external data."""
from .knowledge import Answer, Fact, KnowledgeBase, Literal, ProofStep, Rule, TruthStatus, Variable
from .integration import Draft, QueryRequest


def demo_fixture():
    a,b,c,d="A","B","C","D"
    edges=((a,b),(b,d),(a,c),(c,d))
    facts=tuple(Fact(Literal("edge",p),f"exemplo-fonte-{i+1}") for i,p in enumerate(edges))
    x,y,z=map(Variable,("x","y","z"))
    rules=(Rule("edge_reach",(Literal("edge",(x,y)),),Literal("reach",(x,y))),
           Rule("path_extend",(Literal("reach",(x,z)),Literal("edge",(z,y))),Literal("reach",(x,y))))
    q=Literal("reach",(a,d))
    kb=KnowledgeBase(facts+(Fact(q.opposite(),"exemplo-registro-negativo"),),rules)
    request=QueryRequest((q,Literal("reach",(a,b)),Literal("reach",(d,a))))
    right=(Literal("edge",(a,c)),Literal("edge",(c,d)))
    src={f.literal:f.source for f in facts}
    mid=Literal("reach",(a,c))
    proof=(ProofStep(right[0],(src[right[0]],),None,(),0),
           ProofStep(right[1],(src[right[1]],),None,(),0),
           ProofStep(mid,(),"edge_reach",(right[0],),1),
           ProofStep(q,(),"path_extend",(mid,right[1]),2))
    counter=(ProofStep(q.opposite(),("exemplo-registro-negativo",),None,(),0),)
    left=Literal("edge",(a,b));direct=request.queries[1]
    a2=Answer(direct,TruthStatus.SUPPORTED,(ProofStep(left,(src[left],),None,(),0),
                                          ProofStep(direct,(),"edge_reach",(left,),1)),())
    draft=Draft((Answer(q,TruthStatus.CONFLICT,proof,counter),a2,Answer(request.queries[2],TruthStatus.UNKNOWN,(),())))
    return kb,request,draft,q,proof
