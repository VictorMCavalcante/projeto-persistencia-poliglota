from pymongo import MongoClient
from typing import List, Dict, Optional
import streamlit as st

class MongoDB:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/", database_name: str = "projeto_poliglota"):
        try:
            self.client = MongoClient(connection_string)
            self.db = self.client[database_name]
            self.collection = self.db.locais
            self.init_sample_data()
        except Exception as e:
            st.error(f"Erro ao conectar com MongoDB: {e}")
            st.info("Certifique-se de que o MongoDB está rodando localmente ou configure a string de conexão correta.")

    def init_sample_data(self):
        try:
            if self.collection.count_documents({}) == 0:
                sample_data = [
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
                    },
                    {
                        "nome_local": "Estação Cabo Branco",
                        "cidade": "João Pessoa",
                        "estado": "Paraíba",
                        "coordenadas": {
                            "latitude": -7.1489,
                            "longitude": -34.7977
                        },
                        "descricao": "Centro cultural com arquitetura moderna.",
                        "categoria": "Centro Cultural"
                    },
                    {
                        "nome_local": "Parque Solon de Lucena",
                        "cidade": "João Pessoa",
                        "estado": "Paraíba",
                        "coordenadas": {
                            "latitude": -7.1364,
                            "longitude": -34.8755
                        },
                        "descricao": "Parque urbano com lagoa no centro da cidade.",
                        "categoria": "Parque"
                    },
                    {
                        "nome_local": "Teatro Municipal Severino Cabral",
                        "cidade": "Campina Grande",
                        "estado": "Paraíba",
                        "coordenadas": {
                            "latitude": -7.2159,
                            "longitude": -35.8809
                        },
                        "descricao": "Principal teatro da cidade.",
                        "categoria": "Teatro"
                    },
                    {
                        "nome_local": "Museu do Algodão",
                        "cidade": "Campina Grande",
                        "estado": "Paraíba",
                        "coordenadas": {
                            "latitude": -7.2196,
                            "longitude": -35.8768
                        },
                        "descricao": "Museu dedicado à história do algodão na região.",
                        "categoria": "Museu"
                    },
                    {
                        "nome_local": "Cristo Redentor",
                        "cidade": "Rio de Janeiro",
                        "estado": "Rio de Janeiro",
                        "coordenadas": {
                            "latitude": -22.9519,
                            "longitude": -43.2105
                        },
                        "descricao": "Famosa estátua no topo do Corcovado.",
                        "categoria": "Monumento"
                    },
                    {
                        "nome_local": "Masp",
                        "cidade": "São Paulo",
                        "estado": "São Paulo",
                        "coordenadas": {
                            "latitude": -23.5615,
                            "longitude": -46.6558
                        },
                        "descricao": "Museu de Arte de São Paulo.",
                        "categoria": "Museu"
                    },
                    {
                        "nome_local": "Parque Ibirapuera",
                        "cidade": "São Paulo",
                        "estado": "São Paulo",
                        "coordenadas": {
                            "latitude": -23.5873,
                            "longitude": -46.6573
                        },
                        "descricao": "Grande parque urbano no centro de São Paulo.",
                        "categoria": "Parque"
                    }
                ]
                self.collection.insert_many(sample_data)
        except Exception as e:
            print(f"Erro ao inserir dados de exemplo: {e}")

    def inserir_local(self, local_data: Dict) -> str:
        try:
            result = self.collection.insert_one(local_data)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Erro ao inserir local: {e}")

    def listar_locais(self, filtros: Dict = None) -> List[Dict]:
        try:
            if filtros:
                cursor = self.collection.find(filtros)
            else:
                cursor = self.collection.find()
            return list(cursor)
        except Exception as e:
            raise Exception(f"Erro ao listar locais: {e}")

    def buscar_locais_por_cidade(self, cidade: str) -> List[Dict]:
        try:
            return list(self.collection.find({"cidade": cidade}))
        except Exception as e:
            raise Exception(f"Erro ao buscar locais por cidade: {e}")

    def buscar_locais_por_estado(self, estado: str) -> List[Dict]:
        try:
            return list(self.collection.find({"estado": estado}))
        except Exception as e:
            raise Exception(f"Erro ao buscar locais por estado: {e}")

    def buscar_locais_por_categoria(self, categoria: str) -> List[Dict]:
        try:
            return list(self.collection.find({"categoria": categoria}))
        except Exception as e:
            raise Exception(f"Erro ao buscar locais por categoria: {e}")

    def buscar_locais_proximos(self, latitude: float, longitude: float, raio_km: float) -> List[Dict]:
        try:
            pipeline = [
                {
                    "$addFields": {
                        "distancia": {
                            "$multiply": [
                                6371,
                                {
                                    "$acos": {
                                        "$add": [
                                            {
                                                "$multiply": [
                                                    {"$sin": {"$degreesToRadians": latitude}},
                                                    {"$sin": {"$degreesToRadians": "$coordenadas.latitude"}}
                                                ]
                                            },
                                            {
                                                "$multiply": [
                                                    {"$cos": {"$degreesToRadians": latitude}},
                                                    {"$cos": {"$degreesToRadians": "$coordenadas.latitude"}},
                                                    {"$cos": {
                                                        "$degreesToRadians": {
                                                            "$subtract": ["$coordenadas.longitude", longitude]
                                                        }
                                                    }}
                                                ]
                                            }
                                        ]
                                    }
                                }
                            ]
                        }
                    }
                },
                {
                    "$match": {
                        "distancia": {"$lte": raio_km}
                    }
                },
                {
                    "$sort": {"distancia": 1}
                }
            ]
            return list(self.collection.aggregate(pipeline))
        except Exception as e:
            raise Exception(f"Erro ao buscar locais próximos: {e}")

    def atualizar_local(self, local_id: str, dados_atualizados: Dict) -> bool:
        try:
            from bson import ObjectId
            result = self.collection.update_one(
                {"_id": ObjectId(local_id)},
                {"$set": dados_atualizados}
            )
            return result.modified_count > 0
        except Exception as e:
            raise Exception(f"Erro ao atualizar local: {e}")

    def deletar_local(self, local_id: str) -> bool:
        try:
            from bson import ObjectId
            result = self.collection.delete_one({"_id": ObjectId(local_id)})
            return result.deleted_count > 0
        except Exception as e:
            raise Exception(f"Erro ao deletar local: {e}")

    def obter_categorias_unicas(self) -> List[str]:
        try:
            return self.collection.distinct("categoria")
        except Exception as e:
            raise Exception(f"Erro ao obter categorias: {e}")

    def obter_cidades_unicas(self) -> List[str]:
        try:
            return self.collection.distinct("cidade")
        except Exception as e:
            raise Exception(f"Erro ao obter cidades: {e}")

    def obter_estados_unicos(self) -> List[str]:
        try:
            return self.collection.distinct("estado")
        except Exception as e:
            raise Exception(f"Erro ao obter estados: {e}")

    def contar_locais_por_cidade(self) -> Dict:
        try:
            pipeline = [
                {"$group": {"_id": "$cidade", "total": {"$sum": 1}}},
                {"$sort": {"total": -1}}
            ]
            result = list(self.collection.aggregate(pipeline))
            return {item["_id"]: item["total"] for item in result}
        except Exception as e:
            raise Exception(f"Erro ao contar locais por cidade: {e}")

    def fechar_conexao(self):
        try:
            self.client.close()
        except Exception as e:
            print(f"Erro ao fechar conexão: {e}")