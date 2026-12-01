import hmac
import sqlite3

from app.models.OrdemServico import OrdemServico, StrSituacao
from pathlib import Path
import hashlib
import secrets
import base64
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "socorros.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    cursor = conn.cursor()

    return conn, cursor


def init_db():
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                senha_hash TEXT NOT NULL,
                cargo TEXT NOT NULL CHECK(
                    cargo IN ('funcionario', 'cliente')
                )
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ordens_servico (
                numero INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                telefone TEXT NOT NULL,
                equipamento TEXT NOT NULL,
                marca_modelo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL DEFAULT 0,
                situacao TEXT NOT NULL DEFAULT 'Pendente',
                id_funcionario INTEGER,
                id_cliente INTEGER,
                FOREIGN KEY (id_funcionario) REFERENCES usuarios(id),
                FOREIGN KEY (id_cliente) REFERENCES usuarios(id)
            )
        """)

        cursor.execute("""
            INSERT INTO sqlite_sequence (name, seq)
            SELECT 'ordens_servico', 1000
            WHERE NOT EXISTS (
                SELECT 1 FROM sqlite_sequence
                WHERE name = 'ordens_servico'
            )
        """)

        cursor.execute("""
            UPDATE sqlite_sequence
            SET seq = MAX(seq, 1000)
            WHERE name = 'ordens_servico'
        """)

        conn.commit()

    finally:
        cursor.close()
        conn.close()

def gerar_hash(senha):
  
      salt = secrets.token_bytes(16)
  
      hash_senha = hashlib.pbkdf2_hmac(
          "sha256",
          senha.encode("utf-8"),
          salt,
          600000
      )
  
      return (
          f"pbkdf2_sha256$600000$"
          f"{base64.b64encode(salt).decode()}$"
          f"{base64.b64encode(hash_senha).decode()}"
      )
def cadastrar_os(os,id_cliente):
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            INSERT INTO ordens_servico (
                cliente,
                telefone,
                equipamento,
                marca_modelo,
                descricao,
                valor,
                situacao,
                id_cliente
            ) VALUES (?, ?, ?, ?, ?, ?, ?,?)
        """, (
            os.cliente,
            os.telefone,
            os.equipamento,
            os.marca_modelo,
            os.descricao,
            os.valor,
            os.situacao.value,
            id_cliente
        ))

        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def listar_os():
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT * FROM ordens_servico
            ORDER BY numero DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()
def atualizar_situacao_os(numero, situacao):
    # Garante que a situação seja uma das válidas do sistema
    situacao_valida = StrSituacao(situacao).value

    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            UPDATE ordens_servico
            SET situacao = ?
            WHERE numero = ?
        """, (situacao_valida, numero))

        conn.commit()
        return cursor.rowcount > 0

    finally:
        cursor.close()
        conn.close()
def listar_clientes():
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT id, nome, email
            FROM usuarios
            WHERE cargo = 'cliente'
            ORDER BY nome
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

def buscar_os(termo):
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT * FROM ordens_servico
            WHERE CAST(numero AS TEXT) = ?
            OR cliente LIKE ?
            ORDER BY numero DESC
        """, (termo, f"%{termo}%"))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()
def cadastrar_usuario(nome, email, senha, cargo="cliente"):
    conn, cursor = get_db_connection()

    try:
       pwd = gerar_hash(senha)

       cursor.execute("""
            INSERT INTO usuarios (
                nome,
                email,
                senha_hash,
                cargo
            ) VALUES (?, ?, ?, ?)
        """, (nome, email,pwd, cargo))

       conn.commit()
       return True

    except sqlite3.IntegrityError:
        return False

    finally:
        cursor.close()
        conn.close()
def autenticar_usuario(email, senha):
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT id, nome, email, senha_hash, cargo
            FROM usuarios
            WHERE email = ?
        """, (email.strip().lower(),))

        usuario = cursor.fetchone()

        if usuario is None:
            return None

        if not verificar_senha(senha, usuario["senha_hash"]):
            return None

        return {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "cargo": usuario["cargo"]
        }

    finally:
        cursor.close()
        conn.close()
        
def verificar_senha(senha, senha_hash):
    algoritmo, iteracoes, salt, hash_original = senha_hash.split("$")

    salt = base64.b64decode(salt)
    hash_original = base64.b64decode(hash_original)

    novo_hash = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        int(iteracoes)
    )

    return hmac.compare_digest(novo_hash, hash_original)
def listar_os_cliente(id_cliente):
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT
                numero,
                equipamento,
                marca_modelo,
                descricao,
                valor,
                situacao
            FROM ordens_servico
            WHERE id_cliente = ?
            ORDER BY numero DESC
        """, (id_cliente,))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()
    
def recriar_banco():
    conn, cursor = get_db_connection()

    try:
        cursor.execute("DROP TABLE IF EXISTS ordens_servico")
        cursor.execute("DROP TABLE IF EXISTS usuarios")
        conn.commit()

    finally:
        cursor.close()
        conn.close()

    init_db()