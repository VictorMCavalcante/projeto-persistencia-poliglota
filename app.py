import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from db_sqlite import SQLiteDB
from db_mongo import MongoDB
from geoprocessamento import GeoProcessamento
import json

st.set_page_config(
    page_title="Projeto Persistência Poliglota",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def init_databases():
    sqlite_db = SQLiteDB()
    try:
        mongo_db = MongoDB()
        return sqlite_db, mongo_db
    except Exception as e:
        st.error(f"Erro ao conectar com MongoDB: {e}")
        st.info("Executando em modo SQLite apenas. Para funcionalidade completa, inicie o MongoDB.")
        return sqlite_db, None

def main():
    st.title("🌍 Projeto Persistência Poliglota")
    st.markdown("**Sistema de Geoprocessamento com SQLite + MongoDB**")

    sqlite_db, mongo_db = init_databases()

    st.sidebar.title("📋 Menu")
    opcao = st.sidebar.selectbox(
        "Escolha uma opção:",
        [
            "🏠 Dashboard",
            "🏙️ Gerenciar Cidades (SQLite)",
            "📍 Gerenciar Locais (MongoDB)",
            "🗺️ Visualizar Mapas",
            "📐 Consultas Geográficas",
            "📊 Estatísticas"
        ]
    )

    if opcao == "🏠 Dashboard":
        dashboard(sqlite_db, mongo_db)
    elif opcao == "🏙️ Gerenciar Cidades (SQLite)":
        gerenciar_cidades(sqlite_db)
    elif opcao == "📍 Gerenciar Locais (MongoDB)":
        if mongo_db:
            gerenciar_locais(mongo_db)
        else:
            st.error("MongoDB não está disponível")
    elif opcao == "🗺️ Visualizar Mapas":
        if mongo_db:
            visualizar_mapas(sqlite_db, mongo_db)
        else:
            st.error("MongoDB não está disponível")
    elif opcao == "📐 Consultas Geográficas":
        if mongo_db:
            consultas_geograficas(sqlite_db, mongo_db)
        else:
            st.error("MongoDB não está disponível")
    elif opcao == "📊 Estatísticas":
        if mongo_db:
            estatisticas(sqlite_db, mongo_db)
        else:
            st.error("MongoDB não está disponível")

def dashboard(sqlite_db, mongo_db):
    st.header("📊 Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    paises_df = sqlite_db.listar_paises()
    estados_df = sqlite_db.listar_estados()
    cidades_df = sqlite_db.listar_cidades()

    with col1:
        st.metric("Países", len(paises_df))
    with col2:
        st.metric("Estados", len(estados_df))
    with col3:
        st.metric("Cidades", len(cidades_df))

    if mongo_db:
        try:
            locais = mongo_db.listar_locais()
            with col4:
                st.metric("Locais de Interesse", len(locais))

            st.subheader("📈 Distribuição de Locais por Cidade")
            if locais:
                contagem_cidades = mongo_db.contar_locais_por_cidade()
                df_contagem = pd.DataFrame(list(contagem_cidades.items()),
                                         columns=['Cidade', 'Quantidade'])
                st.bar_chart(df_contagem.set_index('Cidade'))
            else:
                st.info("Nenhum local cadastrado ainda")

        except Exception as e:
            st.error(f"Erro ao acessar dados do MongoDB: {e}")
    else:
        with col4:
            st.metric("Locais de Interesse", "N/A")

def gerenciar_cidades(sqlite_db):
    st.header("🏙️ Gerenciar Cidades (SQLite)")

    tab1, tab2, tab3 = st.tabs(["📋 Listar", "➕ Adicionar", "🔍 Buscar"])

    with tab1:
        st.subheader("Lista de Cidades")
        cidades_df = sqlite_db.listar_cidades()
        st.dataframe(cidades_df, use_container_width=True)

    with tab2:
        st.subheader("Adicionar Nova Cidade")

        estados_df = sqlite_db.listar_estados()
        estado_opcoes = {f"{row['nome']} ({row['uf']})": row['id']
                        for _, row in estados_df.iterrows()}

        estado_selecionado = st.selectbox("Estado:", options=list(estado_opcoes.keys()))
        nome_cidade = st.text_input("Nome da Cidade:")
        populacao = st.number_input("População:", min_value=0, value=0)

        if st.button("Adicionar Cidade"):
            if nome_cidade:
                try:
                    estado_id = estado_opcoes[estado_selecionado]
                    cidade_id = sqlite_db.inserir_cidade(nome_cidade, estado_id, populacao)
                    st.success(f"Cidade '{nome_cidade}' adicionada com ID: {cidade_id}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao adicionar cidade: {e}")
            else:
                st.error("Nome da cidade é obrigatório")

    with tab3:
        st.subheader("Buscar Cidade")
        nome_busca = st.text_input("Nome da cidade para buscar:")
        if nome_busca:
            resultado = sqlite_db.buscar_cidade_por_nome(nome_busca)
            if resultado:
                st.json(resultado)
            else:
                st.warning("Cidade não encontrada")

def gerenciar_locais(mongo_db):
    st.header("📍 Gerenciar Locais (MongoDB)")

    tab1, tab2, tab3 = st.tabs(["📋 Listar", "➕ Adicionar", "🔍 Filtrar"])

    with tab1:
        st.subheader("Lista de Locais")
        try:
            locais = mongo_db.listar_locais()
            if locais:
                df_locais = pd.DataFrame(locais)
                df_locais['latitude'] = df_locais['coordenadas'].apply(lambda x: x.get('latitude'))
                df_locais['longitude'] = df_locais['coordenadas'].apply(lambda x: x.get('longitude'))
                df_display = df_locais.drop(['coordenadas', '_id'], axis=1)
                st.dataframe(df_display, use_container_width=True)
            else:
                st.info("Nenhum local cadastrado")
        except Exception as e:
            st.error(f"Erro ao listar locais: {e}")

    with tab2:
        st.subheader("Adicionar Novo Local")

        col1, col2 = st.columns(2)

        with col1:
            nome_local = st.text_input("Nome do Local:")
            cidade = st.text_input("Cidade:")
            estado = st.text_input("Estado:")
            categoria = st.selectbox("Categoria:",
                                   ["Parque", "Museu", "Teatro", "Praça", "Centro Cultural",
                                    "Monumento", "Shopping", "Restaurante", "Outro"])

        with col2:
            latitude = st.number_input("Latitude:", format="%.6f", value=0.0)
            longitude = st.number_input("Longitude:", format="%.6f", value=0.0)
            descricao = st.text_area("Descrição:")

        if st.button("Adicionar Local"):
            if nome_local and cidade and estado:
                if GeoProcessamento.validar_coordenadas(latitude, longitude):
                    local_data = {
                        "nome_local": nome_local,
                        "cidade": cidade,
                        "estado": estado,
                        "coordenadas": {
                            "latitude": latitude,
                            "longitude": longitude
                        },
                        "descricao": descricao,
                        "categoria": categoria
                    }
                    try:
                        local_id = mongo_db.inserir_local(local_data)
                        st.success(f"Local '{nome_local}' adicionado com ID: {local_id}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro ao adicionar local: {e}")
                else:
                    st.error("Coordenadas inválidas")
            else:
                st.error("Nome, cidade e estado são obrigatórios")

    with tab3:
        st.subheader("Filtrar Locais")

        filtro_tipo = st.selectbox("Filtrar por:", ["Cidade", "Estado", "Categoria"])

        try:
            if filtro_tipo == "Cidade":
                cidades = mongo_db.obter_cidades_unicas()
                cidade_filtro = st.selectbox("Selecione a cidade:", cidades)
                if st.button("Filtrar"):
                    locais_filtrados = mongo_db.buscar_locais_por_cidade(cidade_filtro)
                    st.write(f"Encontrados {len(locais_filtrados)} locais em {cidade_filtro}")
                    for local in locais_filtrados:
                        st.json(local)

            elif filtro_tipo == "Estado":
                estados = mongo_db.obter_estados_unicos()
                estado_filtro = st.selectbox("Selecione o estado:", estados)
                if st.button("Filtrar"):
                    locais_filtrados = mongo_db.buscar_locais_por_estado(estado_filtro)
                    st.write(f"Encontrados {len(locais_filtrados)} locais em {estado_filtro}")
                    for local in locais_filtrados:
                        st.json(local)

            elif filtro_tipo == "Categoria":
                categorias = mongo_db.obter_categorias_unicas()
                categoria_filtro = st.selectbox("Selecione a categoria:", categorias)
                if st.button("Filtrar"):
                    locais_filtrados = mongo_db.buscar_locais_por_categoria(categoria_filtro)
                    st.write(f"Encontrados {len(locais_filtrados)} locais na categoria {categoria_filtro}")
                    for local in locais_filtrados:
                        st.json(local)
        except Exception as e:
            st.error(f"Erro ao filtrar locais: {e}")

def visualizar_mapas(sqlite_db, mongo_db):
    st.header("🗺️ Visualizar Mapas")

    try:
        locais = mongo_db.listar_locais()

        if not locais:
            st.warning("Nenhum local cadastrado para visualizar")
            return

        col1, col2, col3 = st.columns(3)

        with col1:
            cidades = ["Todas"] + mongo_db.obter_cidades_unicas()
            cidade_filtro = st.selectbox("Filtrar por cidade:", cidades)

        with col2:
            categorias = ["Todas"] + mongo_db.obter_categorias_unicas()
            categoria_filtro = st.selectbox("Filtrar por categoria:", categorias)

        with col3:
            mostrar_raio = st.checkbox("Mostrar raio de proximidade")

        locais_filtrados = locais.copy()

        if cidade_filtro != "Todas":
            locais_filtrados = [l for l in locais_filtrados if l['cidade'] == cidade_filtro]

        if categoria_filtro != "Todas":
            locais_filtrados = [l for l in locais_filtrados if l['categoria'] == categoria_filtro]

        if locais_filtrados:
            map_data = []
            for local in locais_filtrados:
                map_data.append({
                    'lat': local['coordenadas']['latitude'],
                    'lon': local['coordenadas']['longitude'],
                    'nome': local['nome_local'],
                    'cidade': local['cidade'],
                    'categoria': local['categoria']
                })

            df_map = pd.DataFrame(map_data)

            st.subheader("🗺️ Mapa Interativo")

            df_map_enhanced = df_map.copy()
            df_map_enhanced['size'] = 60
            df_map_enhanced['color'] = '#0066cc'

            st.map(df_map_enhanced,
                  latitude='lat',
                  longitude='lon',
                  size='size',
                  color='color')

            st.subheader("📍 Locais Exibidos no Mapa")
            for i, local in enumerate(locais_filtrados):
                with st.expander(f"📌 {local['nome_local']} - {local['cidade']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Categoria:** {local['categoria']}")
                        st.write(f"**Estado:** {local['estado']}")
                    with col2:
                        st.write(f"**Lat:** {local['coordenadas']['latitude']}")
                        st.write(f"**Lon:** {local['coordenadas']['longitude']}")
                    st.write(f"**Descrição:** {local['descricao']}")

            area_cobertura = GeoProcessamento.calcular_area_cobertura(locais_filtrados)
            centro = area_cobertura['centro']

            st.subheader("🗺️ Mapa Detalhado (Folium)")

            with st.spinner("Carregando mapa detalhado..."):
                try:
                    m = folium.Map(
                        location=centro,
                        zoom_start=10,
                        tiles='OpenStreetMap',
                        prefer_canvas=False
                    )

                    if True:
                        folium.TileLayer(
                            tiles='https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                            attr='© OpenStreetMap contributors',
                            name='OSM Alternativo',
                            overlay=False,
                            control=True
                        ).add_to(m)

                        folium.TileLayer(
                            tiles='https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
                            attr='© CARTO',
                            name='CartoDB Light',
                            overlay=False,
                            control=True
                        ).add_to(m)

                        folium.LayerControl().add_to(m)

                    for local in locais_filtrados:
                        coords = (local['coordenadas']['latitude'], local['coordenadas']['longitude'])

                        popup_text = f"""
                        <b>{local['nome_local']}</b><br>
                        {local['cidade']}, {local['estado']}<br>
                        Categoria: {local['categoria']}<br>
                        {local['descricao']}
                        """

                        folium.Marker(
                            location=coords,
                            popup=popup_text,
                            tooltip=local['nome_local'],
                            icon=folium.Icon(color='blue', icon='info-sign')
                        ).add_to(m)

                    if mostrar_raio:
                        raio_km = st.slider("Raio (km):", 1, 50, 10, key="raio_folium")
                        ponto_central = st.selectbox(
                            "Centro do raio:",
                            options=[f"{l['nome_local']} ({l['cidade']})" for l in locais_filtrados],
                            key="centro_folium"
                        )

                        if ponto_central:
                            local_selecionado = next(l for l in locais_filtrados
                                                   if f"{l['nome_local']} ({l['cidade']})" == ponto_central)
                            centro_raio = (local_selecionado['coordenadas']['latitude'],
                                         local_selecionado['coordenadas']['longitude'])

                            folium.Circle(
                                location=centro_raio,
                                radius=raio_km * 1000,
                                color='red',
                                fill=True,
                                popup=f'Raio de {raio_km} km'
                            ).add_to(m)

                    st.info("💡 **Dica:** Se o mapa aparecer em branco, use o controle de camadas no canto superior direito para selecionar 'OpenStreetMap' ou 'OSM Alternativo'")

                    map_data = st_folium(
                        m,
                        width=700,
                        height=500,
                        returned_objects=["last_object_clicked"],
                        use_container_width=True,
                        key="folium_map_main"
                    )

                    if map_data['last_object_clicked']:
                        st.write("🖱️ **Última interação:**")
                        st.json(map_data['last_object_clicked'])

                except Exception as folium_error:
                    st.error(f"Erro ao carregar mapa Folium: {folium_error}")
                    st.info("Usando apenas o mapa Streamlit acima")

            st.subheader("📊 Estatísticas dos Locais Exibidos")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total de Locais", len(locais_filtrados))
            with col2:
                cidades_unicas = len(set(l['cidade'] for l in locais_filtrados))
                st.metric("Cidades", cidades_unicas)
            with col3:
                categorias_unicas = len(set(l['categoria'] for l in locais_filtrados))
                st.metric("Categorias", categorias_unicas)

        else:
            st.warning("Nenhum local encontrado com os filtros aplicados")

    except Exception as e:
        st.error(f"Erro ao gerar mapa: {e}")

def consultas_geograficas(sqlite_db, mongo_db):
    st.header("📐 Consultas Geográficas")

    tab1, tab2, tab3 = st.tabs(["🎯 Proximidade", "📏 Distância", "🔗 Consulta Integrada"])

    with tab1:
        st.subheader("Buscar Locais Próximos")

        col1, col2, col3 = st.columns(3)
        with col1:
            lat_ref = st.number_input("Latitude de referência:", format="%.6f", value=-7.11532)
        with col2:
            lon_ref = st.number_input("Longitude de referência:", format="%.6f", value=-34.861)
        with col3:
            raio = st.number_input("Raio (km):", min_value=0.1, value=10.0)

        if st.button("Buscar Locais Próximos"):
            try:
                ponto_ref = (lat_ref, lon_ref)
                locais = mongo_db.listar_locais()
                locais_proximos = GeoProcessamento.filtrar_locais_por_proximidade(
                    locais, ponto_ref, raio
                )

                if locais_proximos:
                    st.success(f"Encontrados {len(locais_proximos)} locais dentro de {raio} km")

                    df_proximos = pd.DataFrame([
                        {
                            'Local': l['nome_local'],
                            'Cidade': l['cidade'],
                            'Categoria': l['categoria'],
                            'Distância (km)': l['distancia_km'],
                            'Latitude': l['coordenadas']['latitude'],
                            'Longitude': l['coordenadas']['longitude']
                        }
                        for l in locais_proximos
                    ])

                    st.dataframe(df_proximos, use_container_width=True)
                else:
                    st.warning(f"Nenhum local encontrado dentro de {raio} km")

            except Exception as e:
                st.error(f"Erro na busca: {e}")

    with tab2:
        st.subheader("Calcular Distância Entre Pontos")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Ponto 1:**")
            lat1 = st.number_input("Latitude 1:", format="%.6f", value=-7.11532, key="lat1")
            lon1 = st.number_input("Longitude 1:", format="%.6f", value=-34.861, key="lon1")

        with col2:
            st.write("**Ponto 2:**")
            lat2 = st.number_input("Latitude 2:", format="%.6f", value=-7.1364, key="lat2")
            lon2 = st.number_input("Longitude 2:", format="%.6f", value=-34.8755, key="lon2")

        if st.button("Calcular Distância"):
            try:
                distancia = GeoProcessamento.calcular_distancia((lat1, lon1), (lat2, lon2))
                st.success(f"**Distância:** {distancia:.2f} km")

                distancia_manual = GeoProcessamento.calcular_distancia_haversine(lat1, lon1, lat2, lon2)
                st.info(f"**Distância (Haversine manual):** {distancia_manual:.2f} km")

            except Exception as e:
                st.error(f"Erro no cálculo: {e}")

    with tab3:
        st.subheader("Consulta Integrada SQLite + MongoDB")

        cidades_df = sqlite_db.listar_cidades()
        cidade_opcoes = {f"{row['nome']} ({row['estado_nome']})": row['nome']
                        for _, row in cidades_df.iterrows()}

        cidade_selecionada = st.selectbox("Selecionar cidade (SQLite):",
                                        options=list(cidade_opcoes.keys()))

        if st.button("Buscar Locais da Cidade"):
            try:
                nome_cidade = cidade_opcoes[cidade_selecionada]

                info_cidade = sqlite_db.buscar_cidade_por_nome(nome_cidade)

                if info_cidade:
                    st.write("**Informações da Cidade (SQLite):**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Cidade", info_cidade['nome'])
                    with col2:
                        st.metric("Estado", f"{info_cidade['estado_nome']} ({info_cidade['estado_uf']})")
                    with col3:
                        st.metric("População", f"{info_cidade['populacao']:,}" if info_cidade['populacao'] else "N/A")

                    locais_cidade = mongo_db.buscar_locais_por_cidade(nome_cidade)

                    if locais_cidade:
                        st.write(f"**Locais de Interesse (MongoDB): {len(locais_cidade)} encontrados**")

                        for local in locais_cidade:
                            with st.expander(f"📍 {local['nome_local']}"):
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write(f"**Categoria:** {local['categoria']}")
                                    st.write(f"**Descrição:** {local['descricao']}")
                                with col2:
                                    st.write(f"**Latitude:** {local['coordenadas']['latitude']}")
                                    st.write(f"**Longitude:** {local['coordenadas']['longitude']}")
                    else:
                        st.warning(f"Nenhum local de interesse cadastrado para {nome_cidade}")

            except Exception as e:
                st.error(f"Erro na consulta integrada: {e}")

def estatisticas(sqlite_db, mongo_db):
    st.header("📊 Estatísticas")

    try:
        col1, col2, col3, col4 = st.columns(4)

        paises_count = len(sqlite_db.listar_paises())
        estados_count = len(sqlite_db.listar_estados())
        cidades_count = len(sqlite_db.listar_cidades())
        locais = mongo_db.listar_locais()
        locais_count = len(locais)

        with col1:
            st.metric("Total de Países", paises_count)
        with col2:
            st.metric("Total de Estados", estados_count)
        with col3:
            st.metric("Total de Cidades", cidades_count)
        with col4:
            st.metric("Total de Locais", locais_count)

        st.subheader("📈 Distribuições")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Locais por Categoria:**")
            if locais:
                categorias_count = {}
                for local in locais:
                    cat = local.get('categoria', 'Sem categoria')
                    categorias_count[cat] = categorias_count.get(cat, 0) + 1

                df_cat = pd.DataFrame(list(categorias_count.items()),
                                    columns=['Categoria', 'Quantidade'])
                st.bar_chart(df_cat.set_index('Categoria'))

        with col2:
            st.write("**Locais por Estado:**")
            if locais:
                estados_count = {}
                for local in locais:
                    estado = local.get('estado', 'Sem estado')
                    estados_count[estado] = estados_count.get(estado, 0) + 1

                df_estados = pd.DataFrame(list(estados_count.items()),
                                        columns=['Estado', 'Quantidade'])
                st.bar_chart(df_estados.set_index('Estado'))

        if locais:
            st.subheader("🌍 Análise Geográfica")

            centro = GeoProcessamento.encontrar_centro_geografico(locais)
            col1, col2 = st.columns(2)

            with col1:
                st.metric("Centro Geográfico - Latitude", f"{centro[0]:.6f}")
            with col2:
                st.metric("Centro Geográfico - Longitude", f"{centro[1]:.6f}")

            stats = GeoProcessamento.calcular_estatisticas_distancia(locais, centro)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Distância Mínima", f"{stats['min_distancia']} km")
            with col2:
                st.metric("Distância Máxima", f"{stats['max_distancia']} km")
            with col3:
                st.metric("Distância Média", f"{stats['distancia_media']} km")
            with col4:
                st.metric("Distância Mediana", f"{stats['distancia_mediana']} km")

    except Exception as e:
        st.error(f"Erro ao gerar estatísticas: {e}")

if __name__ == "__main__":
    main()