# Consolida Pedagogia (CINE 0113P01) 2009-2025 + e-MEC (ago/2026) em um JSON para o painel.
# Entradas: _painel/dados/ped_YYYY.csv (2009-2024), ped_aluno_2025_raw.csv, ped_curso_2025_raw.csv,
#           ies_tot_YYYY.csv, ctx_YYYY.csv, exposicao_regulatoria_pedagogia_ead_resultados.xlsx, e-MEC, geo/.
import pandas as pd, numpy as np, json, glob, os, re
R = r'C:\Users\Vilar\Desktop\Microdados'
P = R + r'\_painel'
D = P + r'\dados'
AGE25 = ['QT_ING_25_29', 'QT_ING_30_34', 'QT_ING_35_39', 'QT_ING_40_49', 'QT_ING_50_59', 'QT_ING_60_MAIS']
MET = ['ing', 'mat', 'conc', 'tranc', 'desv', 'transf', 'falec', 'ingf', 'ing25', 'fies', 'prouni']

def rc(rede, cat):
    rede = pd.to_numeric(rede, errors='coerce'); cat = pd.to_numeric(cat, errors='coerce')
    # 2013: TP_REDE vem vazio no microdado; inferir pela categoria (1-3 e 7 = públicas)
    rede = rede.where(rede.notna(), np.where(cat.isin([1, 2, 3, 7]), 1, 2))
    return np.where(rede == 1, 'PUB', np.where(cat.isin([4, 6]), 'PCF', 'PSF'))

rows = []; nat = []
# ---------- 2009-2024 ----------
for y in range(2009, 2025):
    d = pd.read_csv(f'{D}/ped_{y}.csv', low_memory=False)
    d['rc'] = rc(d.TP_REDE, d.TP_CATEGORIA_ADMINISTRATIVA)
    loc = d[d.TP_DIMENSAO.isin([1, 2, 4])].copy()
    loc['ing25'] = loc[AGE25].sum(axis=1)
    loc['prouni'] = loc.QT_ING_PROUNII + loc.QT_ING_PROUNIP
    loc = loc.rename(columns={'QT_ING': 'ing', 'QT_MAT': 'mat', 'QT_CONC': 'conc', 'QT_SIT_TRANCADA': 'tranc',
                              'QT_SIT_DESVINCULADO': 'desv', 'QT_SIT_TRANSFERIDO': 'transf', 'QT_SIT_FALECIDO': 'falec',
                              'QT_ING_FEM': 'ingf', 'QT_ING_FIES': 'fies'})
    loc['uf'] = loc.SG_UF.fillna('EX'); loc['mun'] = loc.CO_MUNICIPIO.fillna(0).astype(int)
    loc['mod'] = loc.TP_MODALIDADE_ENSINO.astype(int); loc['ies'] = loc.CO_IES.astype(int); loc['curso'] = loc.CO_CURSO.astype(int)
    loc['ano'] = y
    rows.append(loc[['ano', 'uf', 'mun', 'mod', 'rc', 'ies', 'curso'] + MET])
    vg = d[d.TP_DIMENSAO.isin([1, 3])].groupby(['TP_MODALIDADE_ENSINO', 'rc'])[['QT_VG_TOTAL', 'QT_INSCRITO_TOTAL']].sum()
    vg.columns = ['vagas', 'insc']; vg = vg.reset_index().rename(columns={'TP_MODALIDADE_ENSINO': 'mod'}); vg['ano'] = y
    nat.append(vg)

# ---------- 2025 (novo formato: tabela aluno nível local de oferta + tabela curso) ----------
a0 = pd.read_csv(f'{D}/ped_aluno_2025_raw.csv', dtype=str)
num = ['QT_ING', 'QT_MAT', 'QT_CONC', 'QT_SIT_ALUNO_MAT_TRANCADA', 'QT_SIT_ALUNO_DESVINCULADO', 'QT_SIT_ALUNO_TRANSFERIDO',
       'QT_SIT_ALUNO_FALECIDO', 'QT_ING_FEM', 'QT_ING_FIES', 'QT_ING_PROUNII', 'QT_ING_PROUNIP'] + AGE25
# nível 2 usa '.' como separador de milhar; nível 3 usa '-' para células suprimidas (<=3)
for q in num: a0[q] = pd.to_numeric(a0[q].str.replace('.', '', regex=False), errors='coerce').fillna(0)
a0['ing25'] = a0[AGE25].sum(axis=1); a0['prouni'] = a0.QT_ING_PROUNII + a0.QT_ING_PROUNIP
PROF = ['QT_ING_FEM', 'QT_ING_FIES', 'ing25', 'prouni']
lv2 = a0[a0.TP_NIVEL_AGREGACAO == '2'].set_index('CO_CURSO')[PROF + ['QT_ING']]
a = a0[a0.TP_NIVEL_AGREGACAO == '3'].copy()
# perfil dos ingressantes: total do curso (nível 2) rateado pelos locais de oferta segundo a participação nos ingressantes
share = a.QT_ING / a.groupby('CO_CURSO').QT_ING.transform('sum').replace(0, np.nan)
for q in PROF: a[q] = (a.CO_CURSO.map(lv2[q]) * share).fillna(0)
a['rc'] = rc(a.TP_REDE, a.TP_CATEGORIA_ADMINISTRATIVA)
a = a.rename(columns={'QT_ING': 'ing', 'QT_MAT': 'mat', 'QT_CONC': 'conc', 'QT_SIT_ALUNO_MAT_TRANCADA': 'tranc',
                      'QT_SIT_ALUNO_DESVINCULADO': 'desv', 'QT_SIT_ALUNO_TRANSFERIDO': 'transf', 'QT_SIT_ALUNO_FALECIDO': 'falec',
                      'QT_ING_FEM': 'ingf', 'QT_ING_FIES': 'fies'})
a['uf'] = a.SG_UF_LO.fillna('EX'); a['mun'] = pd.to_numeric(a.CO_MUNICIPIO_LO, errors='coerce').fillna(0).astype(int)
a['mod'] = a.TP_MODALIDADE_ENSINO.astype(int); a['ies'] = a.CO_IES.astype(int); a['curso'] = a.CO_CURSO.astype(int); a['ano'] = 2025
rows.append(a[['ano', 'uf', 'mun', 'mod', 'rc', 'ies', 'curso'] + MET])
c = pd.read_csv(f'{D}/ped_curso_2025_raw.csv', dtype=str)
c['rc'] = rc(c.TP_REDE, c.TP_CATEGORIA_ADMINISTRATIVA)
for q in ['QT_VAGA_TOTAL', 'QT_INSCRITO_TOTAL']: c[q] = pd.to_numeric(c[q], errors='coerce').fillna(0)
vg = c.groupby(['TP_MODALIDADE_ENSINO', 'rc'])[['QT_VAGA_TOTAL', 'QT_INSCRITO_TOTAL']].sum()
vg.columns = ['vagas', 'insc']; vg = vg.reset_index().rename(columns={'TP_MODALIDADE_ENSINO': 'mod'}); vg['mod'] = vg['mod'].astype(int); vg['ano'] = 2025
nat.append(vg)
sit25 = c.assign(mod=c.TP_MODALIDADE_ENSINO.astype(int)).groupby(['mod', 'rc', 'TP_SITUACAO']).CO_CURSO.nunique().reset_index()

L = pd.concat(rows, ignore_index=True)
for m in MET: L[m] = L[m].astype(float)
L = L[(L[MET].sum(axis=1) > 0)]
print('linhas locais', len(L))
print(L.groupby(['ano', 'mod']).mat.sum().unstack())

# ---------- nacional ----------
N = L.groupby(['ano', 'mod', 'rc'])[MET].sum().reset_index()
nc = L[L.mat > 0].groupby(['ano', 'mod', 'rc']).agg(ncursos=('curso', 'nunique'), nies=('ies', 'nunique'), nmun=('mun', 'nunique')).reset_index()
N = N.merge(nc, how='left').merge(pd.concat(nat), how='left').fillna(0)

# ---------- IES x UF x modalidade ----------
IU = L.groupby(['ano', 'ies', 'uf', 'mod', 'rc']).agg(**{m: (m, 'sum') for m in MET}, nmun=('mun', lambda s: s[s > 0].nunique())).reset_index()
print('IU rows', len(IU))
# ---------- município ----------
M = L[L.mun > 0].groupby(['ano', 'mun', 'mod', 'rc']).agg(mat=('mat', 'sum'), ing=('ing', 'sum'), conc=('conc', 'sum'), nies=('ies', 'nunique')).reset_index()
print('M rows', len(M))

# ---------- IES: atributos ----------
ies_attr = []
for f in sorted(glob.glob(R + r'\Censo\*\dados\*IES_20*.CSV')):
    y = int(re.findall(r'(20\d\d)', os.path.basename(f))[0])
    t = pd.read_csv(f, sep=';', encoding='latin1', usecols=lambda c: c in ['CO_IES', 'NO_IES', 'SG_IES', 'SG_UF_IES', 'NO_MANTENEDORA', 'CO_MANTENEDORA', 'TP_ORGANIZACAO_ACADEMICA', 'TP_CATEGORIA_ADMINISTRATIVA', 'TP_REDE'], low_memory=False)
    t['ano'] = y; ies_attr.append(t)
t = pd.read_csv(R + r'\Censo\microdados_censo_educacao_superior_2025\dados\ces2025_microdados_tabela_ies.csv', sep=';', encoding='utf-8-sig',
                usecols=['CO_IES', 'NO_IES', 'SG_IES', 'SG_UF_IES', 'NO_MANTENEDORA', 'CO_MANTENEDORA', 'TP_ORGANIZACAO_ACADEMICA', 'TP_CATEGORIA_ADMINISTRATIVA', 'TP_REDE'])
t['ano'] = 2025; ies_attr.append(t)
IA = pd.concat(ies_attr).sort_values('ano').groupby('CO_IES').last().reset_index()
IA = IA[IA.CO_IES.isin(L.ies.unique())]
IA['rc'] = rc(IA.TP_REDE, IA.TP_CATEGORIA_ADMINISTRATIVA)
ORG = {1: 'Universidade', 2: 'Centro Universitário', 3: 'Faculdade', 4: 'Instituto Federal', 5: 'CEFET'}
IA['org'] = IA.TP_ORGANIZACAO_ACADEMICA.map(ORG).fillna('Outra')
def tc(s):
    s = str(s) if pd.notna(s) else ''
    return s.title() if s.isupper() else s
IA['NO_IES'] = IA.NO_IES.map(tc); IA['NO_MANTENEDORA'] = IA.NO_MANTENEDORA.map(tc)

# exposição (planilha da autora)
ex = pd.read_excel(R + r'\exposicao_regulatoria_pedagogia_ead_resultados.xlsx', sheet_name='4_Base_IES_2024')
ex = ex.rename(columns={'Código IES': 'CO_IES'})
IA = IA.merge(ex[['CO_IES', 'Grupo econômico', 'Grupo listado', 'Porte', 'Dependência total', 'Dependência EaD', 'Municípios de polo (Ped. EaD)',
                  'Ped. presencial 2022–24', 'Algum presencial 2022–24', 'IGC contínuo 2023', 'IGC faixa 2023', 'Ano de entrada Ped. EaD', 'Tipo (cluster k=4)']],
              on='CO_IES', how='left')
grp_map = pd.read_excel(R + r'\exposicao_regulatoria_pedagogia_ead_resultados.xlsx', sheet_name='5_De_para_grupos')
grp_map = grp_map[['Código mantenedora', 'Grupo econômico']].dropna().drop_duplicates('Código mantenedora')
IA = IA.merge(grp_map.rename(columns={'Código mantenedora': 'CO_MANTENEDORA', 'Grupo econômico': 'g2'}), on='CO_MANTENEDORA', how='left')
IA['grupo'] = IA['Grupo econômico'].fillna(IA.g2)
IA.loc[IA.rc == 'PUB', 'grupo'] = 'Pública'
IA['grupo'] = IA.grupo.fillna(IA.NO_MANTENEDORA)

# totais da IES (dependência por ano)
IT = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D + r'\ies_tot_*.csv'))]).fillna(0)
IT = IT[IT.CO_IES.isin(L.ies.unique())]


def read_emec(path):
    # linhas com ';' extras no endereço: campos iniciais pela frente, finais por trás
    lines = open(path, encoding='utf-8').read().splitlines()
    hdr = lines[0].split(';'); n = len(hdr) + 1
    recs = []
    for ln in lines[1:]:
        f = ln.split(';')
        if len(f) < n - 1: continue
        if len(f) > n:
            k = len(f) - n
            f = f[:26] + [';'.join(f[26:27 + k])] + f[27 + k:]
        recs.append(f[:len(hdr)])
    return pd.DataFrame(recs, columns=hdr)
# ---------- e-MEC ago/2026 ----------
EM = []
for f, mlab in [('A DISTANCIA', 2), ('PRESENCIAL', 1), ('SEMIPRESENCIAL', 3)]:
    e = read_emec(R + rf'\MEC\DADOS EMEC 16082026\CONSULTA EMEC PEDAGOGIA {f}.csv')
    e = e[e['Código Rótulo CINE'] == '0113P01'].copy(); e['mod'] = mlab; EM.append(e)
EM = pd.concat(EM)
EM['ies'] = EM['Código da IES'].astype(int); EM['curso'] = EM['Código do Curso'].astype(int)
EM['mun'] = pd.to_numeric(EM['Código do Município'], errors='coerce').fillna(0).astype(int)
EM['sit'] = EM['Situação do Curso']
EM['ini'] = EM['Início Funcionamento'].fillna('')
EM['ini_ano'] = EM.ini.str.extract(r'(\d{4})$')[0]
EM['vagas'] = pd.to_numeric(EM['Qt. Vagas Autorizadas'], errors='coerce').fillna(0)
EM['priv'] = EM['Categoria Administrativa'].str.startswith('Privada')
print(EM.groupby(['mod', 'sit']).curso.nunique())
ativo = EM[EM.sit == 'Em atividade']
ec = EM.drop_duplicates(['curso']).groupby(['mod', 'sit', 'priv']).agg(cursos=('curso', 'nunique'), vagas=('vagas', 'sum'), ies=('ies', 'nunique')).reset_index()
emec_ies = pd.DataFrame({
    'semi_cursos': ativo[ativo['mod'] == 3].groupby('ies').curso.nunique(),
    'semi_mun': ativo[(ativo['mod'] == 3) & (ativo.mun > 0)].groupby('ies').mun.nunique(),
    'semi_vagas': ativo[ativo['mod'] == 3].drop_duplicates('curso').groupby('ies').vagas.sum(),
    'pres_cursos': ativo[ativo['mod'] == 1].groupby('ies').curso.nunique(),
    'pres_mun': ativo[(ativo['mod'] == 1) & (ativo.mun > 0)].groupby('ies').mun.nunique(),
    'pres_novo': ativo[(ativo['mod'] == 1) & (ativo.ini_ano.isin(['2025', '2026']) | (ativo.ini == 'Não iniciado'))].groupby('ies').curso.nunique(),
    'ead_ext': EM[(EM['mod'] == 2) & (EM.sit == 'Em extinção')].groupby('ies').curso.nunique(),
    'ead_ativo': EM[(EM['mod'] == 2) & (EM.sit == 'Em atividade')].groupby('ies').curso.nunique(),
}).fillna(0).astype(int)
emec_mun = pd.DataFrame({
    'semi': ativo[(ativo['mod'] == 3)].groupby('mun').ies.nunique(),
    'pres': ativo[(ativo['mod'] == 1)].groupby('mun').ies.nunique(),
    'ead_ext': EM[(EM['mod'] == 2) & (EM.sit == 'Em extinção')].groupby('mun').ies.nunique(),
}).fillna(0).astype(int)
emec_mun = emec_mun[emec_mun.index > 0]

# ---------- trajetórias preliminares (IES privadas expostas) ----------
# base: último ano sob a regra anterior (Censo 2025)
base = IU[(IU.ano == 2025) & (IU['mod'] == 2) & (IU.rc != 'PUB')].groupby('ies').agg(mat_ead25=('mat', 'sum'))
base = base[base.mat_ead25 > 0]
mun24 = L[(L.ano == 2025) & (L['mod'] == 2) & (L.mat > 0)].groupby('ies').mun.nunique().rename('ead_mun25')
pres_prev = L[(L.ano.between(2023, 2025)) & (L['mod'] == 1) & (L.mat > 0)].groupby('ies').size().rename('pp')
i25 = IU[(IU.ano == 2025)].pivot_table(index='ies', columns='mod', values='ing', aggfunc='sum').reindex(columns=[1, 2, 3]).fillna(0)
i25.columns = ['ing_pres25', 'ing_ead25', 'ing_semi25']
T = base.join(mun24).join(pres_prev).join(emec_ies).join(i25).fillna(0)
T['pres_prev'] = T.pp > 0
T = T.join(IA.set_index('CO_IES')[['grupo']])
def traj(r):
    if r.semi_cursos > 0: return 'T1'
    if (not r.pres_prev) and r.pres_cursos > 0: return 'T2'
    if r.pres_prev and r.pres_cursos > 0: return 'T3'
    return 'SAI'
T['traj'] = T.apply(traj, axis=1)
grp_perm = T[T.traj != 'SAI'].grupo.unique().tolist()
# grupos permanecem também via IES fora da base exposta (ativas no e-MEC)
ativos_ies = set(emec_ies[(emec_ies.semi_cursos > 0) | (emec_ies.pres_cursos > 0)].index)
grp_ativos = set(IA[IA.CO_IES.isin(ativos_ies)].grupo)
T.loc[(T.traj == 'SAI') & T.grupo.isin(grp_ativos) & (T.groupby('grupo').grupo.transform('size') >= 1), 'traj'] = 'SAI'
same_grp = IA.groupby('grupo').CO_IES.nunique()
T.loc[(T.traj == 'SAI') & T.grupo.isin(grp_ativos) & T.grupo.map(same_grp).gt(1), 'traj'] = 'T6'
T.loc[T.traj == 'SAI', 'traj'] = 'T4/T5'
T['seg'] = np.where(T.pres_prev, 'C', 'A/B')
T['ret_mun'] = np.where(T.ead_mun25 > 0, (T.semi_mun / T.ead_mun25).round(3), 0)
print(T.traj.value_counts())
# entrantes T7: IES privadas com semipresencial ativo e sem EaD em 2024
ent = emec_ies[(emec_ies.semi_cursos > 0) & ~emec_ies.index.isin(T.index) & emec_ies.index.isin(EM[EM.priv].ies)]
print('T7 entrantes', len(ent))

# ---------- contexto ----------
CX = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D + r'\ctx_*.csv'))])

# ---------- geo ----------
mu = pd.read_csv(P + r'\geo\municipios.csv')
used = set(M.mun.unique()) | set(emec_mun.index)
mu = mu[mu.codigo_ibge.isin(used)]
UFC = {11: 'RO', 12: 'AC', 13: 'AM', 14: 'RR', 15: 'PA', 16: 'AP', 17: 'TO', 21: 'MA', 22: 'PI', 23: 'CE', 24: 'RN', 25: 'PB', 26: 'PE', 27: 'AL', 28: 'SE', 29: 'BA',
       31: 'MG', 32: 'ES', 33: 'RJ', 35: 'SP', 41: 'PR', 42: 'SC', 43: 'RS', 50: 'MS', 51: 'MT', 52: 'GO', 53: 'DF'}
mun_lookup = {int(r.codigo_ibge): [r.nome, UFC[int(r.codigo_uf)], round(r.latitude, 3), round(r.longitude, 3), int(r.capital)] for r in mu.itertuples()}
gj = json.load(open(P + r'\geo\brazil-states.geojson', encoding='utf-8'))
def simp(ring, step):
    pts = [[round(x, 2), round(y, 2)] for x, y in ring[::step]]
    if pts[0] != pts[-1]: pts.append(pts[0])
    out = [pts[0]]
    for p in pts[1:]:
        if p != out[-1]: out.append(p)
    return out
feats = []
for f in gj['features']:
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    np_ = []
    for poly in polys:
        ring = poly[0]
        if len(ring) < 30 and len(polys) > 1: continue
        np_.append([simp(ring, max(1, len(ring) // 400))])
    feats.append({'uf': f['properties'].get('sigla'), 'nome': f['properties'].get('name'), 'c': np_})

# ---------- serialização colunar ----------
def col(df, cols, rnd=None):
    o = {}
    for c_ in cols:
        s = df[c_]
        if s.dtype.kind == 'f': s = s.round(4) if rnd else s.round(0).astype(int)
        o[c_] = s.tolist()
    return o
ies_rows = IA.rename(columns={'CO_IES': 'id', 'NO_IES': 'nome', 'SG_IES': 'sg', 'SG_UF_IES': 'ufs', 'NO_MANTENEDORA': 'mant', 'Tipo (cluster k=4)': 'tipo',
                               'Dependência total': 'dep', 'Dependência EaD': 'depead', 'IGC contínuo 2023': 'igc', 'IGC faixa 2023': 'igcf', 'Porte': 'porte',
                               'Grupo listado': 'listado', 'Ano de entrada Ped. EaD': 'entrada'})
ies_out = {}
for r in ies_rows.itertuples():
    ies_out[int(r.id)] = {'n': r.nome, 's': (r.sg if pd.notna(r.sg) else ''), 'uf': (r.ufs if pd.notna(r.ufs) else ''), 'm': r.mant, 'g': r.grupo, 'rc': r.rc, 'o': r.org,
                          't': (r.tipo if pd.notna(r.tipo) else ''), 'dep': (round(r.dep, 4) if pd.notna(r.dep) else None), 'depead': (round(r.depead, 4) if pd.notna(r.depead) else None),
                          'igc': (round(r.igc, 3) if pd.notna(r.igc) else None), 'igcf': (str(r.igcf) if pd.notna(r.igcf) else ''), 'p': (r.porte if pd.notna(r.porte) else ''),
                          'l': (r.listado if pd.notna(r.listado) else ''), 'e': (int(r.entrada) if pd.notna(r.entrada) else None)}
Tout = T.reset_index().rename(columns={'index': 'ies'})
out = {
    'gerado': pd.Timestamp.now().strftime('%d/%m/%Y'),
    'N': col(N, ['ano', 'mod', 'rc'] + MET + ['ncursos', 'nies', 'nmun', 'vagas', 'insc']),
    'IU': col(IU, ['ano', 'ies', 'uf', 'mod', 'rc'] + MET + ['nmun']),
    'M': col(M, ['ano', 'mun', 'mod', 'rc', 'mat', 'ing', 'conc', 'nies']),
    'IT': col(IT, ['ANO', 'CO_IES', 'MAT_TOTAL', 'MAT_EAD', 'MAT_LIC', 'MAT_LIC_EAD']),
    'CX': col(CX, ['ANO', 'TP_REDE', 'TP_MODALIDADE_ENSINO', 'LIC', 'QT_ING', 'QT_MAT', 'QT_CONC']),
    'IES': ies_out,
    'T': col(Tout, ['ies', 'mat_ead25', 'ead_mun25', 'semi_cursos', 'semi_mun', 'semi_vagas', 'pres_cursos', 'pres_mun', 'pres_novo', 'ead_ext', 'ead_ativo',
                    'ing_pres25', 'ing_ead25', 'ing_semi25', 'traj', 'seg']),
    'T7': [int(i) for i in ent.index],
    'EMEC': ec.assign(priv=ec.priv.astype(int)).to_dict('list'),
    'EMUN': {'mun': [int(i) for i in emec_mun.index], 'semi': emec_mun.semi.tolist(), 'pres': emec_mun.pres.tolist(), 'ead_ext': emec_mun.ead_ext.tolist()},
    'SIT25': sit25.rename(columns={'TP_SITUACAO': 'sit', 'CO_CURSO': 'n'}).to_dict('list'),
    'MUN': mun_lookup,
    'GEO': feats,
}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'), default=lambda o: int(o) if isinstance(o, (np.integer,)) else float(o))
open(P + r'\dados\painel_data.json', 'w', encoding='utf-8').write(s)
print('JSON MB', len(s) / 1e6, {k: len(json.dumps(v, ensure_ascii=False, default=str)) / 1e6 for k, v in out.items()})
T.to_csv(P + r'\dados\trajetorias_preliminares_emec_2026.csv', encoding='utf-8-sig')
N.to_csv(P + r'\dados\serie_nacional_pedagogia_2009_2025.csv', index=False, encoding='utf-8-sig')
