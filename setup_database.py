"""
Cria o banco de dados e carrega todas as tabelas do projeto.
Execute uma vez antes de abrir a aplicacao.
"""
import psycopg2
from psycopg2 import sql
from pathlib import Path

DB = {
    "host": "localhost",
    "database": "postgres",
    "user": "postgres",
    "password": "root",
    "port": "5432",
    "client_encoding": "UTF8",
}


def main():
    conn = psycopg2.connect(**DB)
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_database WHERE datname = 'oficina_db'")
    if cur.fetchone() is None:
        cur.execute(sql.SQL("CREATE DATABASE {} WITH ENCODING 'UTF8'").format(
            sql.Identifier("oficina_db")
        ))
        print("Banco oficina_db criado.")
    else:
        print("Banco oficina_db encontrado.")

    cur.close()
    conn.close()

    config = DB.copy()
    config["database"] = "oficina_db"
    conn = psycopg2.connect(**config)
    conn.autocommit = True
    script = Path(__file__).with_name("script.sql").read_text(encoding="utf-8")
    cur = conn.cursor()
    cur.execute(script)
    cur.close()
    conn.close()
    print("Tabelas, dados de exemplo e regras SQL carregados.")


if __name__ == "__main__":
    main()
