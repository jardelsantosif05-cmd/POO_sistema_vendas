import os
import subprocess
from produto import Produto
from venda import Venda
from pagamento import (
    PagamentoDebito,
    PagamentoPix,
    PagamentoDinheiro,
    PagamentoCartao,
)


def limpar_tela():
    if os.name == "nt":
        subprocess.run(["cls"], check=False)
    else:
        subprocess.run(["clear"], check=False)


def exibir_menu():
    print("\n" + "=" * 35)
    print("       SISTEMA DE VENDAS")
    print("=" * 35)
    print("1. Cadastrar produto")
    print("2. Alterar produto")
    print("3. Listar produtos")
    print("4. Realizar venda")
    print("5. Relatório de vendas")
    print("0. Sair")
    print("=" * 35)


def cadastrar_produto(produtos: list):
    print("\n--- CADASTRAR PRODUTO ---")
    descricao = input("Descrição do produto: ").strip()
    if not descricao:
        print("Descrição inválida.")
        return

    try:
        preco = float(input("Preço unitário (R$): ").replace(",", "."))
        estoque = int(input("Quantidade em estoque: "))
        if preco < 0 or estoque < 0:
            print("Preço e estoque não podem ser negativos.")
            return

        novo_produto = Produto(
            descricao=descricao, preco_unitario=preco, estoque=estoque
        )
        produtos.append(novo_produto)
        print(f"Produto '{novo_produto.descricao}' cadastrado com sucesso!")
    except ValueError:
        print("Erro: Digite valores numéricos válidos para preço e estoque.")


def listar_produtos(produtos: list):
    print("\n--- LISTA DE PRODUTOS ---")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    for i, prod in enumerate(produtos, start=1):
        print(
            f"[{i}] {prod.descricao} | Preço: R$ {prod.preco_unitario:.2f} | Estoque: {prod.estoque}"
        )


def alterar_produto(produtos: list):
    print("\n--- ALTERAR PRODUTO ---")
    if not produtos:
        print("Nenhum produto cadastrado para alterar.")
        return

    listar_produtos(produtos)
    try:
        indice = int(input("\nDigite o número do produto que deseja alterar: ")) - 1
        if indice < 0 or indice >= len(produtos):
            print("Produto inválido.")
            return

        produto = produtos[indice]
        print(f"\nEditando: {produto.descricao}")
        print("(Deixe em branco e pressione Enter para manter o valor atual)")

        nova_desc = input(f"Nova descrição [{produto.descricao}]: ").strip()
        if nova_desc:
            produto.descricao = nova_desc

        novo_preco_str = (
            input(f"Novo preço unitário [R$ {produto.preco_unitario:.2f}]: ")
            .strip()
            .replace(",", ".")
        )
        if novo_preco_str:
            novo_preco = float(novo_preco_str)
            if novo_preco > 0:
                produto.preco_unitario = novo_preco
            else:
                print("Preço inválido. Mantendo o valor anterior.")

        novo_estoque_str = input(
            f"Adicionar/Remover estoque (ex: 10 ou -5) [Atual: {produto.estoque}]: "
        ).strip()
        if novo_estoque_str:
            ajuste = int(novo_estoque_str)
            if ajuste > 0:
                produto.incrementar_estoque(ajuste)
            elif ajuste < 0:
                if not produto.decrementar_estoque(abs(ajuste)):
                    print("Estoque insuficiente para essa redução.")

        print("Produto atualizado com sucesso!")
    except ValueError:
        print("Entrada inválida. Operação cancelada.")


def realizar_venda(produtos: list, vendas: list):
    print("\n--- REALIZAR VENDA ---")
    if not produtos:
        print("Não há produtos cadastrados para realizar uma venda.")
        return

    venda_atual = Venda()
    itens_adicionados = 0

    while True:
        listar_produtos(produtos)
        try:
            escolha = int(
                input("\nNúmero do produto (ou 0 para concluir os itens): ")
            )
            if escolha == 0:
                break

            indice = escolha - 1
            if indice < 0 or indice >= len(produtos):
                print("Produto inválido.")
                continue

            produto_selecionado = produtos[indice]
            qtd = int(
                input(
                    f"Quantidade de '{produto_selecionado.descricao}' (Disponível: {produto_selecionado.estoque}): "
                )
            )

            if qtd <= 0:
                print("A quantidade deve ser maior que zero.")
                continue

            if produto_selecionado.estoque >= qtd:
                venda_atual.adicionar_item(produto_selecionado, qtd)
                itens_adicionados += 1
                print(
                    f"{qtd}x '{produto_selecionado.descricao}' adicionado(s) à venda."
                )
            else:
                print("Estoque insuficiente para essa quantidade.")

        except ValueError:
            print("Digite apenas números válidos.")

    if itens_adicionados == 0:
        print("Venda cancelada (nenhum item adicionado).")
        return

    print(f"\nSubtotal da venda: R$ {venda_atual.calcular_valor_total():.2f}")
    print("\nEscolha a forma de pagamento:")
    print("1. Débito (sem alteração)")
    print("2. Pix (5% de desconto)")
    print("3. Dinheiro (3% de desconto)")
    print("4. Cartão de Crédito (5% de acréscimo)")

    while True:
        opcao_pag = input("Opção de pagamento: ").strip()
        if opcao_pag == "1":
            pagamento = PagamentoDebito(0)
            modalidade = "Débito"
            break
        elif opcao_pag == "2":
            pagamento = PagamentoPix(0)
            modalidade = "Pix"
            break
        elif opcao_pag == "3":
            pagamento = PagamentoDinheiro(0)
            modalidade = "Dinheiro"
            break
        elif opcao_pag == "4":
            pagamento = PagamentoCartao(0)
            modalidade = "Cartão de Crédito"
            break
        else:
            print("Opção inválida. Escolha entre 1 e 4.")

    valor_final = venda_atual.finalizar_venda(pagamento)
    print(venda_atual)
    print(f"Forma de pagamento: {modalidade}")
    print(f"VALOR FINAL PAGO: R$ {valor_final:.2f}")
    print("=" * 34)

    vendas.append(
        {
            "venda": venda_atual,
            "modalidade": modalidade,
            "valor_final": valor_final,
        }
    )


def relatorio_vendas(vendas: list):
    print("\n" + "=" * 40)
    print("         RELATÓRIO DE VENDAS")
    print("=" * 40)

    if not vendas:
        print("Nenhuma venda registrada até o momento.")
        return

    faturamento_bruto = 0.0
    faturamento_liquido = 0.0

    for i, registro in enumerate(vendas, start=1):
        venda_obj = registro["venda"]
        modalidade = registro["modalidade"]
        valor_final = registro["valor_final"]

        print(f"\n--- Venda #{i} ---")
        print(venda_obj)
        print(f"Pagamento: {modalidade} | Valor Final: R$ {valor_final:.2f}")

        faturamento_bruto += venda_obj.calcular_valor_total()
        faturamento_liquido += valor_final

    print("\n" + "=" * 40)
    print(f"Total de vendas realizadas: {len(vendas)}")
    print(f"Faturamento Bruto (sem ajustes): R$ {faturamento_bruto:.2f}")
    print(f"Faturamento Final (com descontos/taxas): R$ {faturamento_liquido:.2f}")
    print("=" * 40)


def main():
    produtos = [
        Produto(descricao="Mouse sem fio", preco_unitario=100.00, estoque=20),
        Produto(descricao="Teclado Mecânico", preco_unitario=200.00, estoque=15),
    ]
    vendas = []

    while True:
        limpar_tela()
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_produto(produtos)
        elif opcao == "2":
            alterar_produto(produtos)
        elif opcao == "3":
            listar_produtos(produtos)
        elif opcao == "4":
            realizar_venda(produtos, vendas)
        elif opcao == "5":
            relatorio_vendas(vendas)
        elif opcao == "0":
            print("\nEncerrando o sistema de vendas. Até logo!")
            break
        else:
            print("\nOpção inválida! Tente novamente.")

        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    main()
