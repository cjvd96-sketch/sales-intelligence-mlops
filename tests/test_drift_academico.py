"""Pruebas complementarias; no modifican datos ni servicios."""
import numpy as np
import pandas as pd
import pytest
from scripts import validar_drift_academico as v


@pytest.fixture(scope='module')
def datos():
    return pd.read_parquet(v.TRAIN)


@pytest.fixture(scope='module')
def muestras(datos):
    return v.particionar(datos)


@pytest.fixture(scope='module')
def secuencia():
    p = pd.read_parquet(v.PRED)
    sim, diario = v.simular(p)
    return p.sort_values(v.KEYS).reset_index(drop=True), sim, diario


def test_particion_reproducible_y_conservacion(datos, muestras):
    a,b=muestras; aa,bb=v.particionar(datos)
    pd.testing.assert_frame_equal(a,aa); pd.testing.assert_frame_equal(b,bb)
    assert len(a)+len(b)==len(datos)
    assert not set(map(tuple,a[v.KEYS].to_numpy())) & set(map(tuple,b[v.KEYS].to_numpy()))
    pd.testing.assert_frame_equal(pd.concat([a,b]).sort_values(v.KEYS).reset_index(drop=True), datos.sort_values(v.KEYS).reset_index(drop=True))


def test_cuarenta_y_dos_predictores(muestras):
    a,b=muestras; result=v.mf.evaluar_data_drift(a,b,'control')
    assert len(result)==42 and set(result.Variable)==set(v.mf.FEATURES)


def test_inyeccion_promociones_y_preservacion(muestras):
    a,b=muestras; injected=v.inyectar(b)
    pd.testing.assert_frame_equal(b.drop(columns='onpromotion'),injected.drop(columns='onpromotion'))
    assert (b.onpromotion!=injected.onpromotion).any()
    result=v.mf.evaluar_data_drift(a,injected,'inyectado').set_index('Variable')
    assert result.loc['onpromotion','Estado_PSI']=='CRITICO'


def test_predicciones_y_objetivo(secuencia):
    original,sim,_=secuencia
    pd.testing.assert_series_equal(original.predicted_sales,sim.predicted_sales)
    for c in ['date','store_nbr','family','Periodo']:
        pd.testing.assert_series_equal(original[c],sim[c])
    np.testing.assert_allclose(sim.sales,original.sales*sim.factor)
    np.testing.assert_allclose(sim.error,sim.predicted_sales-sim.sales)
    np.testing.assert_allclose(sim.absolute_error,abs(sim.error))
    assert set(sim.factor)=={1.0,.85,.70}


def test_wape_diario_y_ventana(secuencia):
    _,sim,d=secuencia
    aggregated=sim.groupby('date').agg(error=('absolute_error','sum'),real=('sales','sum'))
    expected=100*aggregated.error/aggregated.real
    np.testing.assert_allclose(d.WAPE_Diario,expected.to_numpy())
    rolling=100*aggregated.error.rolling(7,min_periods=7).sum()/aggregated.real.rolling(7,min_periods=7).sum()
    np.testing.assert_allclose(d.WAPE_Movil_7D,rolling.to_numpy(),equal_nan=True)
    assert d.WAPE_Movil_7D.iloc[:6].isna().all()


def test_clasificacion_y_deteccion_integral(secuencia):
    _,sim,d=secuencia
    reference=v.mf.politica['performance']['reference_wape']
    assert all(v.mf.clasificar_degradacion(x,reference)==s for x,s in zip(d.WAPE_Movil_7D,d.Estado_Predictivo))
    assert v.mf.calcular_metricas_monitoreo(sim.loc[sim.fase=='Severo','sales'],sim.loc[sim.fase=='Severo','predicted_sales'])['WAPE'] > reference*1.25
    assert (d.loc[d.fase=='Severo','Estado_Predictivo']=='CRITICO').any()
    assert d.Dias_Criticos_Consecutivos.max() >= 3


def test_racha_temporal(secuencia):
    _,_,d=secuencia; streak=0
    for row in d.itertuples():
        streak=streak+1 if row.Periodo=='Monitoreo real' and row.Estado_Predictivo=='CRITICO' else 0
        assert row.Dias_Criticos_Consecutivos==streak


@pytest.mark.parametrize('estado,dias,calidad,esperada',[
    ('CRITICO',0,0,'EVALUAR REENTRENAMIENTO'),
    ('NORMAL',3,0,'EVALUAR REENTRENAMIENTO'),
    ('CRITICO',3,1,'VALIDAR DATOS'),
    ('NORMAL',0,0,'MANTENER MODELO')])
def test_decisiones_y_no_reentrenamiento(estado,dias,calidad,esperada):
    r=v.mf.decidir_reentrenamiento(estado,dias,0,calidad,0)
    assert r['Decision']==esperada and r['Reentrenar'] is False
