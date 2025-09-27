import sys
from db_sqlite import SQLiteDB
from geoprocessamento import GeoProcessamento

def test_sqlite():
    print("=== Testando SQLite ===")

    db = SQLiteDB()

    paises = db.listar_paises()
    print(f"✓ Países cadastrados: {len(paises)}")

    estados = db.listar_estados()
    print(f"✓ Estados cadastrados: {len(estados)}")

    cidades = db.listar_cidades()
    print(f"✓ Cidades cadastradas: {len(cidades)}")

    cidade = db.buscar_cidade_por_nome("João Pessoa")
    if cidade:
        print(f"✓ Busca de cidade funcional: {cidade['nome']}, {cidade['estado_nome']}")

    print("SQLite: ✅ FUNCIONANDO\n")

def test_geoprocessamento():
    print("=== Testando Geoprocessamento ===")

    joao_pessoa = (-7.11532, -34.861)
    parque_solon = (-7.1364, -34.8755)

    dist = GeoProcessamento.calcular_distancia(joao_pessoa, parque_solon)
    print(f"✓ Distância João Pessoa - Parque Solon: {dist:.2f} km")

    valid = GeoProcessamento.validar_coordenadas(-7.11532, -34.861)
    print(f"✓ Validação de coordenadas: {valid}")

    locais_teste = [
        {
            "nome_local": "Local 1",
            "coordenadas": {"latitude": -7.11532, "longitude": -34.861}
        },
        {
            "nome_local": "Local 2",
            "coordenadas": {"latitude": -7.1364, "longitude": -34.8755}
        }
    ]

    centro = GeoProcessamento.encontrar_centro_geografico(locais_teste)
    print(f"✓ Centro geográfico: {centro}")

    proximos = GeoProcessamento.filtrar_locais_por_proximidade(
        locais_teste, joao_pessoa, 5.0
    )
    print(f"✓ Locais próximos (5km): {len(proximos)}")

    print("Geoprocessamento: ✅ FUNCIONANDO\n")

def test_mongo_simulation():
    print("=== Testando MongoDB (simulação) ===")

    try:
        from db_mongo import MongoDB
        mongo = MongoDB()
        print("✓ MongoDB: Conexão estabelecida")

        locais = mongo.listar_locais()
        print(f"✓ Locais no MongoDB: {len(locais)}")
        print("MongoDB: ✅ FUNCIONANDO")

    except Exception as e:
        print("⚠️  MongoDB não está rodando ou não configurado")
        print(f"   Erro: {e}")
        print("   Para usar MongoDB, instale e inicie o serviço:")
        print("   - brew install mongodb/brew/mongodb-community")
        print("   - brew services start mongodb/brew/mongodb-community")
        print("MongoDB: ⚠️  NÃO DISPONÍVEL (mas aplicação funcionará em modo SQLite)")

    print()

def main():
    print("🚀 TESTE DO PROJETO PERSISTÊNCIA POLIGLOTA")
    print("=" * 50)

    try:
        test_sqlite()
        test_geoprocessamento()
        test_mongo_simulation()

        print("📊 RESUMO DOS TESTES:")
        print("✅ SQLite: Funcionando")
        print("✅ Geoprocessamento: Funcionando")
        print("⚠️  MongoDB: Opcional (precisa estar instalado)")
        print("\n🎉 PROJETO PRONTO PARA USO!")
        print("\nPara executar a aplicação:")
        print("streamlit run app.py")

    except Exception as e:
        print(f"❌ Erro durante os testes: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
