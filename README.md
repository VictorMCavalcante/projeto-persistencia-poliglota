# 🌍 Projeto Persistência Poliglota com Geoprocessamento

Sistema desenvolvido em Python que implementa **Persistência Poliglota** utilizando **SQLite** e
**MongoDB** para armazenar e consultar dados em diferentes contextos, com funcionalidades avançadas
de **geoprocessamento** e interface interativa em **Streamlit**.

## 👥 Grupo

- **Victor Medeiros**
- **Lucas Alcântara**
- **Tiago Monteiro**

## 📋 Características Principais

- **Persistência Poliglota**: SQLite para dados estruturados + MongoDB para documentos JSON com
  coordenadas geográficas
- **Geoprocessamento**: Cálculo de distâncias, consultas por proximidade e análise espacial
- **Interface Interativa**: Dashboard completo em Streamlit com visualização de mapas
- **Funcionalidades Integradas**: Consultas que combinam dados de ambos os bancos

## 🏗️ Arquitetura do Sistema

### Componentes Principais

1. **SQLite Database (`db_sqlite.py`)**
   - Armazena dados tabulares estruturados (países, estados, cidades)
   - Relacionamentos bem definidos entre entidades
   - Dados de referência geográfica

2. **MongoDB Database (`db_mongo.py`)**
   - Armazena documentos JSON com coordenadas geográficas
   - Locais de interesse com metadados
   - Consultas espaciais e agregações

3. **Geoprocessamento (`geoprocessamento.py`)**
   - Cálculos de distância usando fórmula de Haversine
   - Filtros por proximidade geográfica
   - Análises estatísticas espaciais

4. **Interface Streamlit (`app.py`)**
   - Dashboard interativo
   - Visualização de mapas com Folium
   - Formulários para inserção de dados
   - Consultas integradas

## 🚀 Como Executar

### Pré-requisitos

- Python 3.10+
- MongoDB (opcional - aplicação funciona sem ele)

### Instalação

1. **Clone o repositório e navegue até o diretório:**

```bash
cd projeto_persistencia_poliglota
```

2. **Instale as dependências:**

```bash
pip install -r requirements.txt
```

3. **Execute os testes básicos:**

```bash
python test_basic.py
```

4. **Execute a aplicação:**

```bash
streamlit run app.py
```

### Configuração do MongoDB (Opcional)

Para funcionalidade completa, instale e inicie o MongoDB:

```bash
# macOS com Homebrew
brew install mongodb/brew/mongodb-community
brew services start mongodb/brew/mongodb-community

# Ubuntu/Debian
sudo apt-get install mongodb
sudo systemctl start mongod

# Windows
# Baixe e instale do site oficial: https://www.mongodb.com/try/download/community
```

## 📊 Estrutura dos Dados

### SQLite - Dados Estruturados

**Tabela: paises**

```sql
id INTEGER PRIMARY KEY
nome TEXT NOT NULL
codigo TEXT NOT NULL
```

**Tabela: estados**

```sql
id INTEGER PRIMARY KEY
nome TEXT NOT NULL
uf TEXT NOT NULL
pais_id INTEGER (FK)
```

**Tabela: cidades**

```sql
id INTEGER PRIMARY KEY
nome TEXT NOT NULL
estado_id INTEGER (FK)
populacao INTEGER
```

### MongoDB - Documentos JSON

**Coleção: locais**

```json
{
  "nome_local": "Praça da Independência",
  "cidade": "João Pessoa",
  "estado": "Paraíba",
  "coordenadas": {
    "latitude": -7.11532,
    "longitude": -34.861
  },
  "descricao": "Ponto turístico central da cidade.",
  "categoria": "Praça"
}
```

## 🛠️ Funcionalidades Implementadas

### 1. Gerenciamento de Dados (SQLite)

- ✅ Cadastro de países, estados e cidades
- ✅ Consultas relacionais
- ✅ Busca por nome e filtros
- ✅ Dados iniciais pré-carregados

### 2. Gerenciamento de Locais (MongoDB)

- ✅ Cadastro de locais com coordenadas
- ✅ Categorização (Parque, Museu, Teatro, etc.)
- ✅ Filtros por cidade, estado e categoria
- ✅ Validação de coordenadas

### 3. Geoprocessamento

- ✅ Cálculo de distâncias entre coordenadas
- ✅ Busca por proximidade (raio em km)
- ✅ Centro geográfico de conjuntos de pontos
- ✅ Estatísticas de distância (min, max, média, mediana)
- ✅ Validação de coordenadas geográficas

### 4. Visualização e Interface

- ✅ Dashboard com métricas gerais
- ✅ Mapas interativos com Folium
- ✅ Formulários para inserção de dados
- ✅ Filtros dinâmicos
- ✅ Visualização de raios de proximidade

### 5. Consultas Integradas

- ✅ Seleção de cidade (SQLite) + locais relacionados (MongoDB)
- ✅ Cruzamento de informações entre bancos
- ✅ Estatísticas combinadas

## 📐 Exemplos de Uso

### Cálculo de Distância

```python
from geoprocessamento import GeoProcessamento

# Coordenadas de dois pontos
joao_pessoa = (-7.11532, -34.861)
parque_solon = (-7.1364, -34.8755)

# Calcular distância
distancia = GeoProcessamento.calcular_distancia(joao_pessoa, parque_solon)
print(f"Distância: {distancia:.2f} km")  # Resultado: 2.83 km
```

### Busca por Proximidade

```python
from db_mongo import MongoDB
from geoprocessamento import GeoProcessamento

mongo = MongoDB()
locais = mongo.listar_locais()

# Buscar locais em um raio de 10km de João Pessoa
ponto_referencia = (-7.11532, -34.861)
locais_proximos = GeoProcessamento.filtrar_locais_por_proximidade(
    locais, ponto_referencia, 10.0
)

for local in locais_proximos:
    print(f"{local['nome_local']}: {local['distancia_km']} km")
```

### Consulta Integrada

```python
from db_sqlite import SQLiteDB
from db_mongo import MongoDB

sqlite_db = SQLiteDB()
mongo_db = MongoDB()

# Buscar cidade no SQLite
cidade = sqlite_db.buscar_cidade_por_nome("João Pessoa")
print(f"População: {cidade['populacao']:,}")

# Buscar locais da cidade no MongoDB
locais = mongo_db.buscar_locais_por_cidade("João Pessoa")
print(f"Locais de interesse: {len(locais)}")
```

## 🎯 Funcionalidades da Interface

### Dashboard Principal

- Métricas gerais do sistema
- Gráficos de distribuição
- Resumo dos dados armazenados

### Gerenciar Cidades (SQLite)

- Listar todas as cidades
- Adicionar novas cidades
- Buscar por nome

### Gerenciar Locais (MongoDB)

- Listar locais com coordenadas
- Adicionar novos pontos de interesse
- Filtrar por cidade, estado ou categoria

### Visualizar Mapas

- Mapas interativos com todos os locais
- Filtros por cidade e categoria
- Visualização de raios de proximidade
- Estatísticas dos locais exibidos

### Consultas Geográficas

- Busca por proximidade com raio configurável
- Cálculo de distância entre dois pontos
- Consultas integradas SQLite + MongoDB

### Estatísticas

- Distribuições por categoria e estado
- Centro geográfico dos locais
- Análises de distância

## 🧪 Testes e Validação

Execute o script de teste para validar todas as funcionalidades:

```bash
python test_basic.py
```

**Resultados esperados:**

- ✅ SQLite: Funcionando
- ✅ Geoprocessamento: Funcionando
- ⚠️ MongoDB: Opcional (se não estiver instalado)

## 📦 Dependências

```
streamlit==1.28.1      # Interface web interativa
pymongo==4.6.0         # Driver do MongoDB
geopy==2.4.1           # Cálculos geográficos
folium==0.15.0         # Mapas interativos
pandas==2.1.4          # Manipulação de dados
streamlit-folium==0.15.1  # Integração Folium + Streamlit
```

## 🔧 Configurações Avançadas

### String de Conexão MongoDB

Para usar um MongoDB remoto, edite `db_mongo.py`:

```python
mongo_db = MongoDB(
    connection_string="mongodb://usuario:senha@host:porta/",
    database_name="seu_database"
)
```

### Personalização de Dados

Os dados iniciais estão em:

- `db_sqlite.py`: método `insert_initial_data()`
- `db_mongo.py`: método `init_sample_data()`

## 🚨 Solução de Problemas

### MongoDB não conecta

```
Erro: Connection refused
```

**Solução:** Verifique se o MongoDB está rodando:

```bash
# Verificar status
brew services list | grep mongodb

# Iniciar serviço
brew services start mongodb/brew/mongodb-community
```

### Dependências não instaladas

```
ModuleNotFoundError: No module named 'streamlit'
```

**Solução:**

```bash
pip install -r requirements.txt
```

### Streamlit não encontrado

```
command not found: streamlit
```

**Solução:** Adicione ao PATH ou use caminho completo:

```bash
python -m streamlit run app.py
```

## 📈 Possíveis Extensões

1. **Autenticação**: Sistema de login para múltiplos usuários
2. **APIs REST**: Endpoints para integração com outras aplicações
3. **Cache**: Redis para otimizar consultas geográficas
4. **Backup**: Sistema automático de backup dos dados
5. **Análises Avançadas**: Machine Learning para padrões geográficos
6. **Import/Export**: Suporte a KML, GeoJSON, CSV
7. **Notificações**: Alertas por proximidade ou eventos

## 👨‍💻 Estrutura do Código

```
projeto_persistencia_poliglota/
│
├── app.py                 # Aplicação principal Streamlit
├── db_sqlite.py          # Módulo SQLite
├── db_mongo.py           # Módulo MongoDB
├── geoprocessamento.py   # Funções geográficas
├── test_basic.py         # Testes básicos
├── requirements.txt      # Dependências
├── README.md            # Esta documentação
└── projeto.db           # Banco SQLite (criado automaticamente)
```

## 📜 Licença

Este projeto foi desenvolvido para fins educacionais como parte do curso de Tendências em
Computação.

---

**🎉 Projeto pronto para uso! Execute `streamlit run app.py` para começar.**
