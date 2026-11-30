import sqlite3
from pathlib  import Path
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "socorros.db"
def get_db_connection():
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
   conn = get_db_connection()
   try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ordens_servico (
                numero INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                telefone TEXT NOT NULL,
                equipamento TEXT NOT NULL,
                marca_modelo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL DEFAULT 0,
                situacao TEXT NOT NULL DEFAULT 'Pendente'
            )
        """)
        conn.execute("""
            INSERT INTO sqlite_sequence (name, seq)
            SELECT 'ordens_servico', 1000
            WHERE NOT EXISTS (
                SELECT 1 FROM sqlite_sequence
                WHERE name = 'ordens_servico'
            )
        """)

        conn.execute("""
            UPDATE sqlite_sequence
            SET seq = MAX(seq, 1000)
            WHERE name = 'ordens_servico'
        """)

        conn.commit()

   finally:
        conn.close()
def cadastrar_os(os):
    conn = get_db_connection()
    try:
        conn.execute("""INSERT INTO ordens_servico(cliente,\
                telefone,\
                equipamento,\
                marca_modelo,\
                descricao,\
                valor,\
                situacao)  VALUES(?,?,?,?,?,?,?)""", (os.cliente,os.telefone,
            os.equipamento,
            os.marca_modelo,
            os.descricao,
            os.valor,
            os.situacao.value)
        )
        conn.commit()
    
    
    finally:
        conn.close()
def listar_os():
    conn = get_db_connection()
    try:
        result = conn.execute("""SELECT * FROM ordens_servico ORDER BY numero DESC  """).fetchall()
        return result
    finally:
        conn.close()
def buscar_os(termo):
    conn = get_db_connection()
    try:
        resultado = conn.execute("""
        SELECT * FROM ordens_servico WHERE CAST(numero as TEXT ) = ? OR cliente LIKE ? ORDER BY  numero DESC            
        """, (termo, f"%{termo}%")).fetchall()
        

        return resultado
    finally:
        conn.close()
    