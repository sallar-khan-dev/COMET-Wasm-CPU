"""COMET-Wasm-CPU research observatory. Archived results and live policy execution."""
import streamlit as st
from cpu_dashboard import research_data as rd
from cpu_dashboard import ui as u
from cpu_dashboard import pages

st.set_page_config(page_title='COMET-Wasm-CPU | Research Observatory',page_icon='⚡',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{max-width:1450px;padding-top:1.75rem;padding-bottom:3rem}
[data-testid="stMetric"]{border:1px solid rgba(120,145,165,.28);padding:1.05rem 1.1rem;border-radius:12px;min-height:110px;background:#f4f8ff}
[data-testid="stMetricLabel"]{font-weight:550}
.hero{padding:1.8rem 2rem;border:1px solid #426ca9;border-radius:16px;background:linear-gradient(112deg,#10244d 0%,#1d4385 62%,#2866b5 100%);color:#eaf7ff;margin-bottom:1.3rem}
.hero h1{font-size:clamp(2rem,4vw,3rem);margin:.3rem 0;color:#fff;letter-spacing:-.04em;font-weight:700}
.hero p{font-size:1.08rem;line-height:1.5;margin:.65rem 0 1.25rem;color:#d4e7ef;max-width:850px}
.hero-kicker,.eyebrow{font-size:.77rem;letter-spacing:.11em;font-weight:700;color:#215db6;margin-bottom:.6rem}
.hero-kicker{color:#a9d5ff}.hero-note{font-size:.84rem;color:#c1dcff}
.stage{height:100%;min-height:150px;padding:1.1rem 1rem;border:1px solid rgba(120,145,165,.3);border-top:3px solid #2463c4;border-radius:10px;margin-bottom:1rem}
.stage span{font-size:.8rem;font-weight:700;color:#2463c4}.stage h4{margin:.45rem 0;font-size:1rem}.stage p{font-size:.92rem;line-height:1.5;margin:.4rem 0}
[data-testid="stSidebar"]{background:#eaf1fd;border-right:1px solid #c9d9f0}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.15rem}

/* Global background, not only the hero and sidebar. */
.stApp, [data-testid="stAppViewContainer"] {background:linear-gradient(135deg,#d9e3ff 0%,#e0dbfa 48%,#cbdcfb 100%) !important;color:#17254a;}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] {background:transparent !important;}
[data-testid="stHeader"] {background:#dce1fa !important;border-bottom:1px solid #b6bce9;}
[data-testid="stSidebar"], [data-testid="stSidebarContent"] {background:linear-gradient(180deg,#c7d4fa,#d5c9f3) !important;}
[data-testid="stMetric"] {background:#e2e8fc !important;border-color:#aab8e7 !important;box-shadow:0 4px 14px rgba(49,46,129,.10);}
.hero {background:linear-gradient(115deg,#27285f,#4438a1 55%,#245fc2) !important;box-shadow:0 8px 24px rgba(49,46,129,.20);}
.stage {background:#e3e1fa;border-color:#b3b9e8;border-top-color:#5046b0;}
.eyebrow,.stage span {color:#42349c;}
.stButton > button,.stDownloadButton > button {border-radius:10px;}
.stButton > button[kind="primary"] {background:linear-gradient(90deg,#5141b8,#2559bd) !important;color:white !important;border:0;}

</style>''',unsafe_allow_html=True)

NAV={
 'Overview':'Research overview',
 'Scheduler':'COMET Scheduler · Live Admission',
 'WP1':'Inference performance & correctness',
 'WP2':'Memory footprint & tenant density',
 'WP3':'Startup, admission & execution latency',
 'WP4':'Compute scaling & resource boundaries',
 'WP5':'Predictive profiling & policy validation',
 'WP6':'Admission accuracy & system evaluation',
 'Precision':'Statistical precision & confidence intervals',
 'Evidence':'Experimental evidence library',
 'Methodology':'Research methodology',
 'Reproducibility':'Reproducibility & limitations',
}
# Navigation changes only; original evidence identifiers remain stable.
def open_scheduler():
    st.session_state['dashboard_page']='Scheduler'

with st.sidebar:
    st.markdown('## ⚡ COMET-Wasm-CPU')
    st.caption('V2 · CPU Research Observatory')
    st.button('Open live scheduler',type='primary',use_container_width=True,on_click=open_scheduler,key='sidebar_scheduler')
    selection=st.radio('Explore the research',list(NAV),format_func=NAV.get,label_visibility='collapsed',key='dashboard_page')
    st.divider()
    st.caption('Evidence snapshot · 1 December 2026')
    st.caption('Archived HPC experiments and interactive Python policy execution. No new cloud inference measurements.')
    st.link_button('CPU research repository',u.REPO,use_container_width=True)
    st.link_button('Tagged research artifact',u.REPO+'/tree/v2.0-cpu',use_container_width=True)

# Integrity is essential before policy execution. The check is cheap and fails
# closed for policy outputs rather than silently accepting changed profiles.
try:
    valid=rd.check_frozen()
except (OSError,ValueError,KeyError) as exc:
    valid=False
    st.error('Required evidence is missing or unreadable: '+str(exc))
if not valid:
    st.error('Frozen scheduler/profile integrity check failed. Install the complete dashboard and retained CPU results. Admission and research replay have been disabled.')
    st.stop()

if selection in pages.PAGE_FUNCS:
    view=st.radio('Page view',['Research findings','Complete retained evidence'],horizontal=True,key=selection+'_view')
    if view=='Research findings':pages.PAGE_FUNCS[selection]()
    else:
        u.section('EXPERIMENTAL EVIDENCE',NAV[selection],'Search, inspect, chart and download every retained file in this research category. Integrated foundation, memory and timing records are included where relevant.')
        scope=[selection,'Integrated'] if selection in ('WP1','WP2','WP3') else selection
        u.evidence_browser(scope,key=selection+'_library')
elif selection=='Overview':
    st.button('Launch COMET Scheduler — select model and constraints',type='primary',use_container_width=True,on_click=open_scheduler,key='overview_scheduler')
    pages.overview()
elif selection=='Scheduler':pages.scheduler()
elif selection=='Precision':pages.precision()
elif selection=='Methodology':pages.methodology()
elif selection=='Reproducibility':pages.reproduce()
else:
    u.section('EVIDENCE LIBRARY','Browse the complete curated evidence','Original retained result files, reports, historical checkpoints, figures and processed tables. Select a research category or search by campaign or filename.')
    st.caption(f'{len(u.inventory()):,} indexed files from the tagged CPU research artifact. Individual request logs removed during publication curation are not part of this archive.')
    u.evidence_browser(key='all_evidence')

st.divider()
st.caption('COMET-Wasm-CPU · Frozen V2 policy · Evidence snapshot 1 December 2026 · Research artifact; scientific review pending · No live HPC telemetry.')
