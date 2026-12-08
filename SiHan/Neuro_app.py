import random
import statistics
import csv
import argparse

POINTS = [(1,4),(4,4),(8,4)]

def population(seed):
    r = random.Random(seed)
    c = r.choice([2,4,7])
    cells = [(x,y) for x in range(10) for y in range(10)]
    ranked = sorted(cells,key=lambda p:abs(p[0]-c)+r.random()*3)
    targets = set(ranked[:50])
    return [(x,y,r.randint(40,80),(x,y) in targets) for x,y in cells]

def signal(x,y,e,i):
    return max(0,i-5*(abs(x-POINTS[e][0])+abs(y-POINTS[e][1])))

def measure(pop,e,i):
    active = [t for x,y,s,t in pop if signal(x,y,e,i)>=s]
    return (2*sum(active),2*sum(not t for t in active),e,i)

def key(v):
    a,b,e,i=v
    return (max(0,80-a),max(0,b-75),b,-a,i,e)

def feedback(pop,e):
    lo,hi=0,20
    trace=[]
    while lo<hi:
        m=(lo+hi)//2
        v=measure(pop,e,m*5); trace.append(v)
        if v[0]>=80: hi=m
        else: lo=m+1
    trace.append(measure(pop,e,lo*5))
    return trace[-1],trace

def experiments(seed, fixed_point=2):
    if fixed_point not in (1,2,3): raise ValueError("Point : 1, 2 ou 3")
    fixed = fixed_point - 1
    p=population(seed)
    scans=[[measure(p,e,i) for i in range(0,101,5)] for e in range(3)]
    a=min(scans[fixed],key=key)
    candidates=[feedback(p,e) for e in range(3)]
    b=candidates[fixed][0]
    c=[min(s,key=key) for s in scans]
    d=min((v for v,t in candidates),key=key)
    return a,b,c,d,min(c,key=key),candidates

def success(v): return v[0]>=80 and v[1]<=75

def validation(n=1000, fixed_point=2):
    rows=[]
    for seed in range(n):
        a,b,c,d,f,t=experiments(seed, fixed_point)
        rows.append((a,b,d,f,len(t[fixed_point-1][1]),sum(len(z[1]) for z in t)))
    stats=[(statistics.mean(r[j][0] for r in rows),statistics.mean(r[j][1] for r in rows),100*sum(success(r[j]) for r in rows)/n) for j in range(4)]
    return rows,stats

def export(rows,path):
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['Population']+[f'{m}_{k}' for m in ['A','B','D','Exhaustif'] for k in ['Cibles','Non_cibles','Point','Intensite']]+['Essais_B','Essais_D'])
        for s,r in enumerate(rows): w.writerow([s]+[x for v in r[:4] for x in (v[0],v[1],v[2]+1,v[3]/100)]+list(r[4:]))

import io
import time
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Neurostimulation adaptative — V2", layout="wide")
st.title("Neurostimulation adaptative — V2")
st.caption("Modèle virtuel · 100 neurones · 3 points de stimulation")
st.info("Critères : au moins 80 % de neurones ciblés et au plus 75 % de non ciblés. Simulation pédagogique, sans unité clinique ni patient réel.")
seed=int(st.sidebar.number_input("Population", value=42, step=1))
fixed=st.sidebar.selectbox("Point fixe A/B", [1,2,3], index=1, format_func=lambda x:f"P{x}")
mode=st.sidebar.radio("Expérience", ["Manuelle", "A — Point fixe", "B — Intensité adaptative", "C — Recherche exhaustive", "D — Intégré", "E — 1000 simulations"])
p=population(seed)

def chart(v):
    _,_,e,i=v
    fig=go.Figure()
    for target,color,label in [(True,"#e5b62e","Ciblés"),(False,"#c94e49","Non ciblés")]:
        for on in [True,False]:
            cells=[(x,y,s) for x,y,s,t in p if t==target and (signal(x,y,e,i)>=s)==on]
            fig.add_scatter(x=[c[0] for c in cells],y=[c[1] for c in cells],mode="markers",name=label+ (" activés" if on else " inactifs"), marker=dict(size=16,color=color,symbol="circle" if on else "circle-open",line=dict(width=2,color=color)),customdata=[c[2] for c in cells],hovertemplate="Seuil : %{customdata}<extra></extra>")
    for j,(x,y) in enumerate(POINTS):
        fig.add_scatter(x=[x],y=[y],mode="markers+text",text=[f"P{j+1}"],textposition="top center",showlegend=False,marker=dict(symbol="circle-open",size=30,color="#245b9a" if j==e else "#888",line=dict(width=3)))
    fig.update_layout(height=520,xaxis=dict(range=[-0.7,9.7],dtick=1),yaxis=dict(range=[9.7,-0.7],dtick=1,scaleanchor="x",scaleratio=1),legend=dict(orientation="h"),margin=dict(l=10,r=10,t=20,b=10))
    return fig

def table_rows(trace):
    return pd.DataFrame([{"Essai":k+1,"Point":f"P{v[2]+1}","Intensité":v[3],"Ciblés (%)":v[0],"Non ciblés (%)":v[1],"Réussite":success(v)} for k,v in enumerate(trace)])

@st.cache_data(show_spinner=False)
def cached_validation(fixed):
    return validation(1000,fixed)

if mode.startswith("E"):
    st.session_state.pop("animation_v2",None)
    if st.button("Lancer 1000 simulations"):
        with st.spinner("Calcul en cours…"):
            st.session_state["validation"]=(fixed,cached_validation(fixed))
    if "validation" in st.session_state:
        used,(rows,stats)=st.session_state["validation"]
        st.subheader(f"Résultats — A/B : P{used}")
        df=pd.DataFrame([{"Algorithme":m,"Ciblés (%)":a,"Non ciblés (%)":b,"Réussite (%)":s,"Essais moyens":n} for m,(a,b,s),n in zip(["A","B","D","C"],stats,[21,statistics.mean(r[4] for r in rows),statistics.mean(r[5] for r in rows),63])])
        st.dataframe(df,hide_index=True)
        st.bar_chart(df.set_index("Algorithme")[["Réussite (%)"]])
        buf=io.StringIO(); w=csv.writer(buf)
        w.writerow(["Population"]+[f"{m}_{k}" for m in ["A","B","D","Exhaustif"] for k in ["Cibles","Non_cibles","Point","Intensite"]]+["Essais_B","Essais_D"])
        for s,r in enumerate(rows): w.writerow([s]+[x for v in r[:4] for x in (v[0],v[1],v[2]+1,v[3]/100)]+list(r[4:]))
        st.download_button("Exporter CSV",buf.getvalue().encode("utf-8-sig"),file_name=f"resultats_neuro_P{used}.csv",mime="text/csv")
else:
    def render_result(v, trace=None, step=None):
        l,r=st.columns([3,2])
        with l:
            st.plotly_chart(chart(v),use_container_width=True)
        with r:
            st.metric("Neurones ciblés activés",f"{v[0]} %")
            st.metric("Neurones non ciblés activés",f"{v[1]} %")
            st.write(f"Point P{v[2]+1} · Intensité {v[3]}/100")
            if success(v): st.success("Critères atteints")
            else: st.warning("Critères non atteints")
            if trace is not None:
                st.dataframe(table_rows(trace[:min(step+1,len(trace))]),hide_index=True,height=300)

    if mode=="Manuelle":
        st.session_state.pop("animation_v2",None)
        e=st.sidebar.selectbox("Point affiché",[1,2,3],index=fixed-1)-1
        i=st.sidebar.slider("Intensité",0,100,100,5)
        render_result(measure(p,e,i))
    else:
        a,b,c,d,f,t=experiments(seed,fixed)
        if mode.startswith("A"): trace=[measure(p,fixed-1,i) for i in range(0,101,5)]; best=a; delay=.25
        elif mode.startswith("B"): trace=t[fixed-1][1]; best=b; delay=1.4
        elif mode.startswith("C"): trace=[measure(p,e,i) for e in range(3) for i in range(0,101,5)]; best=f; delay=.1
        else: trace=[v for _,tr in t for v in tr]; best=d; delay=.65
        config=(seed,fixed,mode)
        if st.session_state.get("animation_v2",{}).get("config") != config:
            st.session_state.animation_v2=dict(config=config,step=0,playing=True,last=time.monotonic())
        st.write(f"Nombre d’essais de la recherche : **{len(trace)}**")
        speed=st.sidebar.select_slider("Vitesse de lecture",options=[0.5,1.0,2.0],value=1.0,format_func=lambda x:f"{x:g}×")

        @st.fragment(run_every=0.1 if st.session_state.animation_v2["playing"] else None)
        def animation():
            state=st.session_state.animation_v2
            now=time.monotonic()
            # Advance only one frame at a time, even if a browser update is slow.
            if state["playing"] and now-state["last"] >= delay/speed:
                state["step"]+=1
                state["last"]=now
                if state["step"]>=len(trace):
                    state["step"]=len(trace)
                    state["playing"]=False
                    st.rerun()
            c1,c2,c3,c4=st.columns(4)
            if c1.button("▶ Lecture",disabled=state["playing"],use_container_width=True):
                if state["step"]>=len(trace): state["step"]=0
                state.update(playing=True,last=time.monotonic())
                st.rerun()
            if c2.button("⏸ Pause",disabled=not state["playing"],use_container_width=True):
                state["playing"]=False
                st.rerun()
            if c3.button("↻ Recommencer",use_container_width=True):
                state.update(step=0,playing=True,last=time.monotonic())
                st.rerun()
            if c4.button("Résultat final",use_container_width=True):
                state.update(step=len(trace),playing=False)
                st.rerun()
            step=state["step"]
            if not state["playing"]:
                selected=st.slider("Étape (dernière = résultat retenu)",0,len(trace),value=step,key=f"manual_{seed}_{fixed}_{mode}_{step}")
                if selected!=step:
                    state["step"]=selected
                    st.rerun(scope="fragment")
            finished=step==len(trace)
            v=best if finished else trace[step]
            st.progress(1.0 if finished else (step+1)/len(trace),text="Recherche terminée — résultat retenu" if finished else f"Essai {step+1}/{len(trace)}")
            if not finished and mode.startswith(("B","D")):
                if step+1<len(trace) and trace[step+1][2]==v[2]:
                    nxt=trace[step+1][3]
                    st.caption("Décision : "+("augmenter" if nxt>v[3] else "diminuer" if nxt<v[3] else "confirmer")+" l’intensité")
                else: st.caption("Fin de recherche au point")
            render_result(v,trace,step)
        animation()
