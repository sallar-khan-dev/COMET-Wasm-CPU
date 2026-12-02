"""Read-only evidence adapters. All primary results are loaded from retained files.
No experimental values are synthesized; nulls and failed precision flags are retained.
"""
from pathlib import Path
import hashlib
import json
from functools import lru_cache
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
WP = {
    'WP1': 'wp1-foundation', 'WP2': 'wp2-memory-density',
    'WP3': 'wp3-execution-cost', 'WP4': 'wp4-compute-boundary',
    'WP5': 'wp5-scheduler', 'WP6': 'wp6-final-evaluation',
    'Integrated': 'wp1-wp3-integrated',
}
INTEGRATED = 'wp1-wp3-integrated/review_wp2_wp3_execution/20261124_033232_1568742'
GATE = 'wp1-wp3-integrated/wp1_wp3_final_reconciled/20261125_223313'
W1 = WP['WP1']; W2 = WP['WP2']; W3 = WP['WP3']; W4 = WP['WP4']; W5 = WP['WP5']+'/wp5_scheduler_v2'; W6 = WP['WP6']
SOURCE = {
    'parity': f'{W1}/supporting/v2_baselines/seven_model_parity_v1/ALL_MODELS_PARITY_SUMMARY.json',
    'rf_svm': f'{W1}/wp1_rf_svm_parity_60runs_20261120/summary_by_condition.csv',
    'rf_svm_runs': f'{W1}/wp1_rf_svm_parity_60runs_20261120/full_run_observations.csv',
    'rf_svm_precision': f'{W1}/wp1_rf_svm_parity_60runs_20261120/precision_by_metric.csv',
    'matched_capacity': f'{W1}/campaigns/wp1_matched_correction/20261114_015337_2877545/wp1_capacity_summary.csv',
    'native': f'{W1}/wp1_native_20261121/TIMING_DECOMPOSITION.csv',
    'native_precision': f'{W1}/wp1_native_20261121/PRECISION_95CI_ADAPTIVE.json',
    'fairness': f'{W1}/wp1_fairness_decision/20261124_040028/CONDITIONS.csv',
    'serving_foundation': 'wp1-wp3-integrated/wp1_wp3_extracted_service/20261124_035123/WP1_CONDITIONS.csv',
    'gate': GATE+'/EVIDENCE_AND_GATE.json', 'checks': GATE+'/CHECKS.csv',
    'density98': f'{W2}/campaigns/wp2_seven_model_controlled_audit_20261123/WP2_Seven_Model_98_Conditions.csv',
    'density_comparison': f'{W2}/campaigns/wp2_seven_model_controlled_audit_20261123/WP2_App_PSS_Comparison.csv',
    'density_precision': f'{W2}/wp2_density_95ci_20261121/precision_by_metric.csv',
    'memory_integrated': INTEGRATED+'/wp2_application_pss_measured.csv',
    'memory_attribution': f'{W2}/wp2_memory_attribution_20261121/memory_component_precision.csv',
    'memory_stages': f'{W2}/wp2_staged_pss/20261124_034313_1571895/stages.csv',
    'helper': f'{W2}/wp2_docker_helper_pss/20261124_034756_1592069/results.json',
    'jit_aot': f'{W2}/wp2_jit_aot_precision/20261125_223252_2640788/JIT_AOT_COMPARISON.json',
    'cold_corrected': f'{W3}/wp3_cold_precision_reanalysis_20261123/RESULT_CORRECTED.json',
    'cold_direct': f'{W3}/campaigns/wp3_cold_http_ready_seven_models_20261123/RESULT.json',
    'cold_direct_trials': f'{W3}/campaigns/wp3_cold_http_ready_seven_models_20261123/trials.csv',
    'warm_single': f'{W3}/wp3_warm_admission/20261124_030303_1537965/summary.json',
    'warm_batched': f'{W3}/wp3_warm_admission/20261124_031120_1556253_batched_wasm/summary.json',
    'kernel_lr': INTEGRATED+'/wp3_kernel_lr.json', 'kernel_rf': INTEGRATED+'/wp3_kernel_rf.json',
    'host_copy': f'{W3}/wp3_host_copy_20261121/RESULT.json',
    'service_cost': f'{W3}/wp3_service_cost_20261121/service_95ci.csv',
    'service_decomposition': f'{W3}/wp3_service_decomposition/20261124_035240/DECOMPOSITION.csv',
    'timing_precision': f'{W3}/wp3_timing_95ci_20261121/precision_by_metric.csv',
    'boundary': f'{W4}/wp4_final_boundary/compute_memory_boundary.csv',
    'boundary_memory': f'{W4}/wp4_final_boundary/measured_memory_boundary.csv',
    'boundary_summary': f'{W4}/wp4_final_boundary/FINAL_SUMMARY.json',
    'scaled_serving': f'{W4}/wp4_checkpoint_20261128/serving_summary.csv',
    'scaled_density': f'{W4}/wp4_checkpoint_20261128/density_summary.csv',
    'scaled_batched': f'{W4}/wp4_scaled_batched_compute/batched_compute_summary.csv',
    'scaled_path': f'{W4}/wp4_final_boundary/request_path_decomposition.csv',
    'memory_model': f'{W5}/memory_model/MEMORY_MODEL.csv',
    'rf100': f'{W5}/tenant_profiling/rf_trees_100/RF100_FINAL_RESULTS.csv',
    'rf100_path': f'{W5}/tenant_profiling/rf_trees_100/REQUEST_PATH_DECOMPOSITION.csv',
    'interpolation': f'{W5}/interpolation_validation/rf_trees_100/INTERPOLATION_RESULTS.csv',
    'profile_coverage': f'{W5}/finalisation/PROFILE_COVERAGE.json',
    'checkpoint': f'{W5}/finalisation/SCHEDULER_CHECKPOINT.json',
    'profile_schema': f'{W5}/finalisation/PROFILE_SCHEMA.json',
    'live_integration': f'{W5}/live_integration/RESULT.json',
    'profiles': f'{W6}/WP6_SPARSE_PROFILES.json',
    'prospective': f'{W6}/heldout/PROSPECTIVE_DECISIONS.json',
    'onboarding': f'{W6}/onboarding_results/ONBOARDING_RESULTS.csv',
    'onboarding_lr': f'{W6}/lr_onboarding/final_results/LR_ONBOARDING_RESULTS.csv',
    'onboarding_summary': f'{W6}/ONBOARDING_SUMMARY.json',
    'heldout': f'{W6}/heldout/policy_comparison_final/HELDOUT_RESULTS.csv',
    'heldout_summary': f'{W6}/heldout/policy_comparison_final/HELDOUT_RESULTS.json',
    'heldout_runs': f'{W6}/heldout/FINAL_SUMMARY.json',
    'memory_recovery': f'{W6}/memory_recovery/FINAL_SUMMARY.json',
    'policies': f'{W6}/heldout/policy_comparison_final/POLICY_SUMMARY.csv',
    'policy_comparisons': f'{W6}/heldout/policy_comparison_final/POLICY_COMPARISONS.csv',
    'predictions': f'{W6}/heldout/policy_comparison_final/PREDICTION_RESULTS.csv',
    'mixed': f'{W6}/mixed_tenant/report/MIXED_RESULTS.csv',
    'mixed_counts': f'{W6}/mixed_tenant/report/MIXED_ADMISSION_SUMMARY.csv',
    'mixed_decisions': f'{W6}/mixed_tenant/report/ADMISSION_DECISIONS.json',
    'mixed_runs': f'{W6}/mixed_tenant/FINAL_SUMMARY.json',
    'ablation': f'{W6}/ablation/ABLATION_SUMMARY.csv',
    'ablation_method': f'{W6}/ablation/ABLATION_METHOD.json',
    'ablation_density': f'{W6}/heldout/ablation/no_memory_density/POLICY_COMPARISONS.csv',
    'final_summary': f'{W6}/final_report/FINAL_RESEARCH_SUMMARY.json',
    'final_report': f'{W6}/final_report/FINAL_RESEARCH_REPORT.md',
}
MODEL_NAMES = {'lr':'Logistic regression','logistic_regression':'Logistic regression','nb':'Gaussian naive Bayes','naive_bayes':'Gaussian naive Bayes','dt':'Decision tree','decision_tree':'Decision tree','kmeans':'K-means','rf':'Random forest','random_forest':'Random forest','svm':'Support vector machine','mlp':'Multilayer perceptron','rf_trees_100':'Random forest · 100 trees','rf_trees_200':'Random forest · 200 trees','rf_trees_400':'Random forest · 400 trees','svm_c_0p03':'SVM · C=0.03','svm_c_0p1':'SVM · C=0.1','svm_c_0p3':'SVM · C=0.3','mlp_width_64':'MLP · width 64','mlp_width_128':'MLP · width 128','mlp_width_256':'MLP · width 256'}
PROFILE_SHA='35c6c782dfba0889bce1b081c10ebdf44f86944963c27121fd978ebd6d959e82'
SCHEDULER_SHA='c133cf3d28132fe4bf7e2c1e5bd2d8a187ce04744a0f321800dbf0bc309bfbde'

def pretty(s):
    return MODEL_NAMES.get(str(s), str(s).replace('_',' '))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def path_for(key):
    return RESULTS / SOURCE.get(key, key)

@lru_cache(maxsize=48)
def load_json(key):
    return json.loads(path_for(key).read_text(encoding='utf-8'))

@lru_cache(maxsize=48)
def _csv(key):
    return pd.read_csv(path_for(key), low_memory=False)

def csv(key):
    return _csv(key).copy()

def truth(series):
    return series.astype(str).str.strip().str.lower().isin(['true','1','1.0','pass','passed'])

def check_frozen():
    return (sha(path_for('profiles')) == PROFILE_SHA and
            sha(ROOT/'cpu_dashboard/scheduler_v2.py') == SCHEDULER_SHA and
            load_json('prospective')['profile_sha256'] == PROFILE_SHA)

def parity_table():
    return pd.DataFrame([{'model':m,'backend':b,'records':p[b]['records'],
                         'matched':p[b]['matched'],'mismatches':p[b]['mismatches'],
                         'status':p[b]['status'],
                         'agreement_pct':100*p[b]['matched']/p[b]['records']}
                        for m,p in load_json('parity')['results'].items()
                        for b in ('wasmtime','docker')])

def formal_lr_tables():
    """Earlier formal campaigns are separate from the corrected serving protocol."""
    v3=[]; low=[]
    for path in sorted((RESULTS/W1/'formal-workloads').rglob('statistical_summary.json')):
        d=json.loads(path.read_text(encoding='utf-8'))
        if 'offered_rps' in d:
            for k,v in d['metrics'].items():
                t=v['student_t'];b=v['run_cluster_bootstrap']
                v3.append({'model':d['model'],'backend':d['backend'],'offered_rps':d['offered_rps'],'repetitions':d['repetitions'],'metric':k,'mean':t['mean'],'ci_lower':t['lower'],'ci_upper':t['upper'],'student_t_relative_pct':100*t['relative_halfwidth'],'bootstrap_relative_pct':100*b['relative_halfwidth'],'precision_accepted':v['precision_accepted'],'full_wp1_accepted':d['full_wp1_accepted']})
        else:
            for k,v in d['metrics'].items():
                low.append({'backend':d['backend'],'outer_runs':d['outer_runs'],'inner_replays_per_outer':d['inner_replays_per_outer'],'total_requests':d['total_requests'],'metric':k,**v})
    return pd.DataFrame(v3),pd.DataFrame(low)


def jit_table():
    return pd.DataFrame([{'model':m,'mode':mode,'metric':metric,**stat}
      for m,c in load_json('jit_aot')['comparison'].items()
      for mode,metrics in c['modes'].items() for metric,stat in metrics.items()])

def helper_table():
    return pd.DataFrame([{'image':name, 'repetitions':len(v['repetitions']),
       'application_pss_mib':v['application_mean_pss_mib'],
       'measured_shim_pss_mib':v['measured_shim_mean_pss_mib'],
       'shim_measurements':sum(bool(x['shim_pss_measurable']) for x in v['repetitions'])}
       for name,v in load_json('helper')['images'].items()])

def cold_table(direct=False):
    if direct:
        return pd.DataFrame([{'model':m,'tenants':int(n),'backend':b,'metric':k,**v}
         for m,models in load_json('cold_direct')['results'].items() for n,levels in models.items()
         for b,metrics in levels.items() for k,v in metrics.items()])
    return pd.DataFrame([{'backend':b,'metric':k,**v}
        for b,metrics in load_json('cold_corrected')['statistics'].items() for k,v in metrics.items()])

def warm_table():
    a=load_json('warm_single'); b=load_json('warm_batched')
    return pd.DataFrame([{'measurement':'Wasmtime single Store+Instance',**a['wasmtime_warm_admission']},
                         {'measurement':'Wasmtime batched Store+Instance',**b['wasmtime_warm_admission_batched']},
                         {'measurement':'Docker precreated start (preserved)',**a['docker_warm_start']}])

def kernel_table():
    rows=[]
    for key in ('kernel_lr','kernel_rf'):
        d=load_json(key)
        for k,v in d.items():
            if k.endswith('_statistics'):
                rows.append({'model':d['model'],'measurement':k.removesuffix('_ns_per_inference_statistics'),**v})
    return pd.DataFrame(rows)

def original_density_trials(model):
    folder = 'campaigns/wp2_lr_controlled_density_20261121/trials.csv' if model=='logistic_regression' else f'campaigns/wp2_six_models_controlled_density_20261121/{model}/trials.csv'
    return csv(W2+'/'+folder)

def onboarding_table():
    return pd.concat([csv('onboarding'),csv('onboarding_lr')],ignore_index=True)

def policy_table():
    d=csv('policies'); d['accuracy_pct']=100*d.correct_decisions/d.scenarios
    d['regret_n']=d.policy.map(csv('policy_comparisons').groupby('policy').latency_regret_pct.count())
    d['throughput_regret_n']=d.policy.map(csv('policy_comparisons').groupby('policy').throughput_regret_pct.count())
    return d

def ablation_table():
    d=csv('ablation'); d['accuracy_pct']=d.decision_accuracy_pct
    d['regret_n']=[csv(W6+'/heldout/'+('policy_comparison_final' if k=='Full COMET' else 'ablation/'+k)+'/POLICY_COMPARISONS.csv').query("policy == 'COMET'").latency_regret_pct.count() for k in d.policy]
    return d

def condition_runs(key):
    d=load_json(key)
    return pd.DataFrame([{'model':c['model'],'backend':c['backend'],'tenants':c['physical_tenants'],'offered_rps':c['offered_rps'],**{k:v for k,v in r.items() if not isinstance(v,(dict,list))}}
                          for c in d['results'] for r in c['runs']])

def memory_runs():
    rows=[]
    for c in load_json('memory_recovery')['results']:
        for r in c['runs']:
            rows.append({'model':c['model'],'backend':c['backend'],'tenants':c['physical_tenants'],'offered_rps':c['offered_rps'],'repetition':r['repetition'],'before_pss_mib':r['before']['application_pss_mib'],'after_pss_mib':r['after']['application_pss_mib'],'pss_mib':r['pss_mib'],'correctness_pass':r['correctness_pass']})
    return pd.DataFrame(rows)

def mixed_streams():
    return pd.DataFrame([{'repetition':r['repetition'],'phase':p['phase'],**v} for r in load_json('mixed_runs')['results'] for p in r['phases'] for v in p['streams']])

def profile_anchors(model):
    p=load_json('profiles')['profiles'][model]
    memory=pd.DataFrame([{'backend':b,'tenants':int(n),'pss_mib':v['mean_mib'],'precision_ok':v['precision_ok']} for b,prof in p.items() for n,v in prof['memory_by_tenant'].items()])
    serving=pd.DataFrame([{'backend':b,'tenants':int(n),'offered_rps':int(r),'p95_ms':v['p95_ms'],'error_rate':v['error_rate'],'completion_rate':v['completion_rate'],'precision_ok':v['precision_ok'],'p95_precision_ok':v['p95_precision_ok']} for b,prof in p.items() for n,curve in prof['tenant_conditioned_serving'].items() for r,v in curve.items()])
    return memory,serving

def phase_precision():
    return pd.DataFrame([{'phase':int(p),'metric':m,**v} for p,metrics in load_json('mixed_runs')['precision'].items() for m,v in metrics.items()])

def precision_inventory():
    checks=[]
    def add(label,d,col,unit):
        checks.append({'campaign':label,'accepted':int(truth(d[col]).sum()),'recorded':len(d),'unit':unit,'metric_field':col})
    add('WP1 RF/SVM parity conditions',csv('rf_svm'),'precision_pass','conditions')
    add('WP2 seven-model controlled PSS',csv('density98'),'precision_met','conditions')
    add('WP2 JIT/AOT sensitivity metrics',jit_table(),'precision_2_5pct_accepted','metrics')
    add('WP3 corrected cold deployment',cold_table(),'accepted','metrics')
    add('WP3 direct HTTP readiness',cold_table(True),'accepted','metrics')
    add('WP3 warm admission evidence',warm_table(),'precision_2_5_pct_accepted','metrics')
    add('WP3 LR/RF batched primitive timings',kernel_table(),'precision_2_5_pct_accepted','metrics')
    add('WP4 scaled serving combined',csv('scaled_serving'),'all_precision_ok','conditions')
    add('WP4 scaled serving P95',csv('scaled_serving'),'P95_ms_precision_ok','conditions')
    add('WP4 scaled density',csv('scaled_density'),'precision_pass','conditions')
    b=csv('scaled_batched'); b=pd.concat([b[['native_precision']].rename(columns={'native_precision':'pass'}),b[['wasmtime_precision']].rename(columns={'wasmtime_precision':'pass'})]);add('WP4 batched compute',b,'pass','backend/model metrics')
    add('WP4 request-path components',csv('scaled_path'),'accepted','components')
    add('WP5 RF100 tenant profiling',csv('rf100'),'overall_precision_pass','conditions')
    add('WP5 interpolation validation',csv('interpolation'),'actual_overall_precision_pass','conditions')
    add('WP6 sparse onboarding',onboarding_table(),'precision_ok','conditions')
    h=csv('heldout');add('WP6 held-out combined',h,'precision_ok','conditions');add('WP6 held-out P95',h,'p95_precision_ok','conditions');add('WP6 memory recovery',h,'memory_precision_ok','conditions')
    add('WP6 mixed phase metrics',phase_precision(),'precision_ok','metrics')
    out=pd.DataFrame(checks);out['not accepted']=out.recorded-out.accepted
    return out
