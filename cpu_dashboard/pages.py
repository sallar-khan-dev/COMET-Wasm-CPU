"""Dedicated WP pages; archived measurements, not cloud benchmarks."""
from dataclasses import asdict
import contextlib
import io
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from cpu_dashboard import research_data as rd
from cpu_dashboard import ui as u
from cpu_dashboard.scheduler_v2 import decide


def overview():
    p=rd.policy_table();c=p[p.policy=='COMET'].iloc[0]; h=rd.load_json('heldout_summary'); m=rd.csv('mixed'); s=rd.load_json('final_summary');b=rd.load_json('boundary_summary')
    st.markdown('<div class="hero"><div class="hero-kicker">RESEARCH OBSERVATORY / CPU EDITION / V2</div><h1>COMET-Wasm-CPU</h1><p>Density-aware backend selection and constraint-driven admission for multi-tenant machine learning inference.</p><div class="hero-note">Experimental evidence · 1 December 2026 &nbsp; / &nbsp; Frozen scheduler and held-out profiles</div></div>',unsafe_allow_html=True)
    u.kpis([('Admission correctness',f'{c.accuracy_pct:.2f}%'),('Held-out scenarios',int(c.scenarios)),('Conditional latency regret',f'{c.mean_latency_regret_pct:.3f}%'),('Mixed request completion',f'{100*m.completion_rate.mean():.0f}%')])
    u.kpis([('Seven-model parity',str(rd.load_json('parity')['model_count'])+' model families'),('Scaled variants',b['scaled_models']),('Held-out serving repetitions',f"{h['total_repetitions']:,}"),('Memory recovery repetitions',f"{s['memory_recovery']['repetitions']:,}")])
    st.subheader('From characterization to admission')
    cols=st.columns(4)
    cards=[('01','Characterize','Matched CPU resources, model equivalence, memory density and service costs.'),('02','Predict','Frozen workload profiles; interpolate only within characterized operating ranges.'),('03','Admit','Feasibility first: memory, P95 SLA, capacity, errors, completion and correctness.'),('04','Serve or reject','Minimum predicted application PSS among feasible backends; immutable tenant routes.')]
    for col,(n,t,v) in zip(cols,cards):
        col.markdown(f'<div class="stage"><span>{n}</span><h4>{t}</h4><p>{v}</p></div>',unsafe_allow_html=True)
    st.caption('Production targets: embedded Wasmtime and Docker. Native CPU execution is an attribution control, not a third backend. No live migration or GPU placement.')
    u.policy_plots(p,'overview')
    st.subheader('Research conclusions')
    a,b=st.columns(2)
    a.info('Density-aware memory estimation is the strongest demonstrated component: +13.89 percentage points in admission correctness relative to its ablation.')
    b.warning('No measured compute-driven crossover. The constrained mixed phase exceeded the application-memory budget in all 20 repetitions. Both limitations are retained.')
    st.subheader('Evidence coverage')
    cov=u.coverage();cov['size_MiB']=(cov.pop('bytes')/1024**2).round(2)
    u.table(cov,'evidence coverage','overview_cov')
    st.caption(f'{len(u.inventory()):,} retained result and report files. The evidence library includes historical checkpoints and diagnostics as well as corrected final results; raw request logs removed during repository curation are not included.')
    st.markdown('**Interpretation:** the app executes admission decisions on frozen profiles. All latency, memory, correctness and throughput measurements are archived HPC observations, not measurements from Streamlit hosting.')


def wp1():
    u.section('INFERENCE PERFORMANCE & CORRECTNESS','Serving parity and matched resources','Model equivalence, corrected open-loop inference, native attribution and reconciliation.')
    view=st.radio('Analysis view',['Model equivalence','Serving and parity','Formal campaign history','Native and resource attribution','Integrated evidence'],horizontal=True,key='wp1view')
    if view=='Model equivalence':
        d=rd.parity_table(); u.kpis([('Model families',d.model.nunique()),('Backend/model pairs',len(d)),('Reference records per backend',f"{d[d.backend=='wasmtime'].records.sum():,}"),('Mismatches',int(d.mismatches.sum()))])
        q=d.assign(workload=d.model.map(rd.pretty));u.chart(u.bar(q,'workload','agreement_pct','backend',barmode='group',hover_data=['matched','records','mismatches']),'Agreement with golden references','wp1_agreement','Agreement (%)')
        u.table(d,'seven-model parity');st.caption('Historical V2 golden-reference equivalence, not predictive accuracy against clinical/class labels. K-means is compared with exported centroid assignments. This is not the final scheduler supported model set.');u.source('parity')
    elif view=='Serving and parity':
        st.subheader('Corrected RF/SVM parity conditions')
        d=rd.csv('rf_svm');q,m=u.model_filter(d,'w1parity');metric=st.selectbox('Performance measure',['P95 latency','P50 latency','P99 latency','Achieved request rate','Success rate'],key='wp1_metric')
        v,err,unit={'P95 latency':('mean_p95_ms','t_ci_halfwidth_p95_ms','Milliseconds'),'P50 latency':('mean_p50_ms','t_ci_halfwidth_p50_ms','Milliseconds'),'P99 latency':('mean_p99_ms','t_ci_halfwidth_p99_ms','Milliseconds'),'Achieved request rate':('mean_achieved_rps',None,'Requests/s'),'Success rate':('success_rate',None,'Fraction')}[metric]
        u.chart(u.bar(q,'mode',v,'backend',barmode='group',error_y=err,hover_data=['n','precision_pass']),'RF/SVM parity · '+metric,'wp1_parity',unit);u.table(q,'RF SVM conditions');u.source('rf_svm')
        with st.expander('Individual parity repetitions and statistical precision'):
            runs=rd.csv('rf_svm_runs');runs=runs[runs.model==m];cond=st.selectbox('Condition',runs.condition.unique().tolist(),key='wp1_rep_cond');runs=runs[runs.condition==cond];u.chart(u.line(runs,'rep','p95_ms','backend'),'Per-repetition P95','wp1_rep','Milliseconds');u.table(runs,'RF SVM repetition data');u.table(rd.csv('rf_svm_precision').query('condition == @cond'),'parity precision by metric')
        st.subheader('Matched service conditions and capacity')
        d,m=u.model_filter(rd.csv('serving_foundation'),'wp1_service');met=st.selectbox('Reported metric',['mean_p95_ms','mean_p99_ms','mean_loadgen_cpu_pct','losses'],key='wp1serv_metric');u.chart(u.line(d,'offered_rps',met,hover_data=['repetitions','precision_decision']),'Corrected serving summary · '+met,'wp1_service');u.table(d,'matched serving conditions');u.source('serving_foundation')
        st.subheader('Earlier corrected matched capacity experiment')
        d,m=u.model_filter(rd.csv('matched_capacity'),'wp1_capacity');metric=st.selectbox('Capacity metric',['achieved_goodput_rps','p95_ms','p99_ms','sched_p95_ms','loadgen_cpu_pct','gateway_cpu_pct','docker_cpu_pct','drops','timeouts'],key='wp1cap_metric');u.chart(u.scatter(d,'offered_rps',metric,'backend',hover_data=['repeat','success','offered','correctness_pass']),'Recorded capacity repetitions · '+metric,'wp1_capacity');u.table(d,'corrected capacity repetitions');st.caption('Each point is a recorded repetition, not a newly inferred sustainable rate. Compare within this campaign; resource and protocol changes preclude pooling with later campaigns.');u.source('matched_capacity')
    elif view=='Formal campaign history':
        st.subheader('Earlier formal LR serving campaigns')
        d,low=rd.formal_lr_tables();metric=st.selectbox('Recorded LR metric',d.metric.unique().tolist(),index=list(d.metric.unique()).index('p95_ms'),key='wp1_formal_metric');q=d[d.metric==metric].copy();q['ci_plus']=q.ci_upper-q['mean'];q['ci_minus']=q['mean']-q.ci_lower;u.chart(u.line(q,'offered_rps','mean',error_y='ci_plus',error_y_minus='ci_minus',hover_data=['repetitions','precision_accepted','full_wp1_accepted']),'Earlier formal LR V3 · '+metric,'wp1_formal','Requests/s' if metric=='throughput_rps' else 'Milliseconds');u.table(d,'historical formal LR conditions and precision');st.caption('These earlier formal measurements preserve outstanding acceptance gates; they are not pooled with corrected V2 serving measurements.')
        st.subheader('Earlier LR 25-RPS timing summaries');metric=st.selectbox('Timing measure',low.metric.unique().tolist(),key='wp1_lr25_metric');q=low[low.metric==metric].copy();q['ci_plus']=q.ci95_upper_ms-q.mean_ms;q['ci_minus']=q.mean_ms-q.ci95_lower_ms;u.chart(u.bar(q,'backend','mean_ms','backend',error_y='ci_plus',error_y_minus='ci_minus'),'Recorded LR 25-RPS timing','wp1_lr25','Milliseconds');u.table(low,'LR 25-RPS statistics');st.caption('Archived earlier protocol, 20 outer runs per backend. Timing spans are not interchangeable with later request-path measurements.')
        st.subheader('Five-model formal campaign review');r=rd.load_json(rd.W1+'/campaigns/wp1_five_model_formal/20261113_recovery_prepare_3/FIVE_MODEL_FINAL_REVIEW.json');u.kpis([('Collected conditions',f"{r['completed_cells']}/{r['expected_cells']}"),('Independent runs',r['completed_independent_runs']),('Precision and correctness passed',r['precision_and_correctness_passed'])]);st.warning('Data collected; acceptance review remained pending in this dated report. Individual unretained request logs are not recreated.');u.table(pd.DataFrame({'Unmet condition':r['unmet_cells']}),'five-model unmet conditions');st.json(r,expanded=False)
    elif view=='Native and resource attribution':
        d=rd.csv('native');metric=st.selectbox('Native/common-ingress timing span',[c for c in d.columns if c.endswith('_mean_ms') or c.endswith('_p95_ms')],key='native_metric');u.chart(u.scatter(d,'rps',metric,'backend',hover_data=['repeat','successful_records','unsuccessful_records']),'Native attribution · '+metric,'wp1native','Milliseconds');u.table(d,'native attribution measurements');u.source('native')
        st.subheader('Native statistical report');st.json(rd.load_json('native_precision'),expanded=False)
        st.subheader('Resource parity and fairness');d=rd.csv('fairness');d,m=u.model_filter(d,'wp1_fair');met=st.selectbox('Metric',['mean_p95_ms','mean_p99_ms','mean_gateway_cpu_pct','mean_client_cpu_pct','gateway_max_threads_max','docker_max_threads_max','lost_requests'],key='wp1fair_metric');u.chart(u.line(d,'rps',met),'Recorded resource and serving conditions · '+met,'wp1_fairness');u.table(d,'resource parity');u.source('fairness');st.caption('Native processes are used for attribution, not production admission. Thread counts, CPU affinity and losses are evidence fields rather than assumed parity.')
    else:
        g=rd.load_json('gate');st.info('Final integrated evidence is a candidate for academic review, not formal sign-off. Earlier checkpoints are retained for context.');u.kpis([('Recorded integrated serving repetitions',g['WP1']['90_repetitions']),('Integrated conditions',g['WP1']['conditions']),('Recorded losses',g['WP1']['losses'])]);u.table(rd.csv('checks'),'integrated evidence checks');u.source('checks');st.json(g,expanded=False)


def wp2():
    u.section('MEMORY FOOTPRINT & TENANT DENSITY','Memory density and process attribution','Controlled tenant scaling, PSS/RSS/private memory, JIT/AOT sensitivity and the limits of helper attribution.')
    view=st.radio('Analysis view',['Seven-model density','Memory attribution','JIT / AOT sensitivity'],horizontal=True,key='wp2view')
    if view=='Seven-model density':
        d=rd.csv('density98');u.kpis([('Models',d.model.nunique()),('Conditions',len(d)),('Measured repetitions',f'{int(d.repetitions.sum()):,}'),('Precision accepted',f"{rd.truth(d.precision_met).sum()}/{len(d)}")]);q,m=u.model_filter(d,'wp2density');q=u.rel_ci(q,'mean_pss_mib','student_t_pct');u.chart(u.line(q,'tenants','mean_pss_mib',error_y='ci_halfwidth',hover_data=['repetitions','precision_met','bootstrap_pct']),'Controlled density · mean application PSS','wp2_density','MiB');u.table(q,'controlled PSS conditions');u.source('density98')
        comp=rd.csv('density_comparison');comp=comp[comp.model==m];u.chart(u.line(comp,'tenants','wasm_to_docker_application_pss_ratio',None),'Wasmtime / Docker application PSS ratio','wp2ratio','Ratio');u.table(comp,'application memory comparison')
        st.subheader('Per-repetition RSS, PSS and private memory');raw=rd.original_density_trials(m);metric=st.selectbox('Memory statistic',['pss_mib','rss_mib','private_mib','total_threads','max_threads'],key='wp2rawmetric');n=st.selectbox('Physical tenants',sorted(raw.tenants.unique().tolist()),key='wp2rawn');r=raw[raw.tenants==n];u.chart(u.line(r,'rep',metric),'Raw density measurements · '+metric,'wp2raw');u.table(r,'selected density repetitions');st.caption('Original controlled application scope; no claim that these values equal later common-ingress PSS or whole-system memory.')
        with st.expander('Density precision by metric'):
            p=rd.csv('density_precision');u.generic_table(p,'wp2_metric_precision')
    elif view=='Memory attribution':
        d,m=u.model_filter(rd.csv('memory_integrated'),'wp2integrated');u.chart(u.line(d,'tenants','application_pss_mib',hover_data=['raw_n','precision_accepted']),'Reconciled application PSS evidence','wp2integrated','MiB');u.table(d,'integrated PSS');u.source('memory_integrated')
        d=rd.csv('memory_attribution');metric=st.selectbox('Attribution metric',d.metric.unique().tolist(),key='attrib_metric');q=d[d.metric==metric];u.chart(u.bar(q,'mode','mean_kib','mode',error_y='student_t_95_halfwidth_kib',hover_data=['n','precision_pass']),'Measured staged memory components','wp2attrib','KiB');u.table(d,'staged component precision')
        st.subheader('Staged engine, module and instance PSS');stages=rd.csv('memory_stages');u.generic_table(stages,'wp2_stages')
        st.subheader('Docker helper attribution');u.table(rd.helper_table(),'Docker helper PSS');st.warning('Per-container shim PSS was unavailable because of host permission limits; it is missing, not zero. Shared Docker daemon changes cannot safely be assigned to one tenant.');u.source('helper')
    else:
        d=rd.jit_table();j=rd.load_json('jit_aot');metric=st.selectbox('JIT/AOT measure',d.metric.unique().tolist(),key='jit_metric');q=d[d.metric==metric];u.chart(u.bar(q,'model','mean','mode',barmode='group',error_y='CI95_halfwidth',hover_data=['n','CI95_relative_halfwidth_pct','precision_2_5pct_accepted']),'Matched JIT/AOT · '+metric,'wp2jit','Nanoseconds' if metric.endswith('_ns') else 'MiB');u.table(d,'JIT AOT precision');st.markdown('**Frozen serving mode:** '+str(j['selected_mode']).upper());st.write(j.get('deployment_choice_reason',''));st.caption('Fresh-process two-instance sensitivity study. This is not an end-to-end AOT throughput benchmark. Individual nonaccepted precision metrics remain visible.');u.source('jit_aot')


def wp3():
    u.section('STARTUP & EXECUTION LATENCY','Startup, admission and service timing','Deployment readiness and warm admission are separate concepts; compute attribution is distinct from end-to-end P95.')
    view=st.radio('Analysis view',['Cold readiness','Warm admission','Batched computation','Request path and overhead'],horizontal=True,key='wp3view')
    if view=='Cold readiness':
        d=rd.cold_table();st.subheader('Corrected symmetric common-ingress cold deployment');u.chart(u.bar(d,'metric','mean_ms','backend',barmode='group',hover_data=['n','student_t_pct','bootstrap_pct','accepted']),'Health readiness and first valid response','wp3cold','Milliseconds');u.table(d,'corrected common ingress cold precision');u.source('cold_corrected');st.caption(rd.load_json('cold_corrected')['correction'])
        st.subheader('Seven-model direct endpoint readiness');d,m=u.model_filter(rd.cold_table(True),'wp3direct');d,metric=u.select_filter(d,'metric','Readiness measure','wp3ready_metric');d=u.rel_ci(d,'mean_ms','student_t_pct');u.chart(u.line(d,'tenants','mean_ms',error_y='ci_halfwidth',hover_data=['n','accepted','bootstrap_pct']),'Direct endpoint startup · '+metric,'wp3direct','Milliseconds');u.table(d,'direct endpoint cold readiness');st.caption('Direct endpoint diagnostic, not equivalent to common-ingress cold deployment. Do not combine these results into one startup claim.');u.source('cold_direct')
        with st.expander('Direct readiness repetitions'):u.generic_table(rd.csv('cold_direct_trials').query('model == @m'),'wp3cold_trials')
    elif view=='Warm admission':
        d=rd.warm_table();d=u.rel_ci(d,'mean_ms','student_t_95_relative_half_width_pct');f=u.bar(d,'measurement','mean_ms','measurement',error_y='ci_halfwidth',hover_data=['n','precision_2_5_pct_accepted']);f.update_yaxes(type='log');u.chart(f,'Warm admission evidence (log scale)','wp3warm','Milliseconds');u.table(d,'warm admission precision');st.warning('Batched Wasmtime Store+Instance and precreated Docker start have different semantics. The batched Wasmtime relative CI is above 2.5%; preserved Docker evidence is not a rerun. These are not symmetric cold-service timings.');u.source('warm_batched')
    elif view=='Batched computation':
        d=rd.kernel_table();q,m=u.model_filter(d,'wp3kernel');q=u.rel_ci(q,'mean_ns','student_t_relative_half_width_pct');u.chart(u.bar(q,'measurement','mean_ns','measurement',error_y='ci_halfwidth',hover_data=['n','precision_2_5_pct_accepted']),'Batched native and Wasm primitive timings','wp3kernel','Nanoseconds per inference');u.table(d,'LR RF primitive statistics');st.caption('Guest-call estimate by subtraction includes host-to-guest call overhead; it is not pure Wasm computation. Evidence covers LR and RF here. The nine scaled configurations are in Compute scaling & resource boundaries.')
        st.subheader('Independent outer repetitions');rec=rd.load_json('kernel_'+m);keys=[k for k,v in rec.items() if isinstance(v,list) and 'ns_per_inference' in k];k=st.selectbox('Primitive',keys,key='wp3kernel_primitive');rr=pd.DataFrame({'repetition':range(1,len(rec[k])+1),'ns_per_inference':rec[k]});u.chart(u.line(rr,'repetition','ns_per_inference',None),'Recorded primitive repetitions','wp3kernel_rep','Nanoseconds');u.table(rr,'primitive repetitions');u.source('kernel_'+m)
        with st.expander('Host-copy timing and precision'):st.json(rd.load_json('host_copy'),expanded=False);u.source('host_copy')
    else:
        d,m=u.model_filter(rd.csv('service_cost'),'wp3service');d,r=u.select_filter(d,'offered_rps','Offered RPS','wp3service_rate');d,q=u.select_filter(d,'quantile','Timing quantile','wp3service_q','p95');u.chart(u.bar(d,'metric','mean_ms','backend',barmode='group',hover_data=[c for c in ('student_t_ci_pct','bootstrap_ci_pct','precision_accepted') if c in d]),'Recorded service timing spans · '+q,'wp3service','Milliseconds');u.table(d,'service timing spans');u.source('service_cost');st.caption('Timing spans may be nested or overlap; do not sum them as independent costs or equate their means to end-to-end P95.')
        d,m=u.model_filter(rd.csv('service_decomposition'),'wp3dec');u.chart(u.bar(d,'component','mean_ns','backend',barmode='group'),'Measured request-path components','wp3dec','Nanoseconds');u.table(d,'service decomposition');u.source('service_decomposition')
        with st.expander('Timing precision report'):u.generic_table(rd.csv('timing_precision'),'wp3_precision_details')


def wp4():
    u.section('COMPUTE SCALING & RESOURCE BOUNDARIES','Compute and memory boundary','Nine workload variants across random forest, SVM and MLP. Native timing provides compute attribution.')
    s=rd.load_json('boundary_summary');u.kpis([('Scaled variants',s['scaled_models']),('Matched latency comparisons',s['matched_latency_comparisons']),('Wasmtime lower observed P95',s['wasmtime_lower_observed_p95']),('Docker lower observed P95',s['docker_lower_observed_p95'])]);st.warning('No empirical compute-driven P95 crossover was observed. Illustrative boundary calculations must not be presented as validated scheduler switching thresholds.')
    view=st.radio('Analysis view',['Serving and latency','Scaled density','Batched compute','Request path and boundary'],horizontal=True,key='wp4view')
    if view=='Serving and latency':
        d,m=u.model_filter(rd.csv('scaled_serving'),'wp4serving');met=st.selectbox('Latency percentile',['P50_ms','P95_ms','P99_ms'],index=1,key='wp4latency');d=u.rel_ci(d,met,met+'_ci_pct');u.chart(u.line(d,'offered_rps',met,error_y='ci_halfwidth',hover_data=['repetitions',met+'_precision_ok','all_precision_ok','lost_requests']),'Scaled serving · '+met,'wp4serving','Milliseconds');u.table(d,'scaled serving precision');u.source('scaled_serving')
        with st.expander('All 54 scaled serving conditions'):u.generic_table(rd.csv('scaled_serving'),'wp4allserving')
    elif view=='Scaled density':
        d=rd.csv('scaled_density');u.kpis([('Density conditions',len(d)),('Total repetitions',int(d.repetitions.sum())),('Precision accepted',int(rd.truth(d.precision_pass).sum()))]);d,m=u.model_filter(d,'wp4density');d=u.rel_ci(d,'mean_pss_mib','student_t_ci_pct');u.chart(u.line(d,'tenants','mean_pss_mib',error_y='ci_halfwidth',hover_data=['repetitions','precision_pass','bootstrap_ci_pct']),'Scaled application PSS','wp4density','MiB');u.table(d,'scaled density conditions');u.source('scaled_density')
        p=rd.csv(rd.W4+'/wp4_scaled_controlled_density/'+m+'/trials.csv');n=st.selectbox('Physical tenants',sorted(p.tenants.unique().tolist()),key='wp4_density_n');metric=st.selectbox('Measured component',['pss_mib','rss_mib','private_mib','shared_mib','gateway_pss_mib','backend_pss_mib','docker_helper_pss_mib'],key='wp4_density_rawmetric');p=p[p.tenants==n];u.chart(u.line(p,'rep',metric),'Scaled density repetition evidence','wp4density_raw','MiB');u.table(p,'scaled density repetitions');st.caption('Separate helper attribution may be absent. Application PSS is not whole-system PSS or a peak measure.')
    elif view=='Batched compute':
        d=rd.csv('scaled_batched');long=pd.concat([d[['model','repetitions','native_us','native_t_ci_pct','native_precision']].rename(columns={'native_us':'mean_us','native_t_ci_pct':'relative_ci','native_precision':'precision_ok'}).assign(backend='native'),d[['model','repetitions','wasmtime_us','wasmtime_t_ci_pct','wasmtime_precision']].rename(columns={'wasmtime_us':'mean_us','wasmtime_t_ci_pct':'relative_ci','wasmtime_precision':'precision_ok'}).assign(backend='wasmtime')],ignore_index=True);long=u.rel_ci(long,'mean_us','relative_ci');u.chart(u.bar(long,'model','mean_us','backend',barmode='group',error_y='ci_halfwidth',hover_data=['precision_ok','repetitions']),'Batched kernel comparison','wp4batch','Microseconds per inference');u.table(d,'nine scaled batched configurations');u.source('scaled_batched');st.caption('Typed Wasmtime calls include host-call overhead. Native timing is not Docker end-to-end inference. All failed precision flags are retained.')
    else:
        d,m=u.model_filter(rd.csv('scaled_path'),'wp4path');d,r=u.select_filter(d,'offered_rps','Offered RPS','wp4path_rate');d=u.rel_ci(d,'mean_ns','ci95_pct');u.chart(u.bar(d,'component','mean_ns','backend',barmode='group',error_y='ci_halfwidth',hover_data=['accepted','coverage_ok','n']),'Backend-specific request path','wp4path','Nanoseconds');u.table(d,'scaled request path components');u.source('scaled_path')
        st.subheader('Final compute/service boundary');q=rd.csv('boundary');u.table(q[q.model==m],'final compute boundary');u.source('boundary');q=rd.csv('boundary_memory');u.table(q[q.model==m],'measured memory boundary');u.source('boundary_memory');st.caption('Memory and serving experiments are distinct conditions. No interpolation or native timing is used to manufacture a Docker advantage.')
        with st.expander('Boundary summary and record limitations'):st.json(s,expanded=False)


def wp5():
    u.section('PREDICTIVE PROFILING & POLICY VALIDATION','Frozen profiles and admission logic','RF-100 development profiling, memory interpolation, validation, and functional integration. Final held-out onboarding is separate.')
    view=st.radio('Analysis view',['Memory model','RF-100 development','Interpolation validation','Frozen policy and integration'],horizontal=True,key='wp5view')
    if view=='Memory model':
        d,m=u.model_filter(rd.csv('memory_model'),'wp5memory');u.chart(u.scatter(d,'tenants','pss_mib','backend',symbol='interpolated',hover_data=['anchor_precision_ok']),'Density-dependent memory model','wp5memory','Application PSS (MiB)');u.table(d,'memory model anchors and interpolation');u.source('memory_model');st.caption('Interpolated rows are estimates, not additional measurements. Do not extrapolate.')
    elif view=='RF-100 development':
        d=rd.csv('rf100');u.kpis([('Conditions',len(d)),('Repetitions',int(d.repetitions.sum())),('Combined precision',f'{int(rd.truth(d.overall_precision_pass).sum())}/{len(d)}'),('Correctness passed',f'{int(rd.truth(d.correctness_pass).sum())}/{len(d)}')]);n=st.selectbox('Physical tenants',sorted(d.tenants.unique().tolist()),key='wp5rf_n');q=d[d.tenants==n];met=st.selectbox('Metric',['P50_ms','P95_ms','P99_ms','goodput_rps'],index=1,key='wp5rf_met');u.chart(u.line(q,'offered_rps',met+'_mean',error_y=met+'_ci95',hover_data=['repetitions','overall_precision_pass']),'RF-100 tenant-conditioned profiling','wp5rf');u.table(q,'RF100 development results');u.source('rf100');st.subheader('RF-100 request path');path=rd.csv('rf100_path');q=path[path.tenants==n];q,r=u.select_filter(q,'offered_rps','Offered RPS','wp5rf_pathrate');u.chart(u.bar(q,'component','mean_ns','backend',barmode='group',error_y='ci95_halfwidth_ns',hover_data=['precision_ok','coverage_ok']),'RF-100 request path','wp5rf_path','Nanoseconds');u.table(q,'RF100 service cost')
    elif view=='Interpolation validation':
        d=rd.csv('interpolation');u.kpis([('Held-out development points',len(d)),('Measured repetitions',int(d.repetitions.sum())),('Overall precision',f"{int(rd.truth(d.actual_overall_precision_pass).sum())}/{len(d)}"),('P95 underestimates',int(rd.truth(d.underestimated).sum()))]);u.prediction_plot(d,'actual_p95_ms','predicted_p95_ms','Development predicted versus measured P95','wp5interp');q=d.assign(operating_point=d.tenants.astype(str)+' tenants / '+d.offered_rps.astype(str)+' RPS');u.chart(u.bar(q,'operating_point','signed_deviation_pct','backend',barmode='group',hover_data=['actual_p95_precision_pass']),'Signed P95 deviation (recorded convention)','wp5interperr','Percent');u.table(d,'RF100 interpolation validation');u.source('interpolation');st.caption('The correction factor is calibrated using development data. Its transfer to the held-out models is not proof of calibration on those models.')
    else:
        cov=rd.load_json('profile_coverage');d=pd.DataFrame([{'model':m,'backend':b,**v} for m,backends in cov.items() for b,v in backends.items()]);u.table(d,'development profile coverage');st.caption('Development checkpoint predates final onboarding; zero serving anchors for a model during development do not imply absence from the final sparse profiles.')
        d=rd.load_json('live_integration');rows=[]
        for c in d['results']:
            ps=c['predictions'];rows.append({'backend':c['backend'],'route_cached':c['admission']['route_cached'],'matched_predictions':sum(p['expected']==p['actual'] and p['served_backend']==c['backend'] for p in ps),'requests':len(ps)})
        u.table(pd.DataFrame(rows),'functional integration predictions');st.caption('Archived live functional scheduler-to-ingress integration; not a new performance experiment.');u.source('live_integration')
        st.subheader('Frozen profile schema and checkpoint');st.json(rd.load_json('profile_schema'),expanded=False);st.json(rd.load_json('checkpoint'),expanded=False);u.source('checkpoint');st.info('The full admission laboratory uses the actual frozen decision function on final sparse profiles. New workloads must first be characterized within the supported profile schema.')


def wp6_onboarding():
    d=rd.onboarding_table();u.kpis([('Onboarded models',d.model.nunique()),('Conditions',len(d)),('Serving repetitions',f'{int(d.repetitions.sum()):,}'),('Combined precision',f'{int(rd.truth(d.precision_ok).sum())}/{len(d)}')]);d,m=u.model_filter(d,'wp6onboard');n=st.selectbox('Physical tenants',sorted(d.tenants.unique().tolist()),key='wp6onboardn');q=d[d.tenants==n];met=st.selectbox('Measured metric',['P50_ms','P95_ms','P99_ms','goodput_rps','completion_rate'],index=1,key='wp6onboardmetric');u.chart(u.line(q,'offered_rps',met+'_mean',error_y=met+'_ci95_halfwidth',hover_data=['repetitions','precision_ok','correctness_pass']),'Sparse onboarding · '+met,'wp6onboarding');u.table(q,'onboarding conditions');st.subheader('Frozen memory and serving anchors');mem,serv=rd.profile_anchors(m);a,b=st.columns(2)
    with a:u.chart(u.line(mem,'tenants','pss_mib',hover_data=['precision_ok']),'Frozen memory anchors','wp6_anchor_mem','Application PSS (MiB)')
    with b:u.chart(px.line(serv.sort_values('offered_rps'),x='offered_rps',y='p95_ms',color='backend',facet_col='tenants',markers=True,color_discrete_map=u.COL),'Frozen serving anchors','wp6_anchor_serv','P95 (ms)')
    u.table(mem,'memory anchors');u.table(serv,'serving anchors');st.caption('Sparse profile inputs exclude held-out measurements. LR historical application memory scope differs from later common-ingress PSS. Precision failures are retained; they are not silently replaced.')
    with st.expander('Onboarded request-path decomposition'):
        file=rd.W6+('/lr_onboarding/REQUEST_PATH_DECOMPOSITION.csv' if m=='lr' else '/onboarding/'+m+'/REQUEST_PATH_DECOMPOSITION.csv');u.generic_table(rd.csv(file),'wp6onboard_path')


def wp6_heldout():
    h=rd.load_json('heldout_summary');p=rd.policy_table();u.kpis([('Measured backend conditions',h['conditions']),('Serving repetitions',h['total_repetitions']),('Correctness passed',f"{h['correctness_passed']}/{h['conditions']}"),('Combined precision passed',f"{h['precision_passed']}/{h['conditions']}")]);u.policy_plots(p,'wp6policy');u.table(p,'held-out policy comparison');st.caption('The 108 scenarios reuse 24 measured backend conditions. Fixed-backend baselines admit unconditionally; best-static and Wasmtime-only coincide. The oracle is retrospective, not a deployable live policy.');u.source('policies')
    d,m=u.model_filter(rd.csv('heldout'),'wp6held');a,b=st.columns(2)
    with a:u.chart(u.line(d,'tenants','p95_ms',error_y='p95_ci95_halfwidth_ms',hover_data=['offered_rps','p95_precision_ok']),'Measured held-out P95','wp6_held_p95','Milliseconds')
    with b:u.chart(u.line(d,'tenants','memory_pss_mib',hover_data=['offered_rps','memory_precision_ok','memory_repetitions']),'Recovered application PSS','wp6_held_mem','MiB')
    st.caption('The rates differ across tenant counts (300 or 1200 RPS); these descriptive lines are not fixed-load scaling curves. Memory comes from separate matched-condition recovery runs, not simultaneous peak memory.');u.table(d,'held-out operating conditions')
    p=rd.csv('predictions');p=p[p.model==m].copy();a,b=st.columns(2)
    with a:u.prediction_plot(p,'observed_p95_ms','predicted_p95_ms','Predicted vs observed P95','wp6predictp95')
    with b:u.prediction_plot(p,'observed_memory_mib','predicted_memory_mib','Predicted vs recovered application PSS','wp6predictmem')
    p['p95_signed_error_pct']=100*(p.predicted_p95_ms/p.observed_p95_ms-1);p['memory_signed_error_pct']=100*(p.predicted_memory_mib/p.observed_memory_mib-1);u.table(p,'predicted observed comparisons');u.source('predictions')
    st.subheader('Individual constraint scenarios');d=rd.csv('policy_comparisons');pol=st.multiselect('Policies to inspect',d.policy.unique().tolist(),default=['COMET','Oracle'],key='wp6_held_policies');u.table(d[(d.model==m)&d.policy.isin(pol)],'held-out scenario decisions')
    with st.expander('Independent serving repetitions'):
        r=rd.condition_runs('heldout_runs');r=r[r.model==m];n=st.selectbox('Tenant count',sorted(r.tenants.unique()),key='heldrunsn');r=r[r.tenants==n];u.chart(u.line(r,'repetition','P95_ms',hover_data=['offered_rps','goodput_rps','completion_rate']),'Measured serving repetitions','wp6heldreps','Milliseconds');u.table(r,'held-out serving repetitions')


def wp6_memory():
    r=rd.memory_runs();h=rd.load_json('memory_recovery');u.kpis([('Conditions',h['conditions']),('Recovery repetitions',len(r)),('Precision passed',h['precision_passed']),('Peak memory measured','No')]);r,m=u.model_filter(r,'wp6memory');r,n=u.select_filter(r,'tenants','Physical tenant count','wp6memoryn');a,b=st.columns(2)
    with a:u.chart(u.line(r,'repetition','pss_mib',hover_data=['offered_rps','correctness_pass']),'Maximum of before/after PSS','wp6memoryreps','MiB')
    with b:
        x=r[['backend','repetition','before_pss_mib','after_pss_mib']].melt(id_vars=['backend','repetition'],value_vars=['before_pss_mib','after_pss_mib'],var_name='snapshot',value_name='pss_mib');u.chart(px.line(x.sort_values('repetition'),x='repetition',y='pss_mib',color='backend',line_dash='snapshot',markers=True,color_discrete_map=u.COL),'PSS snapshots','wp6memorysnap','MiB')
    u.table(r,'memory recovery repetitions');u.source('memory_recovery');st.caption('Separate matched-condition campaign: application PSS of gateway and relevant Docker app processes. Helper memory is excluded. Maximum of two snapshots is not a peak-memory measurement.')


def wp6_mixed():
    m=rd.csv('mixed');counts=rd.csv('mixed_counts');s=rd.phase_precision();u.kpis([('Campaign repetitions',m.repetition.nunique()),('Admission attempts',int((m.admitted+m.rejected).sum())),('New admissions',int(m.admitted.sum())),('Request completion',f'{100*m.completion_rate.mean():.0f}%')]);a,b=st.columns(2)
    for col,metric,label,unit in [(a,'goodput_rps','Nominal goodput','Requests/s'),(b,'mean_p95_ms','Mean per-tenant P95','Milliseconds'),(a,'application_pss_mib','Application PSS','MiB')]:
        with col:
            p=s[s.metric==metric];u.chart(u.bar(p,'phase','mean',error_y='ci95_halfwidth',text_auto='.3g'),label,'wp6mixed_'+metric,unit)
    with b:
        d=counts.melt(id_vars='phase',value_vars=['wasmtime_selected','docker_selected','rejected'],var_name='outcome',value_name='count');d.outcome=d.outcome.map({'wasmtime_selected':'wasmtime','docker_selected':'docker','rejected':'rejected'});u.chart(u.bar(d,'phase','count','outcome'),'New tenant admission outcomes','wp6mixed_admissions','Decisions')
    st.warning('All 20 constrained Phase 3 repetitions exceeded the measured application-memory budget. The mixed campaign selected Wasmtime only; it demonstrates mixed models, not mixed Wasmtime/Docker execution.')
    u.table(counts,'mixed admission counts');u.source('mixed_counts')
    p=st.selectbox('Phase',[1,2,3],index=2,key='wp6mixedphase');d=m[m.phase==p];q=d.melt(id_vars='repetition',value_vars=['memory_budget_mib','application_pss_mib'],var_name='measure',value_name='MiB');u.chart(u.line(q,'repetition','MiB','measure'),'Observed memory versus budget','wp6mixedbudget','MiB');u.table(d,'mixed phase repetitions')
    st.subheader('Individual admission attempts');all_decisions=rd.load_json('mixed_decisions');rep=st.selectbox('Campaign repetition',sorted(m.repetition.unique().tolist()),key='wp6mixedrep');sel=[v for v in all_decisions if v['phase']==p and v['repetition']==rep];u.table(pd.DataFrame([{k:v for k,v in c.items() if k!='candidates'} for c in sel]),'individual mixed admission decisions');i=st.selectbox('Tenant attempt',range(len(sel)),format_func=lambda i:f"Tenant {sel[i]['tenant']} · {rd.pretty(sel[i]['model'])}",key='wp6mixedtenant');u.table(pd.DataFrame(sel[i]['candidates']),'candidate estimates for mixed admission');st.subheader('Observed streams for this trajectory');r=rd.mixed_streams();u.table(r[(r.phase==p)&(r.repetition==rep)],'mixed tenant streams');u.source('mixed_decisions');st.caption('Three initial Wasmtime routes preload model adapters. New routes are never migrated. P95 is mean of individual tenant P95 values, not pooled P95. Goodput uses nominal 15-second stream duration. 100% completion applies to requests sent to active tenants, not rejected tenant attempts.')


def wp6_ablation():
    d=rd.ablation_table();u.policy_plots(d,'wp6ablation');u.chart(u.bar(d,'policy','changed_decisions',text_auto=True),'Decisions changed vs full COMET','wp6ablationchanged','Scenarios');u.table(d,'ablation results');c=rd.load_json('final_summary')['memory_density_contribution'];u.kpis([('Accuracy gain vs no density',f"{c['accuracy_improvement_percentage_points']:.2f} pp"),('Memory violations reduced',f"{c['memory_violation_reduction_pct']:.2f}%"),('SLA violations reduced',f"{c['sla_violation_reduction_pct']:.0f}%")]);st.info('Compute removal deletes explanatory attribution only. The density ablation fixes each backend footprint at its N=1 value. The interpolation ablation sets the P95 correction factor to 1 but retains load-conditioned profiles. No new independent measurements are created. Definitions were implemented after held-out results became available.');u.source('ablation')
    name=st.selectbox('Inspect ablation decision replay',['no_compute_service_cost','no_memory_density','no_interpolation_correction'],key='wp6abl_name');q=rd.csv(rd.W6+'/heldout/ablation/'+name+'/POLICY_COMPARISONS.csv');u.table(q[q.policy=='COMET'],'selected ablation decisions');st.json(rd.load_json('ablation_method'),expanded=False)


def wp6():
    u.section('ADMISSION ACCURACY & SYSTEM EVALUATION','Held-out admission and ablations','Sparse onboarding, measured homogeneous conditions, retrospective policies, mixed-model trajectories and negative findings.')
    view=st.radio('Analysis view',['Onboarding and profiles','Held-out and oracle','Memory recovery','Mixed-model admission','Ablations'],horizontal=True,key='wp6view')
    {'Onboarding and profiles':wp6_onboarding,'Held-out and oracle':wp6_heldout,'Memory recovery':wp6_memory,'Mixed-model admission':wp6_mixed,'Ablations':wp6_ablation}[view]()


def scheduler():
    u.section('COMET SCHEDULER V2','Live backend selection & admission','Actual frozen V2 Python decision function. This is a new policy decision, not a new live inference benchmark.')
    profiles=rd.load_json('profiles')['profiles'];scenarios=rd.load_json('prospective')['scenarios'];mode=st.radio('Operating context',['Custom characterized point','Recorded held-out scenario'],horizontal=True,key='lab_mode');model=st.selectbox('Select ML model',list(profiles),format_func=rd.pretty,key='lab_model')
    if mode=='Recorded held-out scenario':
        ids=[i for i,s in enumerate(scenarios) if s['model']==model];default=next((j for j,i in enumerate(ids) if scenarios[i]['comet_decision']['backend']=='docker'),next((j for j,i in enumerate(ids) if scenarios[i]['comet_decision']['admitted']),0));i=st.selectbox('Scenario',ids,index=default,format_func=lambda i:f"#{i+1} · {scenarios[i]['tenants']} tenants · {scenarios[i]['offered_rps']} RPS · {scenarios[i]['budget_class']} memory / {scenarios[i]['sla_class']} SLA",key='lab_scenario');s=scenarios[i];n,r,b,l,e=[s[k] for k in ('tenants','offered_rps','memory_budget_mib','sla_p95_ms','max_error_rate')];u.kpis([('Physical tenants',n),('Aggregate offered RPS',r),('Memory budget (MiB)',f'{b:.3f}'),('P95 SLA (ms)',f'{l:.3f}')])
    else:
        a,c,d,f=st.columns(4);n=a.slider('Physical tenants',1,200,20,key='lab_tenants');r=c.slider('Aggregate offered RPS',100,2400,600,25,key='lab_rate');b=d.number_input('Application memory budget (MiB)',min_value=.01,value=25.0,step=1.0,key='lab_budget');l=f.number_input('P95 SLA (ms)',min_value=.01,value=4.0,step=.1,key='lab_sla');e=0.0
    st.caption('Choose a model, tenant count, request rate, memory budget and latency SLA. The frozen policy updates its decision automatically. Profile anchors: N=1,20,200 and offered rates 100,600,2400 RPS. No extrapolation. Error tolerance fixed to zero. Custom points have estimates but may not have corresponding measured held-out evidence.')
    result=decide(profiles,model,r,n,b,l,max_error_rate=e);chosen=result['backend']
    if result['admitted']:st.success('ADMIT · '+chosen.upper()+' · lowest estimated application memory among feasible candidates')
    else:st.warning('REJECT · neither backend meets every feasibility constraint')
    rows=[]
    for c in result['candidates']:
        x=c['estimate'];p=c['compute_explanation'].get('statistical_precision',{});rows.append({'backend':c['backend'],'feasible':c['feasible'],'PSS MiB':x.memory_mib if x else None,'P95 ms':x.p95_ms if x else None,'Capacity RPS':x.capacity_rps if x else None,'Error rate':x.error_rate if x else None,'Completion rate':x.completion_rate if x else None,'Memory precision':p.get('memory_precision_ok'),'P95 precision':p.get('p95_precision_ok'),'Reasons':'; '.join(c['reasons']) or 'All feasibility checks passed'})
    d=pd.DataFrame(rows);u.table(d,'live candidate estimates');a,c=st.columns(2)
    with a:
        f=u.bar(d,'backend','PSS MiB','backend');f.add_hline(y=b,line_dash='dash',annotation_text='Budget');u.chart(f,'Predicted memory versus budget','lab_mem','MiB')
    with c:
        f=u.bar(d,'backend','P95 ms','backend');f.add_hline(y=l,line_dash='dash',annotation_text='SLA');u.chart(f,'Predicted latency versus SLA','lab_p95','Milliseconds')
    if mode=='Recorded held-out scenario':
        old=s['comet_decision'];match=(result['admitted'],chosen)==(old['admitted'],old['backend']);st.write('Archived frozen decision reproduction:','MATCH' if match else 'MISMATCH');raw=rd.csv('policy_comparisons');u.table(raw[(raw.scenario==i+1)&raw.policy.isin(['COMET','Oracle'])],'archived scenario outcomes')
    h=rd.csv('heldout');h=h[(h.model==model)&(h.tenants==n)&(h.offered_rps==r)]
    if not h.empty:st.subheader('Exact measured held-out operating point');u.table(h,'measured backend evidence');st.caption('Recovered memory is measured separately; observed P95 precision flags remain visible.')
    else:st.info('No exact measured held-out condition at this point. Only frozen-profile estimates are shown.')
    with st.expander('Compute/service-cost explanation'):
        st.caption('Explanatory only: no independent compute-cost weight enters the memory-first decision. Mean service attribution is not P95.');st.json(result['compute_boundary']);st.json([c['compute_explanation'] for c in result['candidates']],expanded=False)
    st.download_button('Export this policy decision (JSON)',json.dumps(result,default=asdict,indent=2),file_name='comet_admission_decision.json',mime='application/json',key='lab_export')


def precision():
    u.section('STATISTICAL ANALYSIS','Precision and correctness ledger','95% confidence-interval relative half-width target: 2.5%. Failed or capped conditions are explicitly retained.')
    d=rd.precision_inventory();d['campaign']=d.campaign.str.replace(r'^WP[1-6] ', '', regex=True);long=d.melt(id_vars=['campaign','unit','recorded'],value_vars=['accepted','not accepted'],var_name='status',value_name='count');long['status']=long.status.map({'accepted':'Accepted','not accepted':'Not accepted'});f=u.bar(long,'count','campaign','status',orientation='h',hover_data=['unit','recorded']);f.update_layout(height=720);f.update_yaxes(categoryorder='array',categoryarray=list(reversed(d.campaign.tolist())));# shared renderer sets default height, override directly for ledger
    f.update_layout(title='Recorded precision acceptance by campaign',margin=dict(l=20,r=16,t=55,b=20),legend=dict(orientation='h',y=1.06),legend_title_text='');st.plotly_chart(f,use_container_width=True,key='precision_ledger',config={'displaylogo':False});u.table(d,'precision coverage ledger');st.caption('Rows use different experimental units and sometimes overlap. They must not be summed into a global pass rate. Precision definitions and bootstrap/Student-t criteria remain as recorded by each source.')
    view=st.selectbox('Detailed precision evidence',['WP1 parity','WP2 original density','WP2 JIT/AOT','WP3 service timing','WP4 scaled serving','WP4 scaled density','WP4 batched compute','WP4 request path','WP5 RF100','WP5 interpolation','WP6 onboarding','WP6 held-out','WP6 mixed metrics'],key='precision_details',format_func=lambda x:x.split(' ',1)[1])
    datasets={'WP1 parity':('rf_svm_precision','precision_pass'),'WP2 original density':('density98','precision_met'),'WP2 JIT/AOT':(rd.jit_table,'precision_2_5pct_accepted'),'WP3 service timing':('service_cost','precision_accepted'),'WP4 scaled serving':('scaled_serving','all_precision_ok'),'WP4 scaled density':('scaled_density','precision_pass'),'WP4 batched compute':('scaled_batched',None),'WP4 request path':('scaled_path','accepted'),'WP5 RF100':('rf100','overall_precision_pass'),'WP5 interpolation':('interpolation','actual_overall_precision_pass'),'WP6 onboarding':(rd.onboarding_table,'precision_ok'),'WP6 held-out':('heldout','precision_ok'),'WP6 mixed metrics':(rd.phase_precision,'precision_ok')}
    k,c=datasets[view];q=k() if callable(k) else rd.csv(k)
    if c and c in q and st.checkbox('Only nonaccepted conditions',key='precision_fail_only'):q=q[~rd.truth(q[c])]
    u.generic_table(q,'precision_selected_table');st.caption('Replay decisions do not create independent statistical repetitions. Zero-observed error is not proof of zero population error probability.')


def methodology():
    u.section('METHODOLOGY / SCOPE','Experimental methodology','CPU-only deployment, matched serving conditions, golden-reference validation and frozen profiles.')
    st.markdown('''### Design principles
- **Comparable serving paths:** a common Rust ingress, embedded Wasmtime and external Docker services; native execution is attribution only.
- **Controlled conditions:** deterministic traces and golden predictions, open-loop offered arrivals, separate client/server CPU affinity, matched resource settings where recorded.
- **Independent repetitions:** adaptive 20–60 repetition campaigns where applicable, retaining confidence intervals, loss counts and failed precision conditions.
- **Separate scopes:** cold deployment versus warm admission; resident application PSS versus Docker helper or whole-system memory; kernel timing versus end-to-end latency.
- **Frozen evaluation:** sparse model onboarding and held-out conditions; no held-out tuning of the frozen policy; deterministic policy replay compared against retrospective measured feasibility.

### Admission policy
Feasibility checks precede selection. A candidate must satisfy correctness, memory budget, P95 SLA, sustainable offered rate, error and completion constraints. Among feasible candidates, the policy selects minimum estimated application PSS, with P95 as tie-break. It does not extrapolate or migrate tenants.

### Hardware scope
CPU-based Linux execution. WebAssembly/Docker execution environments and model families are heterogeneous; GPU execution, cross-ISA performance, distributed placement and cloud-to-edge performance have not been established by the current experiments.''')
    st.subheader('Recorded environment evidence')
    p=rd.ROOT/'docs/environment';files=sorted(p.glob('*.txt'));f=st.selectbox('Environment record',[x.name for x in files],key='method_env');st.code((p/f).read_text(errors='replace')[:40000],language='text');st.caption('Archived environment snapshot for the source campaign; do not generalize a single machine snapshot to every historical experiment.')
    st.subheader('Original methodology and corrected interpretation');docs=['ARCHITECTURE.md','RESULTS_INTERPRETATION.md','REPRODUCIBILITY.md','original/methodology/cold_start_protocol_v1.md','original/methodology/density_protocol_v1.md','original/methodology/performance_protocol_v1.md'];name=st.selectbox('Methodology document',docs,key='method_doc');st.markdown((rd.ROOT/'docs'/name).read_text());st.caption('Original V1 methodology documents are historical context, not substitutes for corrected V2 campaign manifests.');st.markdown('[Full CPU research documentation]('+u.REPO+'/tree/v2.0-cpu/docs)')


def reproduce():
    u.section('REPRODUCIBILITY / INTEGRITY','Reproduce the recorded decisions','Run the frozen policy and all three ablations against the archived evidence. No new serving measurements.')
    if rd.check_frozen():st.success('Frozen scheduler and sparse profile SHA-256 verified; prospective decision profile hash matches.')
    else:st.error('Frozen artifact mismatch; reproducibility disabled.');return
    st.code('Frozen scheduler SHA-256\n'+rd.SCHEDULER_SHA+'\n\nSparse profile SHA-256\n'+rd.PROFILE_SHA,language='text')
    if st.button('Reproduce all 432 full-policy and ablation decisions',key='replay_all',type='primary'):
        from cpu_dashboard.replay import replay
        out=io.StringIO()
        try:
            with st.spinner('Replaying frozen decisions against 24 measured backend conditions…'):
                with contextlib.redirect_stdout(out):res=replay()
            st.success(f"{res['decision_choices_verified']}/432 decisions matched; all five policy and three ablation summaries reproduced.");st.code(out.getvalue(),language='text');u.table(pd.DataFrame(res['policy_summaries']),'reproduced policy metrics');u.table(pd.DataFrame(res['ablation_summaries']),'reproduced ablation metrics')
        except (Exception,SystemExit) as exc:st.error('Replay did not pass: '+str(exc));st.code(out.getvalue(),language='text')
    if st.button('Verify every retained evidence file checksum',key='verify_all'):
        missing=[];wrong=[]
        with st.spinner('Checking read-only evidence…'):
            for e in u.inventory():
                p=rd.ROOT/e['path']
                if not p.is_file():missing.append(e['path'])
                elif rd.sha(p)!=e['sha256']:wrong.append(e['path'])
        if missing or wrong:st.error('Evidence integrity check failed');st.json({'missing':missing,'mismatch':wrong})
        else:st.success(f'{len(u.inventory())}/{len(u.inventory())} retained results files match the curated artifact.')
    st.subheader('Original artifact verification');st.code('git clone '+u.REPO+'.git\ncd COMET-Wasm-CPU\ngit checkout v2.0-cpu\nbash scripts/review.sh',language='bash');st.caption('The tagged CPU artifact has its own verification scripts and tests. The original compiled gateway binary is not included in the curated artifact. Live HPC experiments require the original environment.')
    st.subheader('Scientific limitations');s=rd.load_json('final_summary')
    for item in s['limitations']:st.markdown('- '+item)
    st.subheader('Final experimental report');st.markdown(rd.path_for('final_report').read_text());u.source('final_report');st.link_button('Open tagged research artifact',u.REPO+'/tree/v2.0-cpu');st.link_button('Open original evidence checkpoint',u.ARCHIVE)

PAGE_FUNCS={'WP1':wp1,'WP2':wp2,'WP3':wp3,'WP4':wp4,'WP5':wp5,'WP6':wp6}
