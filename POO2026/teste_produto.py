import os
import subprocess
from produto import Produto
from produto_dao import ProdutoDAO

if os.name == "nt":
    subprocess.run(["cls"], check=False)
else:
    subprocess.run(["clear"], check=False)  # limpar a tela do terminal

# --- TESTES DA CLASSE PRODUTO ---
produto1 = Produto("Mouse sem fio", 49.90, 30)
produto2 = Produto("Camisa M", 50.0, 0)

produto2.descricao = "Camisa Polo"
print(f"Estoque de {produto2.descricao}: {produto2.estoque}")

produto1.incrementar_estoque(20)
print(f"Estoque de {produto1.descricao}: {produto1.estoque}")

produto1.decrementar_estoque(20)
print(f"Estoque de {produto1.descricao}: {produto1.estoque}")

if not produto1.decrementar_estoque(31):
    print("Estoque insuficiente.")

print(f"Estoque de {produto1.descricao}: {produto1.estoque}")

produto2.incrementar_estoque(10)
print(f"Estoque de {produto2.descricao}: {produto2.estoque}")

produto1.preco_unitario = 60
produto2.preco_unitario = -30
print(f"Preço unitário do {produto1.descricao}: R$ {produto1.preco_unitario}")
print(f"Preço unitário do {produto2.descricao}: R$ {produto2.preco_unitario}")

# --- TESTES DO PRODUTO_DAO (SQLITE) ---
dao = ProdutoDAO("teste_sisvenda.db")

# Garante estado limpo antes de inserir
dao.remover("P001")
dao.remover("P002")

print("\n--- INSERIR ---")
print("Inseriu produto1:", dao.inserir(produto1, codigo="P001"))
print("Inseriu produto2:", dao.inserir(produto2, codigo="P002"))

print("\n--- LISTAR ---")
for codigo, p in dao.listar():
    print(f"[{codigo}] {p.descricao} - R$ {p.preco_unitario:.2f} (Estoque: {p.estoque})")

print("\n--- PESQUISAR ---")
buscado = dao.pesquisar("P001")
if buscado:
    print("Encontrado:", buscado.descricao, buscado.preco_unitario, buscado.estoque)

print("\n--- ALTERAR ---")
if buscado:
    buscado.descricao = "Mouse sem fio Gamer"
    buscado.preco_unitario = 75.0
    print("Alterou P001:", dao.alterar(buscado, codigo="P001"))

buscado_apos_alterar = dao.pesquisar("P001")
if buscado_apos_alterar:
    print(
        "Após alterar:",
        buscado_apos_alterar.descricao,
        buscado_apos_alterar.preco_unitario,
    )

print("\n--- REMOVER ---")
print("Removeu P002:", dao.remover("P002"))
print("Produtos restantes após remover P002:")
for codigo, p in dao.listar():
    print(f"[{codigo}] {p.descricao} - R$ {p.preco_unitario:.2f} (Estoque: {p.estoque})")