# Pedagogia EaD no Brasil: Censo 2009–2025 e cenário pós-Decreto 12.456/2025

Painel interativo e base de dados sobre a oferta do curso de **Pedagogia** (CINE 0113P01) nos formatos presencial, a distância (EaD) e semipresencial. Cobre a série histórica do Censo da Educação Superior (INEP) de 2009 a 2025 e a situação da oferta em agosto de 2026, depois do **Decreto nº 12.456/2025**, que vedou novas ofertas de licenciatura a distância a partir do ingresso de 2026.

Este material faz parte de uma pesquisa de doutorado em Administração sobre as respostas das IES privadas à vedação da EaD na formação de professores. Os resultados sobre 2026 são **preliminares**.

**Painel:** https://vilardani.github.io/censo_EAD_pedagogia/ (depois de ativar o GitHub Pages; veja abaixo)

## O que o painel mostra

| Aba | Conteúdo |
|---|---|
| Panorama | Matrículas, ingressantes, concluintes, participação da EaD, IES e municípios atendidos, por formato, 2009–2025 |
| Ingresso, conclusão e evasão | Concluintes, taxa de desistência anual, ocupação de vagas, perfil etário dos ingressantes |
| Território | Mapa por UF e por município (polo), tabela por UF, municípios com maior volume |
| Instituições e grupos | Maiores grupos econômicos, concentração (CR4, CR8, HHI), ranking de IES |
| Cenário pós-Decreto | Destino de cada oferta EaD de 2025 no e-MEC de 16/08/2026, por tipo de exposição da IES; situação dos municípios; polos por IES |
| Notas de método | Definições e regras de classificação |

Filtros: ano, região/UF, rede (pública, privada com e sem fins lucrativos), formato, tipo de exposição da IES e critério para o semipresencial (todos os cursos em atividade ou só os polos com data de início preenchida).

## Fontes

- **Censo da Educação Superior (INEP)**, microdados 2009–2025. De 2009 a 2024, tabela de cursos; em 2025, o novo formato (tabelas aluno e curso).
- **Cadastro e-MEC**, consulta de 16/08/2026: cursos de Pedagogia presenciais, a distância e semipresenciais, por endereço de oferta.
- **Análise de exposição regulatória** (base 2024): grupos econômicos (CVM e QSA da Receita Federal), tipologia k=4 e IGC 2023. Apenas os atributos agregados por IES entram aqui.
- Malha das UFs: [click_that_hood](https://github.com/codeforgermany/click_that_hood). Coordenadas dos municípios: [kelvins/municipios-brasileiros](https://github.com/kelvins/municipios-brasileiros).

## Principais definições

- **Matrícula**: alunos cursando ou formados no ano. **Desistência anual**: (desvinculados + transferidos) ÷ (matrículas + trancados + desvinculados + transferidos).
- Na EaD, o município é o do **polo**. Vagas e inscritos de cursos EaD só existem no total Brasil.
- **2025**: o território vem do nível local de oferta. O perfil dos ingressantes vem do nível curso, porque o INEP suprime células com até 3 alunos no nível local.
- **Oferta** (cenário pós-Decreto): curso EaD de Pedagogia de IES privada × polo (código e-MEC do curso × código do endereço), com matrícula no Censo 2025. Os códigos de local de oferta do Censo 2025 coincidem com os códigos de endereço do e-MEC.
- **Destino da oferta em 2026**:
  - O1: semipresencial da mesma IES no mesmo polo
  - O2: semipresencial da mesma IES em outro polo do município
  - O3: presencial da mesma IES no município
  - O4: outra IES do mesmo grupo econômico no município
  - O5: encerrada no local, com a IES mantendo Pedagogia em outros lugares
  - O6: a IES saiu da Pedagogia
- Por padrão, uma oferta semipresencial de 2026 só conta se o polo tem **data de início de funcionamento** preenchida no e-MEC, já que ainda não há registro de matrícula. O painel permite incluir também os cursos em atividade ainda não iniciados.
- Ainda **não há Censo 2026**. O semipresencial de 2026 aparece só como situação de oferta no e-MEC, sem ingressantes ou matrículas.

## Estrutura

```
docs/            painel estático (GitHub Pages) e dados que ele lê (docs/data)
dados/           tabelas finais: série nacional, ofertas e destinos, trajetórias por IES, municípios
scripts/         pipeline em Python (pandas)
```

### Reproduzir

Os microdados brutos do INEP (cerca de 5 GB) e a planilha da análise de exposição não estão no repositório. Os scripts usam caminhos locais, ajuste a variável de base no início de cada um.

1. `extrai_historico.py`: extrai Pedagogia e totais por IES de 2009–2024.
2. `explora2025.py` e `ies2025.py`: extraem Pedagogia e totais por IES de 2025 (novo formato).
3. `build_data.py`: consolida séries, IES × UF, municípios, e-MEC e trajetórias por IES.
4. `export_assets.py`: gera os CSVs do painel.
5. `build_ofertas.py`: classifica cada oferta EaD de 2025 pelo destino em 2026.
6. `make_static.py`: gera `docs/index.html`.

## Limitações

- O e-MEC reflete a data da consulta. Cursos "Em atividade" incluem os ainda não iniciados, e o painel permite excluí-los.
- As trajetórias são inferidas de registros administrativos, não da intenção das IES. A confirmação depende do Censo 2026.
- A distinção entre saída com conclusão das turmas e encerramento total exige atos publicados no DOU.

## Publicar o painel (GitHub Pages)

Em *Settings → Pages*, escolha *Deploy from a branch*, branch `main`, pasta `/docs`. O GitHub Pages gratuito exige repositório público.
