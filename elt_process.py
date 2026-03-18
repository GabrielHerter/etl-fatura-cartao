import pandas as pd
import glob
import os

print("Iniciando extração dos arquivos...")
arquivos_csv = glob.glob("Fatura_*.csv") 

lista_dataframes = []
for arquivo in arquivos_csv:
    df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
    lista_dataframes.append(df_temp)

df = pd.concat(lista_dataframes, ignore_index=True)

print("Iniciando transformação dos dados...")

df['Categoria'] = df['Categoria'].replace('-', 'Não categorizado')
df['Categoria'] = df['Categoria'].fillna('Não categorizado')

df['Data de Compra'] = pd.to_datetime(df['Data de Compra'], format='%d/%m/%Y')

def extrair_parcela(valor, posicao):
    if pd.isna(valor) or valor == 'Única':
        return 1
    return int(valor.split('/')[posicao])

df['num_parcela'] = df['Parcela'].apply(lambda x: extrair_parcela(x, 0))
df['total_parcelas'] = df['Parcela'].apply(lambda x: extrair_parcela(x, 1))

dim_titular = df[['Nome no Cartão', 'Final do Cartão']].drop_duplicates().reset_index(drop=True)
dim_titular['id_titular'] = dim_titular.index + 1

dim_categoria = df[['Categoria']].drop_duplicates().reset_index(drop=True)
dim_categoria.rename(columns={'Categoria': 'nome_categoria'}, inplace=True)
dim_categoria['id_categoria'] = dim_categoria.index + 1

dim_estabelecimento = df[['Descrição']].drop_duplicates().reset_index(drop=True)
dim_estabelecimento.rename(columns={'Descrição': 'nome_estabelecimento'}, inplace=True)
dim_estabelecimento['id_estabelecimento'] = dim_estabelecimento.index + 1

dim_data = df[['Data de Compra']].drop_duplicates().reset_index(drop=True)
dim_data['id_data'] = dim_data.index + 1
dim_data['data_completa'] = dim_data['Data de Compra']
dim_data['dia'] = dim_data['data_completa'].dt.day
dim_data['mes'] = dim_data['data_completa'].dt.month
dim_data['ano'] = dim_data['data_completa'].dt.year
dim_data['trimestre'] = dim_data['data_completa'].dt.quarter

fato = df.merge(dim_titular, on=['Nome no Cartão', 'Final do Cartão'], how='left')
fato = fato.merge(dim_categoria, left_on='Categoria', right_on='nome_categoria', how='left')
fato = fato.merge(dim_estabelecimento, left_on='Descrição', right_on='nome_estabelecimento', how='left')
fato = fato.merge(dim_data, on='Data de Compra', how='left')

fato_transacao = fato[['id_data', 'id_titular', 'id_categoria', 'id_estabelecimento', 
                       'Valor (em R$)', 'Valor (em US$)', 'Cotação (em R$)', 
                       'num_parcela', 'total_parcelas']]

fato_transacao = fato_transacao.rename(columns={
    'Valor (em R$)': 'valor_brl',
    'Valor (em US$)': 'valor_usd',
    'Cotação (em R$)': 'cotacao'
})

print("Exportando tabelas limpas...")
os.makedirs('dados_limpos', exist_ok=True)
dim_titular.to_csv('dados_limpos/dim_titular.csv', index=False)
dim_categoria.to_csv('dados_limpos/dim_categoria.csv', index=False)
dim_estabelecimento.to_csv('dados_limpos/dim_estabelecimento.csv', index=False)
dim_data.drop(columns=['Data de Compra']).to_csv('dados_limpos/dim_data.csv', index=False) 
fato_transacao.to_csv('dados_limpos/fato_transacao.csv', index=False)

print("ETL concluído com sucesso!")