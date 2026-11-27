# Extrai Pedagogia (CINE 0113P01) e agregados por IES dos microdados 2009-2024 (cadastro de cursos). Nao altera originais.
import pandas as pd, glob, os, sys
from multiprocessing import Pool
BASE=r'C:\Users\Vilar\Desktop\Microdados\Censo'
OUT=r'C:\Users\Vilar\Desktop\Microdados\_painel\dados'
AGE=['QT_ING_0_17','QT_ING_18_24','QT_ING_25_29','QT_ING_30_34','QT_ING_35_39','QT_ING_40_49','QT_ING_50_59','QT_ING_60_MAIS']
QT=['QT_VG_TOTAL','QT_INSCRITO_TOTAL','QT_ING','QT_ING_FEM','QT_MAT','QT_MAT_FEM','QT_MAT_NOTURNO','QT_CONC',
    'QT_SIT_TRANCADA','QT_SIT_DESVINCULADO','QT_SIT_TRANSFERIDO','QT_SIT_FALECIDO','QT_ING_FIES','QT_ING_PROUNII','QT_ING_PROUNIP']+AGE
CAT=['NU_ANO_CENSO','NO_REGIAO','SG_UF','CO_MUNICIPIO','NO_MUNICIPIO','IN_CAPITAL','TP_DIMENSAO','TP_ORGANIZACAO_ACADEMICA','TP_REDE',
     'TP_CATEGORIA_ADMINISTRATIVA','CO_IES','CO_CURSO','NO_CURSO','CO_CINE_ROTULO','TP_GRAU_ACADEMICO','TP_MODALIDADE_ENSINO','TP_NIVEL_ACADEMICO']
def run(f):
    y=int(f[-8:-4])
    df=pd.read_csv(f,sep=';',encoding='latin1',usecols=lambda c:c in CAT+QT+['CO_CINE_ROTULO2'],low_memory=False).rename(columns={'CO_CINE_ROTULO2':'CO_CINE_ROTULO'})
    for q in QT:
        df[q]=pd.to_numeric(df[q],errors='coerce').fillna(0) if q in df else 0
    df['CO_CINE_ROTULO']=df['CO_CINE_ROTULO'].astype(str).str.replace('"','')
    df['NU_ANO_CENSO']=y
    ped=df[df.CO_CINE_ROTULO=='0113P01']
    ped.to_csv(f'{OUT}/ped_{y}.csv',index=False)
    d=df[df.TP_DIMENSAO.isin([1,2,4])]
    ead=d.TP_MODALIDADE_ENSINO==2; lic=d.TP_GRAU_ACADEMICO.isin([2,4]); grad=d.TP_NIVEL_ACADEMICO==1
    # agregados por IES (todas as graduacoes)
    g=lambda m: d[m].groupby('CO_IES').QT_MAT.sum()
    ies=pd.DataFrame({'MAT_TOTAL':g(grad),'MAT_EAD':g(grad&ead),'MAT_LIC':g(grad&lic),'MAT_LIC_EAD':g(grad&lic&ead),
                      'ING_TOTAL':d[grad].groupby('CO_IES').QT_ING.sum()}).fillna(0)
    ies['ANO']=y; ies.to_csv(f'{OUT}/ies_tot_{y}.csv')
    # contexto nacional
    ctx=d[grad].assign(LIC=lic[grad]).groupby(['TP_REDE','TP_MODALIDADE_ENSINO','LIC'])[['QT_ING','QT_MAT','QT_CONC']].sum().reset_index()
    ctx['ANO']=y; ctx.to_csv(f'{OUT}/ctx_{y}.csv',index=False)
    return y,len(df),len(ped),ped[ped.TP_DIMENSAO.isin([1,2,4])].QT_MAT.sum()
if __name__=='__main__':
    files=sorted(glob.glob(BASE+r'\*\dados\MICRODADOS_CADASTRO_CURSOS_*.CSV'))
    files=[f for f in files if not os.path.exists(OUT+'/ies_tot_'+f[-8:-4]+'.csv')]
    print(files,flush=True)
    with Pool(4) as p:
        for r in p.imap_unordered(run,files): print(r,flush=True)
