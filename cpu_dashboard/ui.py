"""Shared, read-only presentation helpers for the research dashboard."""
from pathlib import Path
import hashlib
import json
from urllib.parse import quote
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from cpu_dashboard import research_data as rd

REPO='https://github.com/sallar-khan-dev/COMET-Wasm-CPU'
ARCHIVE='https://github.com/sallar-khan-dev/COMET-Wasm/tree/e204ccc'
COL={'wasmtime':'#225BC0','docker':'#55A6D9','native':'#76849A','rejected':'#D89242','COMET':'#4346A5','Oracle':'#B19B52','Wasmtime-only':'#225BC0','Docker-only':'#55A6D9','Best-static':'#8799B7','Full COMET':'#4346A5','jit':'#225BC0','aot':'#55A6D9','Accepted':'#225BC0','Not accepted':'#D89242'}
PALETTE=['#225BC0','#55A6D9','#4346A5','#D89242','#8799B7','#B19B52']

CATEGORY_LABELS={'WP1':'Inference performance & correctness','WP2':'Memory footprint & tenant density','WP3':'Startup, admission & execution latency','WP4':'Compute scaling & resource boundaries','WP5':'Predictive profiling & policy validation','WP6':'Admission accuracy & system evaluation','Integrated':'Integrated performance, memory & timing','Index':'Evidence index'}
def category_label(value):
    return CATEGORY_LABELS.get(value,value)

def section(kicker,title,caption):
    st.markdown(f'<div class="eyebrow">{kicker}</div>',unsafe_allow_html=True)
    st.title(title)
    st.caption(caption)

def kpis(items):
    for col,(label,value) in zip(st.columns(len(items)),items):
        col.metric(label,value)

def safe_df(df):
    d=df.copy()
    for c in d.columns:
        if d[c].dtype=='object':
            d[c]=d[c].map(lambda v: json.dumps(v,ensure_ascii=False,default=str) if isinstance(v,(dict,list,tuple)) else v)
    return d

def table(df,label,key=None):
    d=safe_df(df)
    st.dataframe(d,hide_index=True,use_container_width=True)
    st.download_button('Download '+label+' (CSV)', d.to_csv(index=False).encode(),file_name=label.replace(' ','_')+'.csv',mime='text/csv',key='download_'+(key or label))

def chart(fig,title,key=None,unit=None):
    fig.update_layout(title=dict(text=title,x=0.01,xanchor='left',font=dict(size=17)),height=395,margin=dict(l=20,r=16,t=65,b=28),legend_title_text='',legend=dict(orientation='h',yanchor='bottom',y=1.02,xanchor='right',x=1),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',colorway=PALETTE,hoverlabel=dict(namelength=-1))
    if unit: fig.update_yaxes(title=unit)
    st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False},key='chart_'+(key or title))

def bar(d,x,y,color=None,**kwargs):
    return px.bar(d,x=x,y=y,color=color,color_discrete_map=COL,color_discrete_sequence=PALETTE,**kwargs)

def line(d,x,y,color='backend',**kwargs):
    return px.line(d.sort_values(x),x=x,y=y,color=color,color_discrete_map=COL,color_discrete_sequence=PALETTE,markers=True,**kwargs)

def scatter(d,x,y,color=None,**kwargs):
    return px.scatter(d,x=x,y=y,color=color,color_discrete_map=COL,color_discrete_sequence=PALETTE,**kwargs)

def model_filter(d,key):
    model=st.selectbox('ML workload',list(d.model.dropna().unique()),format_func=rd.pretty,key=key+'_model')
    return d[d.model==model].copy(),model

def select_filter(d,field,label,key,default=None):
    vals=sorted(d[field].dropna().unique().tolist())
    value=st.selectbox(label,vals,index=vals.index(default) if default in vals else 0,key=key)
    return d[d[field]==value].copy(),value

def rel_ci(d,mean,pct,name='ci_halfwidth'):
    d=d.copy();d[name]=pd.to_numeric(d[mean],errors='coerce').abs()*pd.to_numeric(d[pct],errors='coerce')/100
    return d

def source(key):
    p=rd.path_for(key)
    rel=p.relative_to(rd.ROOT).as_posix()
    st.caption('Source: '+rel)
    st.markdown('[Open archived evidence]('+REPO+'/blob/v2.0-cpu/'+quote(rel,safe='/')+')')

def prediction_plot(d,x,y,title,key):
    fig=scatter(d,x,y,'backend',hover_data=[c for c in ('model','tenants','offered_rps') if c in d.columns])
    vals=pd.concat([d[x],d[y]]).dropna()
    if not vals.empty:
        lo,hi=float(vals.min()),float(vals.max());fig.add_shape(type='line',x0=lo,y0=lo,x1=hi,y1=hi,line=dict(dash='dash',color='#8a95a5'))
    chart(fig,title,key)

def policy_plots(d,prefix):
    a,b=st.columns(2)
    with a:
        f=bar(d,'policy','accuracy_pct','policy',text_auto='.1f');f.update_layout(showlegend=False);f.update_yaxes(range=[0,105]);chart(f,'Correct admission/rejection decisions',prefix+'_correct','Percent')
    with b:
        long=d.melt(id_vars='policy',value_vars=['sla_violations','memory_violations'],var_name='constraint',value_name='count');long.constraint=long.constraint.map({'sla_violations':'Latency SLA','memory_violations':'Application memory'})
        chart(bar(long,'policy','count','constraint',barmode='group'),'Observed constraint violations',prefix+'_violations','Scenarios')
    a,b=st.columns(2)
    with a:
        long=d.melt(id_vars='policy',value_vars=['wasmtime_selected','docker_selected','rejected'],var_name='outcome',value_name='count');long.outcome=long.outcome.map({'wasmtime_selected':'wasmtime','docker_selected':'docker','rejected':'rejected'})
        chart(bar(long,'policy','count','outcome'),'Backend selection and rejection',prefix+'_choices','Scenarios')
    with b:
        chart(bar(d,'policy','mean_latency_regret_pct','policy',text_auto='.3f',hover_data=['regret_n']),'Conditional latency regret',prefix+'_regret','Percent')
    st.caption('Regret n counts only feasible admissions. Rejection, incorrect admission and constraint violations are reported separately; regret means are not directly comparable over an identical set of admitted scenarios.')

# Evidence library: each file is read directly from the curated snapshot. The index
# is fixed at packaging time; runtime views do not modify any original evidence.
@st.cache_data(show_spinner=False)
def inventory():
    return json.loads((rd.ROOT/'cpu_dashboard/evidence_index.json').read_text(encoding='utf-8'))

def coverage():
    d=pd.DataFrame(inventory());d['Research category']=d.work_package.map(category_label);return d.groupby('Research category',as_index=False).agg(files=('path','count'),csv_tables=('format',lambda x:int((x=='CSV').sum())),json_files=('format',lambda x:int((x=='JSON').sum())),figures=('format',lambda x:int(x.isin(['PDF','PNG','SVG']).sum())),bytes=('bytes','sum'))

def generic_table(data,key):
    df=safe_df(data)
    if df.empty:
        st.info('No tabular records in this selection.');return
    # Generic filters apply only to a preview and never rewrite the source.
    available=[c for c in df.columns if c in ('model','backend','tenants','offered_rps','rps','phase','metric','component','policy','condition','mode','repetition','status') and df[c].nunique(dropna=True)<=250]
    for j,c in enumerate(available[:4]):
        vals=list(df[c].dropna().unique())
        if len(vals)>1:
            v=st.multiselect('Filter '+c,vals,key=f'{key}_filter_{j}')
            if v:df=df[df[c].isin(v)]
    st.caption(f'{len(df):,} matching rows · {len(df.columns)} columns. Preview limited to 5,000 rows; full selected rows are downloadable.')
    st.dataframe(df.head(5000),hide_index=True,use_container_width=True)
    st.download_button('Download filtered table',df.to_csv(index=False).encode(),file_name='filtered_evidence.csv',mime='text/csv',key=key+'_filtered')
    numeric=[c for c in df.select_dtypes(include='number').columns if df[c].notna().any()]
    if numeric and not df.empty:
        with st.expander('Build an interactive chart from this table'):
            x=st.selectbox('X axis',list(df.columns),index=list(df.columns).index('tenants') if 'tenants' in df else 0,key=key+'_x')
            y=st.selectbox('Numeric Y axis',numeric,index=next((i for i,c in enumerate(numeric) if c not in ('tenants','repetition','rep','offered_rps','rps','n')),0),key=key+'_y')
            colors=['None']+[c for c in available if c!=x]
            color=st.selectbox('Series',colors,key=key+'_series')
            typ=st.radio('Chart type',['Scatter','Line','Grouped bars'],horizontal=True,key=key+'_typ')
            data=df.head(5000);color=None if color=='None' else color
            if typ=='Scatter':fig=scatter(data,x,y,color)
            elif typ=='Line':fig=line(data,x,y,color)
            else:fig=bar(data,x,y,color,barmode='group')
            chart(fig,'Selected evidence · '+y,key+'_generic')
            st.caption('Raw selected rows; no hidden aggregation or pooling across experimental conditions. Use filters to isolate comparable conditions.')

def json_preview(obj,key):
    node=obj
    breadcrumb=[]
    for level in range(7):
        if isinstance(node,dict):
            children=[k for k,v in node.items() if isinstance(v,(dict,list))]
            if not children:break
            choice=st.selectbox('JSON section '+str(level+1),['Entire current object']+children,key=f'{key}_node_{level}')
            if choice=='Entire current object':break
            node=node[choice];breadcrumb.append(choice)
        elif isinstance(node,list) and node and isinstance(node[0],dict) and any(isinstance(v,(list,dict)) for v in node[0].values()):
            # Permit table view for a whole list or drill into one record.
            choice=st.selectbox('JSON records '+str(level+1),['All records']+list(range(len(node))),format_func=lambda x:x if isinstance(x,str) else 'Record '+str(x+1),key=f'{key}_row_{level}')
            if choice=='All records':break
            node=node[choice];breadcrumb.append(str(choice))
        else:break
    if breadcrumb:st.caption('Selected node: '+' / '.join(breadcrumb))
    if isinstance(node,list) and node and all(isinstance(v,dict) for v in node):
        generic_table(pd.json_normalize(node,sep='.'),key+'_json')
    elif isinstance(node,list) and node and all(not isinstance(v,(dict,list)) for v in node):
        generic_table(pd.DataFrame({'index':range(1,len(node)+1),'value':node}),key+'_json')
    elif isinstance(node,dict) and all(not isinstance(v,(dict,list)) for v in node.values()):
        st.json(node)
    else:
        raw=json.dumps(node,indent=2,ensure_ascii=False,default=str)
        if len(raw)>100000:
            st.caption('Large JSON node. Showing the first 100,000 characters; select a child section or download the complete original file.')
            st.code(raw[:100000],language='json')
        else:st.json(node,expanded=False)

def evidence_browser(scope=None,key='library'):
    entries=pd.DataFrame(inventory())
    if scope:
        scopes=scope if isinstance(scope,list) else [scope]
        entries=entries[entries.work_package.isin(scopes)]
    else:
        groups=st.multiselect('Research categories',sorted(entries.work_package.unique()),format_func=category_label,key=key+'_wp')
        if groups:entries=entries[entries.work_package.isin(groups)]
    a,b=st.columns([2,1])
    query=a.text_input('Search file name, campaign or directory',key=key+'_search').strip()
    formats=b.multiselect('File formats',sorted(entries.format.unique()),key=key+'_formats')
    if query:
        for term in query.lower().split():entries=entries[entries.path.str.lower().str.contains(term,regex=False)]
    if formats:entries=entries[entries.format.isin(formats)]
    st.caption(f'{len(entries):,} matching retained evidence files. Original dated campaigns and supporting diagnostics are separate evidence; the index does not certify every historical run as final.')
    if entries.empty:return
    entries=entries.sort_values(['work_package','path'])
    p=st.selectbox('Select a file',entries.path.tolist(),format_func=lambda x:x.removeprefix('results/'),key=key+'_select')
    entry=entries[entries.path==p].iloc[0]
    path=rd.ROOT/p
    st.caption(f'{category_label(entry.work_package)} · {entry.format} · {entry.bytes/1024:,.1f} KiB · {entry.evidence_scope}')
    st.markdown('[View in tagged CPU repository]('+REPO+'/blob/v2.0-cpu/'+quote(p,safe='/')+')')
    if not path.is_file():st.error('The indexed evidence file is missing from this deployment.');return
    payload=path.read_bytes()
    suffix=path.suffix.lower()
    mime={'.csv':'text/csv','.json':'application/json','.pdf':'application/pdf','.png':'image/png','.svg':'image/svg+xml','.md':'text/markdown'}.get(suffix,'text/plain')
    st.download_button('Download original evidence',payload,file_name=path.name,mime=mime,key=key+'_original')
    with st.expander('File provenance'):
        st.code('SHA-256: '+entry.sha256+'\nPath: '+p,language='text')
        st.write('Matches packaged checksum:',hashlib.sha256(payload).hexdigest()==entry.sha256)
    try:
        if suffix=='.csv':generic_table(pd.read_csv(path,low_memory=False),key+'_file')
        elif suffix=='.json':json_preview(json.loads(payload.decode('utf-8')),key+'_file')
        elif suffix in ('.png','.svg'):st.image(str(path),use_container_width=True)
        elif suffix=='.pdf':
            paired=path.with_suffix('.png')
            if paired.is_file():st.image(str(paired),caption='PNG companion of the archived PDF',use_container_width=True)
            else:st.info('PDF report/figure is available via the original-evidence download above.')
        else:
            text=payload.decode('utf-8',errors='replace')
            if suffix=='.md':st.markdown(text[:100000])
            else:st.code(text[:100000],language='text')
            if len(text)>100000:st.caption('Preview truncated; original download is complete.')
    except (ValueError,TypeError,UnicodeError,pd.errors.EmptyDataError) as exc:
        st.info('This source cannot be rendered as a structured preview: '+str(exc)+'. The original file is still downloadable.')
