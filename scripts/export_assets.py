import json, pandas as pd, numpy as np
P=r'C:\Users\Vilar\Desktop\Microdados\_painel'
J=json.load(open(P+r'\dados\painel_data.json',encoding='utf-8'))
A=P+r'\assets'
def df(k): return pd.DataFrame(J[k])
N=df('N'); N.to_csv(A+r'\nacional.csv',index=False)
IU=df('IU'); IU.to_csv(A+r'\ies_uf.csv',index=False)
M=df('M'); M.to_csv(A+r'\municipios_oferta.csv',index=False)
ies=pd.DataFrame([{'id':int(k),**v} for k,v in J['IES'].items()]).rename(columns={'n':'nome','s':'sigla','m':'mantenedora','g':'grupo','o':'org','t':'tipo','p':'porte','l':'listado','e':'entrada'})
ies['nome']=ies.nome.str.replace(',',' ',regex=False)
[ies.__setitem__(c,ies[c].str.replace(',',' ',regex=False)) for c in ies.columns if ies[c].dtype==object]
ies.to_csv(A+r'\ies.csv',index=False)
mu=pd.DataFrame([{'mun':int(k),'nome':v[0],'uf':v[1],'lat':v[2],'lon':v[3],'cap':v[4]} for k,v in J['MUN'].items()])
mu.to_csv(A+r'\municipios_coord.csv',index=False)
T=df('T').merge(ies[['id','nome','sigla','grupo','tipo','org','rc','uf']].rename(columns={'id':'ies'}),on='ies',how='left')
T['ret_mun']=np.where(T.ead_mun25>0,(T.semi_mun/T.ead_mun25).clip(upper=9.99).round(3),0)
T['tipo']=T.tipo.fillna('').replace('', 'E. Sem tipologia (fora da base 2024)')
T.to_csv(A+r'\trajetorias_2026.csv',index=False)
# municipios: base EaD privada 2024 x oferta e-MEC 2026
E=df('EMUN').set_index('mun')
b=M[(M.ano==2025)].pivot_table(index='mun',columns='mod',values='mat',aggfunc='sum').fillna(0).rename(columns={1:'mat_pres25',2:'mat_ead25',3:'mat_semi25'})
b25=M[(M.ano==2025)].pivot_table(index='mun',columns='mod',values='ing',aggfunc='sum').fillna(0).rename(columns={1:'ing_pres25',2:'ing_ead25',3:'ing_semi25'})
X=b.join(b25,how='outer').join(E,how='outer').fillna(0)
X=X.join(mu.set_index('mun')[['nome','uf','lat','lon']],how='inner')
def st(r):
    if r.mat_ead25<=0: return 'Novo (sem EaD em 2025)' if r.semi>0 else 'Sem EaD em 2025'
    if r.semi>0 and r.pres>0: return 'Semipresencial e presencial'
    if r.semi>0: return 'Só semipresencial'
    if r.pres>0: return 'Só presencial'
    return 'Sem oferta ativa em 2026'
X['situacao']=X.apply(st,axis=1)
X=X[(X.mat_ead25>0)|(X.semi>0)|(X.pres>0)]
X=X.reset_index().rename(columns={'index':'mun'})
for c in ['mat_pres25','mat_ead25','mat_semi25','ing_pres25','ing_ead25','ing_semi25','semi','pres','ead_ext']: X[c]=X[c].astype(int)
X['nome']=X.nome.str.replace(',',' ',regex=False)
X.to_csv(A+r'\municipios_2026.csv',index=False)
print(X.situacao.value_counts()); print(X.groupby('situacao').mat_ead25.sum())
# oferta de cursos: Censo 2025 (situação) + e-MEC 2026
S=df('SIT25'); S['fonte']='Censo 2025'; S['sit']=S.sit.map({'1':'Em atividade','2':'Extinto','3':'Em extinção'}); S=S.rename(columns={'n':'cursos'})
S['rede']=S.rc.map({'PUB':'Pública','PCF':'Privada','PSF':'Privada'})
S=S.groupby(['fonte','mod','sit','rede']).cursos.sum().reset_index()
EC=df('EMEC'); EC['fonte']='e-MEC ago/2026'; EC['rede']=np.where(EC.priv==1,'Privada','Pública')
EC=EC.groupby(['fonte','mod','sit','rede']).cursos.sum().reset_index()
O=pd.concat([S,EC]); O['mod']=O['mod'].astype(int); O.to_csv(A+r'\oferta_cursos.csv',index=False); print(O)
json.dump({'type':'uf','features':J['GEO']},open(A+r'\uf_geo.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import os
for f in os.listdir(A): print(f, os.path.getsize(os.path.join(A,f))//1024,'KB')
