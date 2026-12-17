import sqlite3
from produto import Produto


class ProdutoDAO:
    def __init__(self, nome_banco: str = "sisvenda.db"):
        self.nome_banco = nome_banco
        self._codigos_por_obj: dict[int, str] = {}
        self._criar_tabela()

    def _conectar(self):
        return sqlite3.connect(self.nome_banco)

    def _criar_tabela(self):
        sql = """
        CREATE TABLE IF NOT EXISTS produtos (
            codigo TEXT PRIMARY KEY,
            descricao TEXT NOT NULL,
            preco_unitario REAL NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0
        )
        """
        with self._conectar() as conn:
            conn.execute(sql)
            conn.commit()

    def obter_codigo(self, produto: Produto) -> str:
        """Retorna o código associado ao objeto ou gera um novo caso ainda não tenha."""
        codigo_existente = getattr(produto, "codigo", None)
        if codigo_existente:
            return str(codigo_existente)

        obj_id = id(produto)
        if obj_id not in self._codigos_por_obj:
            self._codigos_por_obj[obj_id] = f"PROD-{obj_id}"
        return self._codigos_por_obj[obj_id]

    def inserir(self, produto: Produto, codigo: str | None = None) -> bool:
        codigo_final = codigo or self.obter_codigo(produto)
        self._codigos_por_obj[id(produto)] = codigo_final

        sql = """
        INSERT INTO produtos (codigo, descricao, preco_unitario, estoque)
        VALUES (?, ?, ?, ?)
        """
        try:
            with self._conectar() as conn:
                conn.execute(
                    sql,
                    (
                        codigo_final,
                        produto.descricao,
                        produto.preco_unitario,
                        produto.estoque,
                    ),
                )
                conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def pesquisar(self, codigo: str) -> Produto | None:
        sql = """
        SELECT codigo, descricao, preco_unitario, estoque
        FROM produtos
        WHERE codigo = ?
        """
        with self._conectar() as conn:
            cursor = conn.execute(sql, (codigo,))
            linha = cursor.fetchone()

        if linha is None:
            return None

        codigo_db, descricao_db, preco_db, estoque_db = linha
        prod = Produto(descricao_db, preco_db, estoque_db)
        self._codigos_por_obj[id(prod)] = codigo_db
        return prod

    def alterar(self, produto: Produto, codigo: str | None = None) -> bool:
        codigo_final = codigo or self.obter_codigo(produto)
        sql = """
        UPDATE produtos
        SET descricao = ?, preco_unitario = ?, estoque = ?
        WHERE codigo = ?
        """
        with self._conectar() as conn:
            cursor = conn.execute(
                sql,
                (
                    produto.descricao,
                    produto.preco_unitario,
                    produto.estoque,
                    codigo_final,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0

    def remover(self, codigo: str) -> bool:
        sql = "DELETE FROM produtos WHERE codigo = ?"
        with self._conectar() as conn:
            cursor = conn.execute(sql, (codigo,))
            conn.commit()
            return cursor.rowcount > 0

    def listar(self) -> list[tuple[str, Produto]]:
        """Retorna uma lista de tuplas (codigo, produto)."""
        sql = """
        SELECT codigo, descricao, preco_unitario, estoque
        FROM produtos
        ORDER BY codigo
        """
        with self._conectar() as conn:
            cursor = conn.execute(sql)
            linhas = cursor.fetchall()

        resultado: list[tuple[str, Produto]] = []
        for codigo_db, descricao_db, preco_db, estoque_db in linhas:
            prod = Produto(descricao_db, preco_db, estoque_db)
            self._codigos_por_obj[id(prod)] = codigo_db
            resultado.append((codigo_db, prod))
        return resultado