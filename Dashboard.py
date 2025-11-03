import pandas as pd
import plotly.express as px
import streamlit as st

# Configuração da Página
st.set_page_config(page_title="Dashboard de Vendas",
                   page_icon=":bar_chart:",
                   layout="wide")


# Carregar e Tratar os Dados
# Usar o cache do Streamlit para otimizar o carregamento e processamento
@st.cache_data
def load_and_clean_data(file_path):
    df = pd.read_excel(file_path, engine='openpyxl')

    # Limpeza e Pré-processamento dos Dados
    # Remover linhas com valores em falta em colunas essenciais
    df.dropna(subset=['InvoiceNo', 'CustomerID'], inplace=True)

    # Remover devoluções/cancelamentos (onde a quantidade é negativa)
    df = df[df['Quantity'] > 0]

    # Converter CustomerID para string para evitar problemas de formatação
    df['CustomerID'] = df['CustomerID'].astype(int).astype(str)

    # Converter a coluna de data para o tipo datetime
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Criar uma nova coluna 'TotalPrice'
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

    # Extrair a data (sem a hora) para o filtro de data
    df["Date"] = df["InvoiceDate"].dt.date

    return df


# Carregar os dados
try:
    df = load_and_clean_data('Online Retail.xlsx')
except FileNotFoundError:
    st.error(
        "Erro: O ficheiro 'Online Retail.xlsx' não foi encontrado. Certifique-se de que está na mesma pasta que o script.")
    st.stop()

# Barra Lateral (Sidebar) com Filtros
st.sidebar.header("Filtros do Dashboard:")

# Filtro por País
country = st.sidebar.multiselect(
    "Selecione o País:",
    options=df["Country"].unique(),
    default=["United Kingdom"]  # Valor padrão para começar
)

# Filtro por Período
min_date = df["Date"].min()
max_date = df["Date"].max()
date_range = st.sidebar.date_input(
    "Selecione o Período:",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Aplicação dos Filtros no DataFrame
# A query é mais eficiente para filtrar o DataFrame com base nas seleções
start_date, end_date = date_range
df_selection = df.query(
    "Country == @country & Date >= @start_date & Date <= @end_date"
)

# Verifica se o dataframe ficou vazio após os filtros
if df_selection.empty:
    st.warning("Nenhum dado disponível para os filtros selecionados!")
    st.stop()

# Página Principal
st.title(":bar_chart: Dashboard de Vendas Online")
st.markdown("##")

# KPIs (Indicadores Chave)
total_sales = int(df_selection["TotalPrice"].sum())
average_sale = round(df_selection["TotalPrice"].mean(), 2)
sales_count = df_selection.shape[0]

left_column, middle_column, right_column = st.columns(3)
with left_column:
    st.subheader("Total de Vendas:")
    st.subheader(f"€ {total_sales:,}")
with middle_column:
    st.subheader("Venda Média:")
    st.subheader(f"€ {average_sale}")
with right_column:
    st.subheader("Número de Vendas:")
    st.subheader(f"{sales_count}")

st.markdown("""---""")

# Gráficos
# Vendas por Descrição do Produto (TOP 15)
sales_by_description = df_selection.groupby(by=["Description"])[["TotalPrice"]].sum().sort_values(by="TotalPrice",
                                                                                                  ascending=False).head(
    15)
fig_product_sales = px.bar(
    sales_by_description,
    x="TotalPrice",
    y=sales_by_description.index,
    orientation="h",
    title="<b>Top 15 Produtos por Vendas</b>",
    color_discrete_sequence=["#0083B8"] * len(sales_by_description),
    template="plotly_white",
)
fig_product_sales.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis=(dict(showgrid=False)),
    yaxis={'categoryorder': 'total ascending'}  # Ordena do menor para o maior (visualmente)
)

# Vendas ao Longo do Tempo (por dia)
sales_over_time = df_selection.groupby('Date')['TotalPrice'].sum().reset_index()
fig_sales_line = px.line(
    sales_over_time,
    x='Date',
    y='TotalPrice',
    title='<b>Evolução das Vendas no Período</b>',
    template='plotly_white'
)
fig_sales_line.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis=(dict(showgrid=False)),
    yaxis=(dict(showgrid=False)),
)

# Organização dos gráficos na página
left_column_chart, right_column_chart = st.columns(2)
right_column_chart.plotly_chart(fig_product_sales, use_container_width=True)
left_column_chart.plotly_chart(fig_sales_line, use_container_width=True)

# Exibir Tabela de Dados
with st.expander("Ver Tabela de Dados Filtrados"):
    st.dataframe(df_selection)

# Ocultar Estilo Padrão do Streamlit
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)