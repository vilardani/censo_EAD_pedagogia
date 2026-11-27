# Unidade de análise = oferta: curso EaD de Pedagogia x local de oferta (polo) com matrícula no Censo 2025, rede privada.
# Destino em 2026 pela oferta ativa no e-MEC (16/08/2026), comparando código do endereço (polo) e município.
import pandas as pd, numpy as np
P = r'C:\Users\Vilar\Desktop\Microdados\_painel'; R = r'C:\Users\Vilar\Desktop\Microdados'
src = open(P + r'\build_data.py', encoding='utf-8').read()
exec(src[src.index('def read_emec'):src.index('# ---------- e-MEC ago/2026')])

a = pd.read_csv(P + r'\dados\ped_aluno_2025_raw.csv', dtype=str); a = a[a.TP_NIVEL_AGREGACAO == '3']
for q in ['QT_MAT', 'QT_ING']: a[q] = pd.to_numeric(a[q], errors='coerce').fillna(0)
of = a[(a.TP_MODALIDADE_ENSINO == '2') & (a.TP_REDE == '2') & (a.QT_MAT > 0)].copy()
of = of.rename(columns={'CO_IES': 'ies', 'CO_CURSO': 'curso', 'CO_LOCAL_OFERTA': 'polo', 'CO_MUNICIPIO_LO': 'mun', 'SG_UF_LO': 'uf', 'QT_MAT': 'mat25', 'QT_ING': 'ing25'})
of = of[['ies', 'curso', 'polo', 'mun', 'uf', 'mat25', 'ing25']]
of['mun'] = pd.to_numeric(of.mun, errors='coerce').fillna(0).astype(int)

EM = []
for f, m in [('A DISTANCIA', 2), ('PRESENCIAL', 1), ('SEMIPRESENCIAL', 3)]:
    x = read_emec(R + rf'\MEC\DADOS EMEC 16082026\CONSULTA EMEC PEDAGOGIA {f}.csv'); x = x[x['Código Rótulo CINE'] == '0113P01'].copy(); x['mod'] = m; EM.append(x)
EM = pd.concat(EM)
EM['ies'] = EM['Código da IES']; EM['polo'] = EM['Código do Endereço']
EM['mun'] = pd.to_numeric(EM['Código do Município'], errors='coerce').fillna(0).astype(int)
at = EM[EM['Situação do Curso'] == 'Em atividade']
EM['ini_ok'] = EM['Início Funcionamento'].fillna('').str.match(r'^\d{2}/\d{2}/\d{4}$')
at = EM[EM['Situação do Curso'] == 'Em atividade']
semi_all, pres = at[at['mod'] == 3], at[at['mod'] == 1]
semi_ini = semi_all[semi_all.ini_ok]
print('semi polos: todos', semi_all.drop_duplicates(['ies','polo']).shape[0], 'com data de início', semi_ini.drop_duplicates(['ies','polo']).shape[0])

ies = pd.read_csv(P + r'\assets\ies.csv', dtype=str).set_index('id')
grp = ies.grupo.to_dict(); gsize = ies.groupby('grupo').size().to_dict()
P_mun = set(zip(pres.ies, pres.mun))

def classifica(semi):
    S_polo = set(zip(semi.ies, semi.polo)); S_mun = set(zip(semi.ies, semi.mun))
    ativo = set(semi.ies) | set(pres.ies); G_mun = {(grp.get(i, i), m) for i, m in S_mun | P_mun}
    def f(r):
        if (r.ies, r.polo) in S_polo: return 'O1'
        if (r.ies, r.mun) in S_mun: return 'O2'
        if (r.ies, r.mun) in P_mun: return 'O3'
        g = grp.get(r.ies, r.ies)
        if (g, r.mun) in G_mun and gsize.get(g, 1) > 1: return 'O4'
        if r.ies in ativo: return 'O5'
        return 'O6'
    return of.apply(f, axis=1)
of['destino'] = classifica(semi_all)
of['destino_ini'] = classifica(semi_ini)

# novas ofertas semipresenciais: polo de IES privada em município onde ela não tinha EaD em 2025
ead_mun = set(zip(of.ies, of.mun))
sp = semi_all[semi_all['Categoria Administrativa'].str.startswith('Privada')].sort_values('ini_ok', ascending=False).drop_duplicates(['ies', 'polo'])
nov = sp[[(i, m) not in ead_mun for i, m in zip(sp.ies, sp.mun)]].copy()
nov = pd.DataFrame({'ies': nov.ies, 'curso': nov['Código do Curso'], 'polo': nov.polo, 'mun': nov.mun, 'uf': nov.UF, 'mat25': 0, 'ing25': 0,
                    'destino': 'N', 'destino_ini': np.where(nov.ini_ok, 'N', 'Nx')})
O = pd.concat([of, nov], ignore_index=True)
O = O.join(ies[['grupo', 'tipo']], on='ies')
T = pd.read_csv(P + r'\assets\trajetorias_2026.csv', dtype=str).set_index('ies')
O['traj_ies'] = O.ies.map(T.traj).fillna('')
O['tipo'] = O.tipo.fillna('')
O.loc[O.tipo == '', 'tipo'] = 'E. Sem tipologia (fora da base 2024)'
for c in ['grupo', 'tipo']: O[c] = O[c].fillna('').str.replace(',', ' ', regex=False).str.replace('"', '', regex=False)
O['mat25'] = O.mat25.astype(int); O['ing25'] = O.ing25.astype(int)
O[['ies', 'curso', 'polo', 'mun', 'uf', 'mat25', 'ing25', 'destino', 'destino_ini', 'traj_ies', 'tipo', 'grupo']].to_csv(P + r'\assets\ofertas_2026.csv', index=False)
print(pd.crosstab(O.destino, O.destino_ini, margins=True))

# por IES
T['n_of25'] = of.groupby('ies').size().reindex(T.index).fillna(0).astype(int)
T['semi_polos'] = semi_all.drop_duplicates(['ies', 'polo']).groupby('ies').size().reindex(T.index).fillna(0).astype(int)
T['semi_polos_ini'] = semi_ini.drop_duplicates(['ies', 'polo']).groupby('ies').size().reindex(T.index).fillna(0).astype(int)
T['of_mant'] = of[of.destino.isin(['O1', 'O2'])].groupby('ies').size().reindex(T.index).fillna(0).astype(int)
T['of_mant_ini'] = of[of.destino_ini.isin(['O1', 'O2'])].groupby('ies').size().reindex(T.index).fillna(0).astype(int)
T.reset_index().to_csv(P + r'\assets\trajetorias_2026.csv', index=False)

# municípios: IES semipresenciais com data de início e situação alternativa
Mx = pd.read_csv(P + r'\assets\municipios_2026.csv')
si = semi_ini.groupby('mun').ies.nunique()
Mx['semi_ini'] = Mx.mun.map(si).fillna(0).astype(int)
def st(r):
    if r.mat_ead25 <= 0: return 'Novo (sem EaD em 2025)' if r.semi_ini > 0 else 'Sem EaD em 2025'
    if r.semi_ini > 0 and r.pres > 0: return 'Semipresencial e presencial'
    if r.semi_ini > 0: return 'Só semipresencial'
    if r.pres > 0: return 'Só presencial'
    return 'Sem oferta ativa em 2026'
Mx['situacao_ini'] = Mx.apply(st, axis=1)
Mx.to_csv(P + r'\assets\municipios_2026.csv', index=False)
print(Mx[Mx.mat_ead25 > 0].situacao_ini.value_counts())

# situação dos cursos: semipresencial e-MEC separado por data de início
oc = pd.read_csv(P + r'\assets\oferta_cursos.csv')
oc = oc[~((oc.fonte == 'e-MEC ago/2026') & (oc['mod'] == 3) & (oc.sit == 'Em atividade'))]
sc = semi_all.groupby('Código do Curso').agg(ini_ok=('ini_ok', 'any'), **{'Categoria Administrativa': ('Categoria Administrativa', 'first')}).reset_index()
sc['rede'] = np.where(sc['Categoria Administrativa'].str.startswith('Privada'), 'Privada', 'Pública')
sc['sit'] = np.where(sc.ini_ok, 'Em atividade (com data de início)', 'Em atividade (não iniciado)')
add = sc.groupby(['sit', 'rede']).size().rename('cursos').reset_index(); add['fonte'] = 'e-MEC ago/2026'; add['mod'] = 3
oc = pd.concat([oc, add[['fonte', 'mod', 'sit', 'rede', 'cursos']]]); oc.to_csv(P + r'\assets\oferta_cursos.csv', index=False); print(oc.tail(6))
