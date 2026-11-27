import pandas as pd, sys
D=r'C:\Users\Vilar\Desktop\Microdados\Censo\microdados_censo_educacao_superior_2025\dados'
# aluno: Pedagogia only
it=pd.read_csv(D+r'\ces2025_microdados_tabela_aluno.csv',sep=';',encoding='utf-8-sig',chunksize=200000,low_memory=False,dtype=str)
parts=[c[c.CO_CINE_ROTULO.str.replace('"','')=='0113P01'] for c in it]
a=pd.concat(parts); a.to_csv('dados/ped_aluno_2025_raw.csv',index=False)
c=pd.read_csv(D+r'\ces2025_microdados_tabela_curso.csv',sep=';',encoding='utf-8-sig',low_memory=False,dtype=str)
c=c[c.CO_CINE_ROTULO.str.replace('"','')=='0113P01']; c.to_csv('dados/ped_curso_2025_raw.csv',index=False)
print(a.shape,c.shape)
