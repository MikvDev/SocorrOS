from app.models.database import (
    get_db_connection,
    gerar_hash
)


def criar_funcionario_padrao():
    conn, cursor = get_db_connection()

    try:
        cursor.execute("""
            SELECT id FROM usuarios
            WHERE email = ?
        """, ("admin@socorros.com",))

        funcionario = cursor.fetchone()

        if funcionario:
            print("Funcionário padrão já existe.")
            return

        senha_hash = gerar_hash("Admin@123")

        cursor.execute("""
            INSERT INTO usuarios (nome, email, senha_hash, cargo)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrador",
            "admin@socorros.com",
            senha_hash,
            "funcionario"
        ))

        conn.commit()
        print("Funcionário padrão criado com sucesso!")

    finally:
        cursor.close()
        conn.close()