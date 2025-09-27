import sqlite3
import pandas as pd
from typing import List, Dict, Optional

class SQLiteDB:
    def __init__(self, db_path: str = "projeto.db"):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS paises (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL UNIQUE,
                    codigo TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS estados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    uf TEXT NOT NULL UNIQUE,
                    pais_id INTEGER,
                    FOREIGN KEY (pais_id) REFERENCES paises (id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cidades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    estado_id INTEGER,
                    populacao INTEGER,
                    FOREIGN KEY (estado_id) REFERENCES estados (id)
                )
            ''')

            conn.commit()

            self.insert_initial_data()

    def insert_initial_data(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM paises")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO paises (nome, codigo) VALUES (?, ?)",
                             ("Brasil", "BR"))

                pais_id = cursor.lastrowid

                estados_data = [
                    ("Paraíba", "PB", pais_id),
                    ("São Paulo", "SP", pais_id),
                    ("Rio de Janeiro", "RJ", pais_id),
                    ("Minas Gerais", "MG", pais_id)
                ]

                cursor.executemany("INSERT INTO estados (nome, uf, pais_id) VALUES (?, ?, ?)",
                                 estados_data)

                cidades_data = [
                    ("João Pessoa", 1, 817511),
                    ("Campina Grande", 1, 413830),
                    ("São Paulo", 2, 12396372),
                    ("Santos", 2, 433656),
                    ("Rio de Janeiro", 3, 6747815),
                    ("Niterói", 3, 515317),
                    ("Belo Horizonte", 4, 2722000),
                    ("Uberlândia", 4, 699097)
                ]

                cursor.executemany("INSERT INTO cidades (nome, estado_id, populacao) VALUES (?, ?, ?)",
                                 cidades_data)

                conn.commit()

    def inserir_pais(self, nome: str, codigo: str) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO paises (nome, codigo) VALUES (?, ?)", (nome, codigo))
            conn.commit()
            return cursor.lastrowid

    def inserir_estado(self, nome: str, uf: str, pais_id: int) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO estados (nome, uf, pais_id) VALUES (?, ?, ?)",
                         (nome, uf, pais_id))
            conn.commit()
            return cursor.lastrowid

    def inserir_cidade(self, nome: str, estado_id: int, populacao: int = None) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO cidades (nome, estado_id, populacao) VALUES (?, ?, ?)",
                         (nome, estado_id, populacao))
            conn.commit()
            return cursor.lastrowid

    def listar_paises(self) -> pd.DataFrame:
        with self.get_connection() as conn:
            return pd.read_sql_query("SELECT * FROM paises ORDER BY nome", conn)

    def listar_estados(self, pais_id: int = None) -> pd.DataFrame:
        with self.get_connection() as conn:
            if pais_id:
                query = """
                    SELECT e.*, p.nome as pais_nome
                    FROM estados e
                    JOIN paises p ON e.pais_id = p.id
                    WHERE e.pais_id = ?
                    ORDER BY e.nome
                """
                return pd.read_sql_query(query, conn, params=(pais_id,))
            else:
                query = """
                SELECT e.*, p.nome as pais_nome
                FROM estados e
                JOIN paises p ON e.pais_id = p.id
                ORDER BY e.nome
                """
                return pd.read_sql_query(query, conn)

    def listar_cidades(self, estado_id: int = None) -> pd.DataFrame:
        with self.get_connection() as conn:
            if estado_id:
                query = """
                    SELECT c.*, e.nome as estado_nome, e.uf as estado_uf
                    FROM cidades c
                    JOIN estados e ON c.estado_id = e.id
                    WHERE c.estado_id = ?
                    ORDER BY c.nome
                """
                return pd.read_sql_query(query, conn, params=(estado_id,))
            else:
                query = """
                    SELECT c.*, e.nome as estado_nome, e.uf as estado_uf
                    FROM cidades c
                    JOIN estados e ON c.estado_id = e.id
                    ORDER BY c.nome
                """
                return pd.read_sql_query(query, conn)

    def buscar_cidade_por_nome(self, nome: str) -> Optional[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT c.*, e.nome as estado_nome, e.uf as estado_uf, p.nome as pais_nome
                FROM cidades c
                JOIN estados e ON c.estado_id = e.id
                JOIN paises p ON e.pais_id = p.id
                WHERE c.nome = ?
            """
            cursor.execute(query, (nome,))
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            return None

    def buscar_estado_por_uf(self, uf: str) -> Optional[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT e.*, p.nome as pais_nome
                FROM estados e
                JOIN paises p ON e.pais_id = p.id
                WHERE e.uf = ?
            """
            cursor.execute(query, (uf,))
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            return None