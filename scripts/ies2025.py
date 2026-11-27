import pandas as pd
D=r'C:\Users\Vilar\Desktop\Microdados\Censo\microdados_censo_educacao_superior_2025\dados'
cols=['TP_NIVEL_AGREGACAO','CO_IES','TP_MODALIDADE_ENSINO','TP_GRAU_ACADEMICO','TP_NIVEL_ACADEMICO','TP_REDE','QT_MAT','QT_ING','QT_CONC']
it=pd.read_csv(D+r'\ces2025_microdados_tabela_aluno.csv',sep=';',encoding='utf-8-sig',chunksize=300000,usecols=lambda c:c in cols,low_memory=False)
parts=[]
for c in it:
    c=c[c.TP_NIVEL_AGREGACAO==2]
    parts.append(c)
d=pd.concat(parts)
for q in ['QT_MAT','QT_ING','QT_CONC']: d[q]=pd.to_numeric(d[q],errors='coerce').fillna(0)
grad=d.TP_NIVEL_ACADEMICO==1; ead=d.TP_MODALIDADE_ENSINO==2; semi=d.TP_MODALIDADE_ENSINO==3; lic=d.TP_GRAU_ACADEMICO.isin([2,4])
g=lambda m: d[m].groupby('CO_IES').QT_MAT.sum()
ies=pd.DataFrame({'MAT_TOTAL':g(grad),'MAT_EAD':g(grad&ead),'MAT_SEMI':g(grad&semi),'MAT_LIC':g(grad&lic),'MAT_LIC_EAD':g(grad&lic&ead),'ING_TOTAL':d[grad].groupby('CO_IES').QT_ING.sum()}).fillna(0)
ies['ANO']=2025; ies.to_csv('dados/ies_tot_2025.csv')
ctx=d[grad].assign(LIC=lic[grad]).groupby(['TP_REDE','TP_MODALIDADE_ENSINO','LIC'])[['QT_ING','QT_MAT','QT_CONC']].sum().reset_index(); ctx['ANO']=2025
ctx.to_csv('dados/ctx_2025.csv',index=False); print(ctx)
