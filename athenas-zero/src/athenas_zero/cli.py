"""Local command-line prototype. All inputs are explicit files; no network."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .certificate import verify_certificate
from .composition import PortugueseComposition, ReferenceContext, batch_to_object
from .semantic import SemanticMLP, propose
from .robust_semantic import SelectiveSemanticModel
from .semantic_critic import SemanticReview
from .temporal import TemporalContract
from .event_learning import LearnedEvents
from .factored_events import ConditionalEvents
from .modality import ModalEvents
from .scope_modality import ScopeEvents
from .structured_scope import StructuredProposer
from .completeness import CompletenessGuard
from .recovery import RecoveryProposer
from .factor_scope import FactorScopeProposer
from .constituent_scope import ConstituentProposer
from .functional_scope import FunctionalScopeProposer
from .contextual_function import ContextualFunctionProposer
from .provenance import propose as propose_provenance
from .formal_challenge import propose as propose_challenge
from .replay import propose as propose_replay
from .active_probe import plan as plan_probe
from .noisy_probe import plan as plan_noisy
from .grouped_probe import plan as plan_grouped
from .topology_probe import plan as plan_topology
from .audit_probe import plan as plan_audit
from .open_probe import plan as plan_open
from .induction import propose as propose_induction,validate as validate_induction
from .validation_design import plan as plan_validation_design
from .robust_validation import plan as plan_robust_validation
from .joint_induction import propose as propose_joint, plan as plan_joint
from .active_discovery import plan as plan_active_discovery, plan_validation as plan_active_discovery_validation
from .guarded_discovery import plan as plan_guarded_discovery, plan_validation as plan_guarded_discovery_validation
from .residual_abstention import assess as assess_residual_abstention
from .countermodel_planning import prepare as prepare_countermodel, plan_validation as plan_countermodel
from .structural_identifiability import assess as assess_identifiability
from .discriminating_design import propose as propose_discriminating_design
from .observability_requirements import assess as assess_observability_requirements
from .partial_property_certification import assess as assess_partial_properties
from .property_validation_planning import prepare as prepare_property_validation, plan as plan_property_validation
from .property_cost_planning import prepare as prepare_property_cost, plan as plan_property_cost
from .replication_audit import assess as assess_replication_audit
from .shared_bias_controls import prepare as prepare_shared_bias, assess as assess_shared_bias
from .reference_audit import prepare as prepare_reference_audit, assess as assess_reference_audit
from .dependency_audit import prepare as prepare_dependency_audit, assess as assess_dependency_audit
from .structural_robustness import prepare as prepare_structural_robustness, assess as assess_structural_robustness
from .failure_sensitivity import prepare as prepare_failure_sensitivity, assess as assess_failure_sensitivity
from .adversarial_design import prepare as prepare_adversarial_design, assess as assess_adversarial_design
from .adversarial_certification import prepare as prepare_adversarial_certification, assess as assess_adversarial_certification
from .provenance_integrity import prepare as prepare_provenance_integrity, assess as assess_provenance_integrity
from .context_scope import ContextProposer
from .implicit_scope import ImplicitProposer
from .operator_scope import OperatorGrammar, OperatorProposer, interpret_operator_state
from .demo import demo_fixture
from .integration import AthenasEngine, NeuralPhraseRanker, RunStatus
from .knowledge import InferenceLimits, KnowledgeBase
from .language_model import NeuralLanguageModel
from .portuguese import ControlledPortuguese, InterpretationStatus, PortugueseLexicon, interpretation_to_object
from .transformer import CausalTransformer
from .protocol import (MAX_INPUT_BYTES, SCHEMA, certificate_from_object, draft_from_object,
                       literal_to_object, parse_json, request_from_object, result_to_object)


def read_bounded(path):
    with Path(path).open("rb") as f:
        payload=f.read(MAX_INPUT_BYTES+1)
    if len(payload)>MAX_INPUT_BYTES:
        raise ValueError("Arquivo excede 8 MiB")
    return payload.decode("utf-8",errors="strict")


def load_knowledge(path):
    # Parse once with strict duplicate-key / non-finite validation.
    obj=parse_json(read_bounded(path))
    return KnowledgeBase.from_json(json.dumps(obj,ensure_ascii=False,allow_nan=False))


def load_ranker(path):
    if path is None:
        return None
    text=read_bounded(path);obj=parse_json(text)
    if not isinstance(obj,dict):
        raise ValueError("Checkpoint inválido")
    kind=obj.get("kind")
    if kind=="causal_mlp":
        model=NeuralLanguageModel.from_json(text)
    elif kind=="causal_transformer_single_block":
        model=CausalTransformer.from_json(text)
    else:
        raise ValueError("Esperado checkpoint neural próprio da Athenas")
    return NeuralPhraseRanker(model)


def _json(obj):
    print(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False))


def _options(parser,*,default_format):
    parser.add_argument("--format",choices=("json","text"),default=default_format)
    parser.add_argument("--checkpoint",help="Checkpoint local próprio (opcional; sem ele usa formulações fixas)")
    parser.add_argument("--max-rounds",type=int,default=128)
    parser.add_argument("--max-facts",type=int,default=10000)
    parser.add_argument("--max-matches",type=int,default=100000)
    parser.add_argument("--no-repair",action="store_true",help="Rejeitar candidato reprovado, sem tentar repará-lo")


def parser():
    p=argparse.ArgumentParser(prog="athenas-zero",description="Athenas Zero: protótipo de pesquisa estruturado, local e sem rede")
    p.add_argument("--version",action="version",version=__version__)
    subs=p.add_subparsers(dest="command",required=True)
    q=subs.add_parser("query",help="Consultar base JSON por literais explícitos")
    q.add_argument("--base",required=True);q.add_argument("--request",required=True)
    q.add_argument("--candidate",help="Rascunho estruturado opcional para revisão")
    _options(q,default_format="json")
    d=subs.add_parser("demo",help="Exemplo fictício pronto para execução")
    _options(d,default_format="text")
    d.add_argument("--alternative",action="store_true",help="Usar prova alternativa válida")
    interpret=subs.add_parser("interpret",help="Interpretar uma pergunta em português controlado, sem inferir")
    interpret.add_argument("--lexicon",required=True);interpret.add_argument("--text",required=True)
    interpret.add_argument("--format",choices=("json","text"),default="text")
    ask=subs.add_parser("ask",help="Pré-visualizar a interpretação ou executar somente após confirmação explícita")
    ask.add_argument("--base",required=True);ask.add_argument("--lexicon",required=True);ask.add_argument("--text",required=True)
    ask.add_argument("--confirm",help="Identificador completo da interpretação previamente exibida")
    _options(ask,default_format="text")
    batch=subs.add_parser("interpret-many",help="Interpretar perguntas separadas por ponto e vírgula")
    batch.add_argument("--lexicon",required=True);batch.add_argument("--text",required=True)
    batch.add_argument("--context",help="Contexto JSON explícito para referências @nome")
    batch.add_argument("--format",choices=("json","text"),default="text")
    many=subs.add_parser("ask-many",help="Executar um plano de consultas somente após confirmação")
    many.add_argument("--base",required=True);many.add_argument("--lexicon",required=True);many.add_argument("--text",required=True)
    many.add_argument("--context",help="Contexto JSON explícito para referências @nome")
    many.add_argument("--confirm",help="Identificador completo do plano exibido")
    _options(many,default_format="text")
    proposal=subs.add_parser("propose",help="Sugerir predicados aprendidos para slots explícitos; sem inferência")
    proposal.add_argument("--lexicon",required=True)
    proposal.add_argument("--checkpoint",required=True,help="Checkpoint semântico próprio")
    proposal.add_argument("--subject",required=True);proposal.add_argument("--phrase",required=True)
    proposal.add_argument("--object",dest="object_")
    proposal.add_argument("--negative",action="store_true",help="Polaridade explícita da consulta")
    review=subs.add_parser("review-proposal",help="Avaliar proposta com crítico próprio; sem execução")
    review.add_argument("--lexicon",required=True);review.add_argument("--proposer",required=True)
    review.add_argument("--critic",required=True)
    review.add_argument("--subject",required=True);review.add_argument("--phrase",required=True)
    review.add_argument("--object",dest="object_");review.add_argument("--negative",action="store_true")
    temporal=subs.add_parser("interpret-state",help="Interpretar eventos e estado terminal hipotético; sem consultar base")
    temporal.add_argument("--contract",required=True)
    temporal.add_argument("--text",required=True)
    temporal.add_argument("--arity",required=True,type=int,choices=(1,2))
    temporal.add_argument("--initial",help="Arquivo JSON de estados hipotéticos iniciais (opcional)")
    learned=subs.add_parser("interpret-learned-state",help="Reconhecer eventos por modelo próprio experimental; sem execução")
    learned.add_argument("--contract",required=True);learned.add_argument("--checkpoint",required=True)
    learned.add_argument("--text",required=True);learned.add_argument("--arity",required=True,type=int,choices=(1,2))
    learned.add_argument("--initial",help="Arquivo JSON de estados hipotéticos iniciais")
    factored=subs.add_parser("interpret-factored-state",help="Reconhecer eventos por cabeças condicionais e revisão de sequência; experimental")
    factored.add_argument("--contract",required=True);factored.add_argument("--checkpoint",required=True)
    factored.add_argument("--text",required=True);factored.add_argument("--arity",required=True,type=int,choices=(1,2))
    factored.add_argument("--initial",help="Arquivo JSON de hipóteses iniciais")
    modal=subs.add_parser("interpret-modal-state",help="Revisão aprendida de modalidade; experimental")
    modal.add_argument("--contract",required=True);modal.add_argument("--backbone",required=True)
    modal.add_argument("--checkpoint",required=True);modal.add_argument("--text",required=True)
    modal.add_argument("--arity",required=True,type=int,choices=(1,2))
    modal.add_argument("--initial",help="Arquivo JSON de hipóteses iniciais")
    scope=subs.add_parser("interpret-scope-state",help="Revisão de modalidade sobre o segmento; experimental")
    scope.add_argument("--contract",required=True);scope.add_argument("--backbone",required=True)
    scope.add_argument("--checkpoint",required=True);scope.add_argument("--text",required=True)
    scope.add_argument("--arity",required=True,type=int,choices=(1,2))
    scope.add_argument("--initial",help="Arquivo JSON de hipóteses iniciais")
    op=subs.add_parser("interpret-operator-state",help="Árvore explícita de operadores; aliases declarados")
    op.add_argument("--contract",required=True);op.add_argument("--grammar",required=True)
    op.add_argument("--arity",required=True,type=int,choices=(1,2));op.add_argument("--text",required=True)
    op.add_argument("--initial",help="Arquivo JSON de hipóteses iniciais")
    prop=subs.add_parser("propose-operator-tree",help="Propor árvore com operadores aprendidos; não emite estado")
    prop.add_argument("--grammar",required=True);prop.add_argument("--checkpoint",required=True);prop.add_argument("--text",required=True)
    flat=subs.add_parser("propose-implicit-tree",help="Propor todas as árvores da gramática plana limitada; nunca emite estado")
    flat.add_argument("--grammar",required=True);flat.add_argument("--contract",required=True);flat.add_argument("--checkpoint",required=True);flat.add_argument("--text",required=True)
    context=subs.add_parser("propose-context-tree",help="Propor floresta contextual com múltiplos papéis; não emite estado")
    context.add_argument("--grammar",required=True);context.add_argument("--contract",required=True);context.add_argument("--checkpoint",required=True);context.add_argument("--text",required=True)
    review=subs.add_parser("review-scope-set",help="Revisar conjuntos de árvores do envelope lexical; não emite estado")
    review.add_argument("--grammar",required=True);review.add_argument("--contract",required=True);review.add_argument("--generator",required=True);review.add_argument("--checkpoint",required=True);review.add_argument("--text",required=True)
    cfun=subs.add_parser("contextual-function-set",help="Aprendizado contextual por evidencias locais; sem estado")
    for flag in ("grammar","contract","checkpoint","text","evidence"):cfun.add_argument("--"+flag,required=True)
    induction=subs.add_parser("propose-correction",help="Propor hipóteses booleanas a partir de descoberta pinada; sem promoção")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256"):induction.add_argument("--"+flag,required=True)
    validate_corr=subs.add_parser("validate-correction",help="Validar proposta inteira comprometida em observações reservadas")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256","proposal","proposal-sha256","validation","validation-sha256"):validate_corr.add_argument("--"+flag,required=True)
    design=subs.add_parser("plan-validation",help="Reexecutar política de validação sob orçamento; apenas recomendar")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256","proposal","proposal-sha256","design","design-sha256","transcript","transcript-sha256"):design.add_argument("--"+flag,required=True)
    robust_design=subs.add_parser("plan-robust-validation",help="Planejar validação sob discrepâncias e alternativas externas declaradas")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256","proposal","proposal-sha256","design","design-sha256","transcript","transcript-sha256"):robust_design.add_argument("--"+flag,required=True)
    joint_proposal=subs.add_parser("propose-robust-correction",help="Enumerar propostas sob cota de discrepâncias de descoberta")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256","discovery-policy","discovery-policy-sha256"):joint_proposal.add_argument("--"+flag,required=True)
    joint_plan=subs.add_parser("plan-joint-robust-validation",help="Planejar validação com cotas separadas de descoberta/validação")
    for flag in ("contract","contract-sha256","discovery","discovery-sha256","discovery-policy","discovery-policy-sha256","proposal","proposal-sha256","design","design-sha256","transcript","transcript-sha256"):joint_plan.add_argument("--"+flag,required=True)
    active_discovery=subs.add_parser("plan-active-discovery",help="Selecionar descoberta sob orçamento e cota; comprometer proposta terminal")
    for flag in ("contract","contract-sha256","design","design-sha256","transcript","transcript-sha256"):active_discovery.add_argument("--"+flag,required=True)
    active_discovery_validation=subs.add_parser("plan-active-discovery-validation",help="Validar proposta terminal E-044 com orçamento e cota separados")
    for flag in ("contract","contract-sha256","discovery-design","discovery-design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","design","design-sha256","transcript","transcript-sha256"):active_discovery_validation.add_argument("--"+flag,required=True)
    guarded_discovery=subs.add_parser("plan-guarded-discovery",help="Planejar descoberta com guarda externa prefixada para ambas fases")
    for flag in ("contract","contract-sha256","design","design-sha256","transcript","transcript-sha256"):guarded_discovery.add_argument("--"+flag,required=True)
    guarded_validation=subs.add_parser("plan-guarded-discovery-validation",help="Validar proposta e guarda E-045 sem recriar alternativas")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","transcript","transcript-sha256"):guarded_validation.add_argument("--"+flag,required=True)
    residual_abstention=subs.add_parser("assess-residual-abstention",help="Contestar cobertura com tabelas booleanas residuais; decisão apenas condicional")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","transcript","transcript-sha256","policy","policy-sha256"):residual_abstention.add_argument("--"+flag,required=True)
    prepare_countermodel_cli=subs.add_parser("prepare-countermodel-validation",help="Vincular política contramodelo E-047 à proposta terminal E-045")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","policy","policy-sha256"):prepare_countermodel_cli.add_argument("--"+flag,required=True)
    for name,helptext in (("prepare-shared-bias-controls","Planejar controles discriminantes E-055"),("assess-shared-bias-controls","Auditar perfis de viés comum E-055")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy")
        if name=="assess-shared-bias-controls":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-failure-sensitivity","Vincular análise de sensibilidade E-062"),("assess-failure-sensitivity","Auditar margem de certificados E-062")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy","envelope","extension","catalog","strategy","sensitivity")
        if name=="assess-failure-sensitivity":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-structural-robustness","Planejar sob estruturas rivais E-061"),("assess-structural-robustness","Certificar sob estruturas rivais E-061")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy","envelope","extension","catalog","strategy")
        if name=="assess-structural-robustness":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-adversarial-design","Planejar aquisição robusta E-060"),("assess-adversarial-design","Certificar aquisição robusta E-060")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy","envelope","extension","strategy")
        if name=="assess-adversarial-design":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-adversarial-certification","Vincular envelope de falhas E-059"),("assess-adversarial-certification","Certificar propriedades sob falhas E-059")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy","envelope")
        if name=="assess-adversarial-certification":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-provenance-integrity","Planejar contrastes de integridade E-058"),("assess-provenance-integrity","Auditar comprometimento de canais E-058")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy")
        if name=="assess-provenance-integrity":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-dependency-audit","Planejar auditoria de proveniência E-057"),("assess-dependency-audit","Auditar dependências concorrentes E-057")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy")
        if name=="assess-dependency-audit":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-reference-audit","Vincular auditoria de referências E-056"),("assess-reference-audit","Distinguir causas condicionais E-056")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","policy")
        if name=="assess-reference-audit":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    replication_cli=subs.add_parser("assess-replication-audit",help="Auditar consistência condicional de cotas por fonte/fase E-054")
    for flag in ("contract","design","transcript"):
        replication_cli.add_argument("--"+flag,required=True);replication_cli.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-property-cost","Vincular fronteira custo-cobertura E-053"),("plan-property-cost","Planejar custo mínimo e parada vinculada E-053")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","discovery-transcript","proposal","policy","property-policy","planner-policy","cost-policy")
        if name=="plan-property-cost":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    for name,helptext in (("prepare-property-validation","Vincular planejador de propriedades E-052"),("plan-property-validation","Planejar e certificar propriedades E-052 sem aquisição")):
        command=subs.add_parser(name,help=helptext)
        flags=("contract","design","discovery-transcript","proposal","policy","property-policy","planner-policy")
        if name=="plan-property-validation":flags+=("transcript",)
        for flag in flags:
            command.add_argument("--"+flag,required=True);command.add_argument("--"+flag+"-sha256",required=True)
    partial_properties_cli=subs.add_parser("assess-partial-properties",help="Certificar propriedades parciais invariantes E-051 sem promover pertencimento")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","policy","policy-sha256","transcript","transcript-sha256","property-policy","property-policy-sha256"):partial_properties_cli.add_argument("--"+flag,required=True)
    observability_cli=subs.add_parser("assess-observability-requirements",help="Certificar requisitos mínimos prospectivos de observabilidade e reserva E-050")
    for flag in ("contract","contract-sha256","design","design-sha256","policy","policy-sha256"):observability_cli.add_argument("--"+flag,required=True)
    discriminating_design_cli=subs.add_parser("propose-discriminating-design",help="Comparar repartições prospectivas D/V sem observações E-049")
    for flag in ("contract","contract-sha256","design","design-sha256"):discriminating_design_cli.add_argument("--"+flag,required=True)
    identifiability_cli=subs.add_parser("assess-structural-identifiability",help="Medir identificabilidade e custo de evidência antes da validação E-048")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256"):identifiability_cli.add_argument("--"+flag,required=True)
    plan_countermodel_cli=subs.add_parser("plan-countermodel-validation",help="Planejar observações de validação contra contramodelos finitos; sem aquisição")
    for flag in ("contract","contract-sha256","design","design-sha256","discovery-transcript","discovery-transcript-sha256","proposal","proposal-sha256","policy","policy-sha256","transcript","transcript-sha256"):plan_countermodel_cli.add_argument("--"+flag,required=True)
    open_probe=subs.add_parser("plan-open-probe",help="Contestar cobertura sob alternativas externas explícitas; sem aquisição")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):open_probe.add_argument("--"+flag,required=True)
    audit=subs.add_parser("plan-audit-probe",help="Planejar conteúdo e auditoria de configuração conjuntamente; sem aquisição")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):audit.add_argument("--"+flag,required=True)
    topology=subs.add_parser("plan-topology-probe",help="Planejar sob configurações alternativas de dependência; sem aquisição")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):topology.add_argument("--"+flag,required=True)
    grouped=subs.add_parser("plan-grouped-probe",help="Planejar sob perfis de erro por origem; sem aquisição")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):grouped.add_argument("--"+flag,required=True)
    noisy=subs.add_parser("plan-noisy-probe",help="Planejar observação binária sob limite explícito de erros; sem ação")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):noisy.add_argument("--"+flag,required=True)
    active=subs.add_parser("plan-active-probe",help="Planejar próxima observação binária; não executar ou adquirir")
    for flag in ("probe-contract","probe-contract-sha256","transcript","transcript-sha256"):active.add_argument("--"+flag,required=True)
    replay=subs.add_parser("replay-function-set",help="Reproduzir observações com circuitos booleanos limitados; sem estado")
    for flag in ("grammar","contract","checkpoint","text","evidence","registry","registry-sha256","reference","reference-sha256","program","program-sha256"):replay.add_argument("--"+flag,required=True)
    challenge=subs.add_parser("formal-challenge-set",help="Contestação de função em domínio booleano finito; sem estado")
    for flag in ("grammar","contract","checkpoint","text","evidence","registry","registry-sha256","reference","reference-sha256"):challenge.add_argument("--"+flag,required=True)
    proven=subs.add_parser("provenance-function-set",help="Evidência com registro fixado e linhagens; sem estado")
    for flag in ("grammar","contract","checkpoint","text","evidence","registry","registry-sha256"):proven.add_argument("--"+flag,required=True)
    functional=subs.add_parser("functional-scope-set",help="Função de modificadores e crítica literal independente; sem estado")
    for flag in ("grammar","contract","checkpoint","text"):functional.add_argument("--"+flag,required=True)
    constituent=subs.add_parser("constituent-scope-set",help="Licenças de constituintes e revisão independente; sem estado")
    for flag in ("grammar","contract","checkpoint","text"):constituent.add_argument("--"+flag,required=True)
    factor=subs.add_parser("factor-scope-set",help="Propor escopo com licenciamento de quadro lexical; sem estado")
    for flag in ("grammar","contract","checkpoint","text"):factor.add_argument("--"+flag,required=True)
    recovery=subs.add_parser("recover-scope-set",help="Recuperar hipóteses por união de geradores independentes; sem estado")
    for flag in ("grammar","contract","generator","checkpoint","text"):recovery.add_argument("--"+flag,required=True)
    guard=subs.add_parser("guard-scope-set",help="Avaliar completude de conjunto sem emitir estado")
    for flag in ("grammar","contract","generator","reviewer","checkpoint","text"):guard.add_argument("--"+flag,required=True)
    v=subs.add_parser("verify-proof",help="Verificar certificado de uma polaridade (não verifica ausência da oposta)")
    v.add_argument("--base",required=True);v.add_argument("--certificate",required=True)
    v.add_argument("--max-steps",type=int,default=10000)
    return p


def _limits(args):
    if not (1<=args.max_rounds<=1024 and 1<=args.max_facts<=10000 and 1<=args.max_matches<=1000000):
        raise ValueError("Limites permitidos: rodadas 1–1024, fatos 1–10000, tentativas 1–1000000")
    return InferenceLimits(args.max_rounds,args.max_facts,args.max_matches)


def _render_run(result):
    print(result.render())
    if result.initial_review is not None:
        print("\nRevisão inicial:", "aprovada" if result.initial_review.approved else "reprovada")
        for issue in result.initial_review.issues:
            print(f"  - {issue.kind.value}: {issue.query}")
    print("Reparado:", "sim" if result.revised else "não")
    print("Estado de execução:",result.status.value)


def _language(args):
    lexicon=PortugueseLexicon.from_object(parse_json(read_bounded(args.lexicon)))
    is_batch=args.command in ("interpret-many","ask-many")
    preview_only=args.command in ("interpret","interpret-many")
    if is_batch:
        context=ReferenceContext.from_object(parse_json(read_bounded(args.context))) if args.context is not None else ReferenceContext()
        interpretation=PortugueseComposition(lexicon,context).interpret(args.text)
    else:
        interpretation=ControlledPortuguese(lexicon).interpret(args.text)
    run=None;confirmation=None;selected=None
    if preview_only:
        code=0 if interpretation.status is InterpretationStatus.UNIQUE else 4
    elif not interpretation.candidates:
        confirmation="unavailable"
        code=4
    elif args.confirm is None:
        confirmation="clarification_required" if interpretation.status is InterpretationStatus.AMBIGUOUS else "confirmation_required"
        code=4
    else:
        try:
            request=interpretation.confirm(args.confirm)
        except ValueError:
            confirmation="confirmation_mismatch"
            code=4
        else:
            confirmation="confirmed";selected=args.confirm
            # Only after confirmation may we open the knowledge base/model.
            kb=load_knowledge(args.base)
            lexicon.validate_against(kb)
            limits=_limits(args)
            ranker=load_ranker(args.checkpoint)
            run=AthenasEngine(kb,ranker=ranker,limits=limits).solve(request,repair=not args.no_repair)
            code=0 if run.status is RunStatus.VERIFIED else 3
    if args.format=="json":
        payload=batch_to_object(interpretation) if is_batch else interpretation_to_object(interpretation)
        _json({"schema":SCHEMA,"version":__version__,"interpretation":payload,
               "confirmation":confirmation,"selected_id":selected,
               "execution":result_to_object(run) if run is not None else None})
    else:
        print(f"Interpretação: {interpretation.status.value} ({interpretation.reason.value})")
        if is_batch:
            print("Semântica: perguntas independentes (não conjunção lógica).")
            for clause in interpretation.clauses:
                print(f"  Cláusula {clause.index+1}: {clause.status.value} ({clause.reason.value})")
        for c in interpretation.candidates:
            if is_batch:
                for i,q in enumerate(c.clause_queries,1):
                    print(f"  {i}. {q}")
                print(f"  ID do plano: {c.id}")
            else:
                print(f"  {c.literal}\n  ID: {c.id}")
        if preview_only:
            command="ask-many" if is_batch else "ask"
            print(f"Nenhuma inferência executada. Use {command} com --confirm e o ID escolhido.")
        elif run is None:
            print(f"Confirmação: {confirmation}. Nenhuma inferência executada.")
            if interpretation.candidates:
                print(f"Repita {args.command} com --confirm e o ID exato da interpretação desejada.")
        else:
            if is_batch:
                plan=next(c for c in interpretation.candidates if c.id==selected)
                print("Plano confirmado (cláusula → índice de consulta):")
                for i,j in enumerate(plan.clause_to_query,1):
                    print(f"  {i} → {j+1}: {plan.clause_queries[i-1]}")
                print()
            else:
                print(f"Consulta confirmada: {request.queries[0]}\n")
            _render_run(run)
    return code


def main(argv=None):
    args=parser().parse_args(argv)
    try:
        if args.command=="propose-correction":
            result=propose_induction(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposal_ready" else 4
        if args.command=="validate-correction":
            result=validate_induction(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.validation)),args.validation_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="unique_supported_under_family" else 4
        if args.command=="plan-validation":
            result=plan_validation_design(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["unique_supported_conditionally"] else 4
        if args.command=="plan-robust-validation":
            result=plan_robust_validation(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["unique_supported_conditionally"] else 4
        if args.command=="propose-robust-correction":
            result=propose_joint(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256,parse_json(read_bounded(args.discovery_policy)),args.discovery_policy_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposal_ready" else 4
        if args.command=="plan-joint-robust-validation":
            result=plan_joint(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery)),args.discovery_sha256,parse_json(read_bounded(args.discovery_policy)),args.discovery_policy_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["unique_supported_conditionally"] else 4
        if args.command=="plan-active-discovery":
            result=plan_active_discovery(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["candidate_count"] else 4
        if args.command=="plan-active-discovery-validation":
            result=plan_active_discovery_validation(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.discovery_design)),args.discovery_design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["unique_supported_conditionally"] else 4
        if args.command=="plan-guarded-discovery":
            result=plan_guarded_discovery(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["known_survivor_count"] or result["outside_survivor_count"] else 4
        if args.command=="plan-guarded-discovery-validation":
            result=plan_guarded_discovery_validation(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="request_observation" or result["unique_supported_conditionally"] else 4
        if args.command=="assess-residual-abstention":
            result=assess_residual_abstention(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256,parse_json(read_bounded(args.policy)),args.policy_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["decision"] in ("await_observation","conditional_membership_supported","baseline_envelope_accept") else 4
        if args.command in ("prepare-failure-sensitivity","assess-failure-sensitivity"):
            names=("contract","design","policy","envelope","extension","catalog","strategy","sensitivity");fn=prepare_failure_sensitivity
            if args.command=="assess-failure-sensitivity":names+=("transcript",);fn=assess_failure_sensitivity
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-structural-robustness","assess-structural-robustness"):
            names=("contract","design","policy","envelope","extension","catalog","strategy");fn=prepare_structural_robustness
            if args.command=="assess-structural-robustness":names+=("transcript",);fn=assess_structural_robustness
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-adversarial-design","assess-adversarial-design"):
            names=("contract","design","policy","envelope","extension","strategy");fn=prepare_adversarial_design
            if args.command=="assess-adversarial-design":names+=("transcript",);fn=assess_adversarial_design
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-adversarial-certification","assess-adversarial-certification"):
            names=("contract","design","policy","envelope");fn=prepare_adversarial_certification
            if args.command=="assess-adversarial-certification":names+=("transcript",);fn=assess_adversarial_certification
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-provenance-integrity","assess-provenance-integrity"):
            names=("contract","design","policy");fn=prepare_provenance_integrity
            if args.command=="assess-provenance-integrity":names+=("transcript",);fn=assess_provenance_integrity
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-dependency-audit","assess-dependency-audit"):
            names=("contract","design","policy");fn=prepare_dependency_audit
            if args.command=="assess-dependency-audit":names+=("transcript",);fn=assess_dependency_audit
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-reference-audit","assess-reference-audit"):
            names=("contract","design","policy");fn=prepare_reference_audit
            if args.command=="assess-reference-audit":names+=("transcript",);fn=assess_reference_audit
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-shared-bias-controls","assess-shared-bias-controls"):
            names=("contract","design","policy");fn=prepare_shared_bias
            if args.command=="assess-shared-bias-controls":names+=("transcript",);fn=assess_shared_bias
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command=="assess-replication-audit":
            names=("contract","design","transcript")
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**assess_replication_audit(*params)})
            return 0
        if args.command in ("prepare-property-cost","plan-property-cost"):
            names=("contract","design","discovery_transcript","proposal","policy","property_policy","planner_policy","cost_policy")
            fn=prepare_property_cost
            if args.command=="plan-property-cost":
                names+=("transcript",);fn=plan_property_cost
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command in ("prepare-property-validation","plan-property-validation"):
            names=("contract","design","discovery_transcript","proposal","policy","property_policy","planner_policy")
            fn=prepare_property_validation
            if args.command=="plan-property-validation":
                names+=("transcript",);fn=plan_property_validation
            params=[x for name in names for x in (parse_json(read_bounded(getattr(args,name))),getattr(args,name+"_sha256"))]
            _json({"schema":SCHEMA,"version":__version__,**fn(*params)})
            return 0
        if args.command=="assess-partial-properties":
            result=assess_partial_properties(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.policy)),args.policy_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256,parse_json(read_bounded(args.property_policy)),args.property_policy_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0
        if args.command=="assess-observability-requirements":
            result=assess_observability_requirements(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.policy)),args.policy_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0
        if args.command=="propose-discriminating-design":
            result=propose_discriminating_design(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0
        if args.command=="assess-structural-identifiability":
            result=assess_identifiability(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0
        if args.command=="prepare-countermodel-validation":
            result=prepare_countermodel(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.policy)),args.policy_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0
        if args.command=="plan-countermodel-validation":
            result=plan_countermodel(parse_json(read_bounded(args.contract)),args.contract_sha256,parse_json(read_bounded(args.design)),args.design_sha256,parse_json(read_bounded(args.discovery_transcript)),args.discovery_transcript_sha256,parse_json(read_bounded(args.proposal)),args.proposal_sha256,parse_json(read_bounded(args.policy)),args.policy_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["decision"] in ("await_observation","conditional_membership_supported") else 4
        if args.command=="plan-open-probe":
            result=plan_open(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_known_pair_under_envelope") else 4
        if args.command=="plan-audit-probe":
            result=plan_audit(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_pair_under_joint_contract","identified_hypothesis_only_under_joint_contract") else 4
        if args.command=="plan-topology-probe":
            result=plan_topology(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_under_topology_envelope") else 4
        if args.command=="plan-grouped-probe":
            result=plan_grouped(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_under_profile_envelope") else 4
        if args.command=="plan-noisy-probe":
            result=plan_noisy(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_under_error_bound") else 4
        if args.command=="plan-active-probe":
            result=plan_probe(parse_json(read_bounded(args.probe_contract)),args.probe_contract_sha256,parse_json(read_bounded(args.transcript)),args.transcript_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"] in ("request_observation","identified_relative_to_contract") else 4
        if args.command=="replay-function-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ContextualFunctionProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=propose_replay(model,grammar,contract,args.text,parse_json(read_bounded(args.evidence)),parse_json(read_bounded(args.registry)),args.registry_sha256,parse_json(read_bounded(args.reference)),args.reference_sha256,parse_json(read_bounded(args.program)),args.program_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="formal-challenge-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ContextualFunctionProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=propose_challenge(model,grammar,contract,args.text,parse_json(read_bounded(args.evidence)),parse_json(read_bounded(args.registry)),args.registry_sha256,parse_json(read_bounded(args.reference)),args.reference_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="provenance-function-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ContextualFunctionProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=propose_provenance(model,grammar,contract,args.text,parse_json(read_bounded(args.evidence)),parse_json(read_bounded(args.registry)),args.registry_sha256)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="contextual-function-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ContextualFunctionProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            evidence=parse_json(read_bounded(args.evidence))
            result=model.propose(grammar,contract,args.text,evidence)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="functional-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=FunctionalScopeProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="constituent-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ConstituentProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="factor-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=FactorScopeProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="recover-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            generator=ContextProposer.from_object(parse_json(read_bounded(args.generator)))
            model=RecoveryProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,generator,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="guard-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            generator=ContextProposer.from_object(parse_json(read_bounded(args.generator)))
            reviewer=StructuredProposer.from_object(parse_json(read_bounded(args.reviewer)))
            guard=CompletenessGuard.from_object(parse_json(read_bounded(args.checkpoint)))
            result=guard.propose(grammar,contract,generator,reviewer,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="review-scope-set":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            generator=ContextProposer.from_object(parse_json(read_bounded(args.generator)))
            model=StructuredProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,generator,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="propose-context-tree":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ContextProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="propose-implicit-tree":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            model=ImplicitProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,contract,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="interpret-operator-state":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            initial=parse_json(read_bounded(args.initial)) if args.initial is not None else None
            result=interpret_operator_state(grammar,contract,args.text,args.arity,initial)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="interpreted" else 4
        if args.command=="propose-operator-tree":
            grammar=OperatorGrammar.from_object(parse_json(read_bounded(args.grammar)))
            model=OperatorProposer.from_object(parse_json(read_bounded(args.checkpoint)))
            result=model.propose(grammar,args.text)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command in ("interpret-state","interpret-learned-state","interpret-factored-state","interpret-modal-state","interpret-scope-state"):
            contract=TemporalContract.from_object(parse_json(read_bounded(args.contract)))
            initial=parse_json(read_bounded(args.initial)) if args.initial is not None else None
            if args.initial is not None and not isinstance(initial,dict):
                raise ValueError("Expected initial state object")
            if args.command=="interpret-learned-state":
                learned=LearnedEvents.from_object(parse_json(read_bounded(args.checkpoint)))
                result=learned.interpret(contract,args.text,args.arity,initial)
            elif args.command=="interpret-factored-state":
                factored=ConditionalEvents.from_object(parse_json(read_bounded(args.checkpoint)))
                result=factored.interpret(contract,args.text,args.arity,initial)
            elif args.command=="interpret-modal-state":
                modal=ModalEvents.from_object(parse_json(read_bounded(args.checkpoint)))
                backbone=ConditionalEvents.from_object(parse_json(read_bounded(args.backbone)))
                result=modal.interpret(backbone,contract,args.text,args.arity,initial)
            elif args.command=="interpret-scope-state":
                scope=ScopeEvents.from_object(parse_json(read_bounded(args.checkpoint)))
                backbone=ConditionalEvents.from_object(parse_json(read_bounded(args.backbone)))
                result=scope.interpret(backbone,contract,args.text,args.arity,initial)
            else:
                result=contract.interpret(args.text,args.arity,initial)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="interpreted" else 4
        if args.command=="review-proposal":
            lexicon=PortugueseLexicon.from_object(parse_json(read_bounded(args.lexicon)))
            proposer=SelectiveSemanticModel.from_object(parse_json(read_bounded(args.proposer)))
            critic=SemanticReview.from_object(parse_json(read_bounded(args.critic)))
            result=critic.review(proposer,lexicon,args.subject,args.phrase,args.object_,negative=args.negative)
            _json({"schema":SCHEMA,"version":__version__,**result})
            return 0 if result["status"]=="proposed" else 4
        if args.command=="propose":
            lexicon=PortugueseLexicon.from_object(parse_json(read_bounded(args.lexicon)))
            obj=parse_json(read_bounded(args.checkpoint))
            if isinstance(obj,dict) and obj.get("kind")=="selective_semantic_relation":
                selective=SelectiveSemanticModel.from_object(obj)
                suggested=selective.propose(lexicon,args.subject,args.phrase,args.object_,negative=args.negative)
            else:
                semantic=SemanticMLP.from_object(obj)
                suggested=propose(semantic,lexicon,args.subject,args.phrase,args.object_,negative=args.negative)
            _json({"schema":SCHEMA,"version":__version__,**suggested})
            return 0 if suggested["status"]=="proposed" else 4
        if args.command in ("interpret","ask","interpret-many","ask-many"):
            return _language(args)
        if args.command=="verify-proof":
            kb=load_knowledge(args.base)
            root,proof=certificate_from_object(parse_json(read_bounded(args.certificate)))
            result=verify_certificate(kb,root,proof,max_steps=args.max_steps)
            _json({"schema":SCHEMA,"version":__version__,"valid":result.valid,"root":literal_to_object(root),
                   "scope":"certificate_only_not_truth_status","checked_steps":result.checked_steps,
                   "issues":[{"code":i.code.value,"literal":literal_to_object(i.literal) if i.literal else None}
                             for i in result.issues]})
            return 0 if result.valid else 3
        if args.command=="demo":
            kb,request,draft,_,_=demo_fixture()
            candidate=draft if args.alternative else None
        else:
            kb=load_knowledge(args.base)
            request=request_from_object(parse_json(read_bounded(args.request)))
            candidate=draft_from_object(parse_json(read_bounded(args.candidate))) if args.candidate else None
        # Bound resource knobs at the CLI boundary.
        limits=_limits(args)
        ranker=load_ranker(args.checkpoint)
        result=AthenasEngine(kb,ranker=ranker,limits=limits).solve(request,candidate=candidate,repair=not args.no_repair)
        if args.format=="json":
            _json(result_to_object(result))
        else:
            _render_run(result)
        return 0 if result.status is RunStatus.VERIFIED else 3
    except (OSError,UnicodeError,ValueError,TypeError,ArithmeticError,RecursionError) as exc:
        # Invalid input or inaccessible files: no partial JSON or response.
        print("Erro de entrada: "+str(exc),file=sys.stderr)
        return 2
