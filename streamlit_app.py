"""COMET-Wasm-CPU research observatory. Archived results and live policy execution."""
import streamlit as st
from cpu_dashboard import research_data as rd
from cpu_dashboard import ui as u
from cpu_dashboard import pages

st.set_page_config(page_title='COMET-Wasm-CPU | Research Observatory',page_icon='⚡',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{max-width:1450px;padding-top:1.75rem;padding-bottom:3rem}
[data-testid="stMetric"]{border:1px solid rgba(120,145,165,.28);padding:1.05rem 1.1rem;border-radius:12px;min-height:110px}
[data-testid="stMetricLabel"]{font-weight:550}
.hero{padding:1.8rem 2rem;border:1px solid #366b77;border-radius:16px;background:linear-gradient(112deg,#0d253d 0%,#153b4c 62%,#215e62 100%);color:#eaf7ff;margin-bottom:1.3rem}
.hero h1{font-size:clamp(2rem,4vw,3rem);margin:.3rem 0;color:#fff;letter-spacing:-.04em;font-weight:700}
.hero p{font-size:1.08rem;line-height:1.5;margin:.65rem 0 1.25rem;color:#d4e7ef;max-width:850px}
.hero-kicker,.eyebrow{font-size:.77rem;letter-spacing:.11em;font-weight:700;color:#0b8d80;margin-bottom:.6rem}
.hero-kicker{color:#8ed8cc}.hero-note{font-size:.84rem;color:#a8cbd3}
.stage{height:100%;min-height:150px;padding:1.1rem 1rem;border:1px solid rgba(120,145,165,.3);border-top:3px solid #0e9285;border-radius:10px;margin-bottom:1rem}
.stage span{font-size:.8rem;font-weight:700;color:#0e9285}.stage h4{margin:.45rem 0;font-size:1rem}.stage p{font-size:.92rem;line-height:1.5;margin:.4rem 0}
[data-testid="stSidebar"]{border-right:1px solid rgba(120,145,165,.22)}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.15rem}
</style>''',unsafe_allow_html=True)

NAV={
 'Overview':'Executive overview',
 'WP1':'WP1 · Experimental foundation',
 'WP2':'WP2 · Memory and tenant density',
 'WP3':'WP3 · Execution and service costs',
 'WP4':'WP4 · Compute and memory boundary',
 'WP5':'WP5 · Scheduler development',
 'WP6':'WP6 · Final evaluation',
 'Scheduler':'Interactive scheduler laboratory',
 'Precision':'Statistical precision',
 'Evidence':'Experimental evidence library',
 'Methodology':'Research methodology',
 'Reproducibility':'Reproducibility and limitations',
}
with st.sidebar:
    st.markdown('## ⚡ COMET-Wasm-CPU')
    st.caption('V2 · CPU Research Observatory')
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
        u.section(selection+' / EVIDENCE',NAV[selection],'Search, inspect, chart and download every retained file in this work package. Integrated WP1–WP3 records are included where relevant.')
        scope=[selection,'Integrated'] if selection in ('WP1','WP2','WP3') else selection
        u.evidence_browser(scope,key=selection+'_library')
elif selection=='Overview':pages.overview()
elif selection=='Scheduler':pages.scheduler()
elif selection=='Precision':pages.precision()
elif selection=='Methodology':pages.methodology()
elif selection=='Reproducibility':pages.reproduce()
else:
    u.section('EVIDENCE LIBRARY','Browse the complete curated evidence','Original retained result files, reports, historical checkpoints, figures and processed tables. Select a work package or search by campaign or filename.')
    st.caption(f'{len(u.inventory()):,} indexed files from the tagged CPU research artifact. Individual request logs removed during publication curation are not part of this archive.')
    u.evidence_browser(key='all_evidence')

st.divider()
st.caption('COMET-Wasm-CPU · Frozen V2 policy · Evidence snapshot 1 December 2026 · Research artifact; scientific review pending · No live HPC telemetry.')
