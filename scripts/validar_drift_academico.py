"""Validaciones académicas aisladas; no carga modelos ni consulta servicios."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from monitoring import monitoring_functions as mf
from monitoring.run_monitoring import evaluar_monitoreo_temporal

TRAIN = ROOT / 'data/processed/train.parquet'
BASE = ROOT / 'data/baseline/baseline_train.parquet'
PRED = ROOT / 'reports/monitoring/20261207T003010360971Z/predicciones.parquet'
POLICY = ROOT / 'monitoring/monitoring_policy.json'
KEYS = ['date', 'store_nbr', 'family']


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def particionar(df, seed=42):
    """Mitades por año, mes, día semanal, tienda y familia; impares alternados."""
    d = df.sort_values(KEYS).reset_index(drop=True).copy()
    dt = pd.to_datetime(d.date)
    strata = pd.DataFrame({'year':dt.dt.year, 'month':dt.dt.month, 'weekday':dt.dt.dayofweek,
                           'store':d.store_nbr, 'family':d.family})
    rng = np.random.default_rng(seed)
    groups = strata.groupby(list(strata.columns), sort=True, dropna=False).indices
    side = np.zeros(len(d), dtype=np.int8)
    odd = 0
    for indices in groups.values():
        indices = rng.permutation(indices)
        n = len(indices) // 2
        if len(indices) % 2:
            n += odd % 2
            odd += 1
        side[indices[:n]] = 1
    return d.loc[side == 0].copy(), d.loc[side == 1].copy()


def inyectar(df):
    result = df.copy(deep=True)
    result['onpromotion'] = np.ceil(result['onpromotion'] * 3.0)
    return result


def simular(df):
    """46 días: control 1–14, moderado 15–29, severo 30–46."""
    d = df.sort_values(KEYS).reset_index(drop=True).copy(deep=True)
    d['date'] = pd.to_datetime(d['date'])
    dates = sorted(d.date.unique())
    if len(dates) != 46 or not pd.Series(dates).diff().dropna().eq(pd.Timedelta(days=1)).all():
        raise ValueError('Se requieren exactamente 46 días consecutivos de la ejecución corregida')
    levels = {day: (('Control', 1.0) if i < 14 else ('Moderado', .85) if i < 29 else ('Severo', .70)) for i, day in enumerate(dates)}
    d['fase'] = d.date.map(lambda x: levels[x][0])
    d['factor'] = d.date.map(lambda x: levels[x][1])
    d['sales'] = d['sales'] * d['factor']
    d['error'] = d.predicted_sales - d.sales
    d['absolute_error'] = d.error.abs()
    # La primera semana es referencia de calentamiento; persistencia empieza luego.
    ref, actual = d[d.date.isin(dates[:7])], d[~d.date.isin(dates[:7])]
    diario, persistencia, _ = evaluar_monitoreo_temporal(ref, actual, mf.politica['performance']['reference_wape'])
    diary_phase = d.groupby('date', as_index=False).agg(fase=('fase','first'), factor=('factor','first'))
    diario = diario.merge(diary_phase, on='date')
    diario = diario.merge(persistencia[['date','Dias_Criticos_Consecutivos']], on='date', how='left')
    diario['Dias_Criticos_Consecutivos'] = diario['Dias_Criticos_Consecutivos'].fillna(0).astype(int)
    diario['Degradacion_Relativa_Pct'] = (diario.WAPE_Movil_7D / mf.politica['performance']['reference_wape'] - 1) * 100
    for idx, row in diario.iterrows():
        acumulado = d[d.date <= row.date]
        wape = mf.calcular_metricas_monitoreo(acumulado.sales, acumulado.predicted_sales)['WAPE']
        estado = mf.clasificar_degradacion(wape, mf.politica['performance']['reference_wape'])
        decision = mf.decidir_reentrenamiento(estado, int(row.Dias_Criticos_Consecutivos), 0, 0, 0)
        diario.loc[idx, 'WAPE_Global_Acumulado'] = wape
        diario.loc[idx, 'Estado_Global_Acumulado'] = estado
        diario.loc[idx, 'Decision_Simulada'] = decision['Decision']
        diario.loc[idx, 'Reentrenar'] = decision['Reentrenar']
    return d, diario


def decisiones():
    inputs = {'global_critico':('CRITICO',0,0,0,0), 'persistencia':('NORMAL',3,0,0,0),
              'prioridad_calidad':('CRITICO',3,0,1,0), 'control':('NORMAL',0,0,0,0)}
    return {k:{'entrada':v,'resultado':mf.decidir_reentrenamiento(*v)} for k,v in inputs.items()}


def main(out):
    out = Path(out)
    if not out.is_dir() or any(p.name != 'hashes_iniciales.json' for p in out.iterdir()):
        raise ValueError('Se requiere carpeta de ejecución exclusiva sin resumen previo')
    before = {str(p.relative_to(ROOT)):sha(p) for p in [TRAIN,BASE,PRED,POLICY]}
    train = pd.read_parquet(TRAIN); base = pd.read_parquet(BASE); pred = pd.read_parquet(PRED)
    assert len(mf.FEATURES)==42 and set(mf.FEATURES).issubset(train.columns)
    assert not train.duplicated(KEYS).any() and not pred.duplicated(KEYS).any()
    pd.testing.assert_frame_equal(train[mf.FEATURES].reset_index(drop=True),base[mf.FEATURES].reset_index(drop=True),check_dtype=False)
    assert pred[['sales','predicted_sales','error','absolute_error']].notna().all().all()
    assert np.isfinite(pred[['sales','predicted_sales','error','absolute_error']]).all().all()
    assert np.allclose(pred.error,pred.predicted_sales-pred.sales) and np.allclose(pred.absolute_error,pred.error.abs())
    a,b = particionar(train); inj = inyectar(b)
    assert len(a)+len(b)==len(train) and not set(map(tuple,a[KEYS].to_numpy())) & set(map(tuple,b[KEYS].to_numpy()))
    pd.testing.assert_frame_equal(b.drop(columns='onpromotion'),inj.drop(columns='onpromotion'))
    ctrl=mf.evaluar_data_drift(a,b,'Control disjunto'); drift=mf.evaluar_data_drift(a,inj,'Inyectado')
    ctrl.to_csv(out/'data_drift_control.csv',index=False); drift.to_csv(out/'data_drift_inyectado.csv',index=False)
    def composicion(d, name):
        t=d.copy(); t['year']=pd.to_datetime(t.date).dt.year; t['month']=pd.to_datetime(t.date).dt.month; t['weekday']=pd.to_datetime(t.date).dt.dayofweek
        return t.groupby(['year','month','weekday','store_nbr','family'],dropna=False).size().rename(name)
    composition=pd.concat([composicion(a,'A'),composicion(b,'B')],axis=1).fillna(0).astype(int).reset_index()
    composition.to_csv(out/'composicion_muestras.csv',index=False)
    sim,diario=simular(pred); diario.to_csv(out/'concept_drift_temporal.csv',index=False)
    pd.testing.assert_series_equal(sim.predicted_sales,pred.sort_values(KEYS).reset_index(drop=True).predicted_sales)
    policy=decisiones(); (out/'decisiones_politica.json').write_text(json.dumps(policy,indent=2,ensure_ascii=False),encoding='utf8')
    p=ctrl[['Variable','PSI']].merge(drift[['Variable','PSI']],on='Variable',suffixes=('_control','_inyectado')).sort_values('PSI_inyectado',ascending=True)
    fig,ax=plt.subplots(figsize=(13,13)); y=np.arange(len(p)); ax.barh(y-.2,p.PSI_control,height=.4,label='Control disjunto'); ax.barh(y+.2,p.PSI_inyectado,height=.4,label='Intervención en promociones'); ax.set_yticks(y,p.Variable); ax.axvline(.1,color='#db9b25',ls='--',label='Advertencia 0,10'); ax.axvline(.25,color='#bd3e3e',ls='--',label='Crítico 0,25'); ax.set(xlabel='PSI (sin unidades)',title='Data Drift: control e intervención sintética'); ax.legend(); fig.tight_layout(); fig.savefig(out/'psi_comparativo.png',dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(13,6)); ax.plot(diario.date,diario.WAPE_Diario,alpha=.55,label='WAPE diario'); ax.plot(diario.date,diario.WAPE_Movil_7D,lw=2,label='WAPE móvil de 7 días'); ref=mf.politica['performance']['reference_wape']; ax.axhline(ref,color='#33804b',ls='--',label='Referencia'); ax.axhline(ref*1.1,color='#db9b25',ls='--',label='Advertencia +10 %'); ax.axhline(ref*1.25,color='#bd3e3e',ls='--',label='Crítico +25 %');
    for phase,color in [('Control','#d8f0df'),('Moderado','#fff0c3'),('Severo','#fbdcdb')]:
        seg=diario[diario.fase==phase]; ax.axvspan(seg.date.min(),seg.date.max()+pd.Timedelta(hours=23),color=color,alpha=.45,label=phase)
    critical=diario[diario.Estado_Predictivo=='CRITICO']; ax.scatter(critical.date,critical.WAPE_Movil_7D,s=15,c='#bd3e3e',zorder=5,label='Día crítico'); persist=diario[diario.Dias_Criticos_Consecutivos>=3]
    if len(persist): ax.axvline(persist.date.iloc[0],color='purple',ls=':',label='Primera persistencia de 3 días')
    ax.set(title='Concept Drift sintético sobre datos históricos',xlabel='Fecha del lote diario',ylabel='WAPE (%)'); ax.legend(ncol=2,fontsize=8); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(out/'concept_drift_temporal.png',dpi=180); plt.close(fig)
    summary={'seed':42,'input_sha256':before,'final_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [TRAIN,BASE,PRED,POLICY]},'train_records':len(train),'sample_a':len(a),'sample_b':len(b),'strata':len(composition),'strata_missing_one_sample':int(((composition.A==0)|(composition.B==0)).sum()),'max_stratum_difference':int((composition.A-composition.B).abs().max()),'train_min':str(train.date.min()),'train_max':str(train.date.max()),'features':len(mf.FEATURES),'nulls_train':int(train.isna().sum().sum()),'changed_promotions':int((b.onpromotion!=inj.onpromotion).sum()),'control_states':ctrl.Estado_PSI.value_counts().to_dict(),'injected_states':drift.Estado_PSI.value_counts().to_dict(),'promotion_control':ctrl.loc[ctrl.Variable=='onpromotion',['PSI','Estado_PSI']].to_dict('records')[0],'promotion_injected':drift.loc[drift.Variable=='onpromotion',['PSI','Estado_PSI']].to_dict('records')[0],'phase_dates':{str(k):{'start':str(g.date.min()),'end':str(g.date.max()),'days':len(g)} for k,g in diario.groupby('fase')},'phase_wape':{str(k):mf.calcular_metricas_monitoreo(g.sales,g.predicted_sales)['WAPE'] for k,g in sim.groupby('fase')},'max_critical_streak':int(diario.Dias_Criticos_Consecutivos.max()),'first_persistence':str(persist.date.iloc[0]) if len(persist) else None,'decisiones':policy}
    (out/'resumen.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding='utf8')
    print(json.dumps(summary,indent=2,ensure_ascii=False,default=str))


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output-dir',required=True); args=parser.parse_args(); main(args.output_dir)
