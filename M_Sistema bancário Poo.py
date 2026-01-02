from abc import ABC, abstractmethod
from datetime import datetime

# ---------------------------
# Classe Histórico
# ---------------------------
class Historico:
    def __init__(self):
        self._transacoes = []  # lista de dicionários {tipo, valor, data}

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar(self, tipo: str, valor: float):
        data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self._transacoes.append({
            "tipo": tipo,
            "valor": float(valor),
            "data": data
        })

    def mostrar(self):
        print("\n--- Histórico de Transações ---")
        if not self._transacoes:
            print("Nenhuma transação registrada.")
            return
        for t in self._transacoes:
            print(f"{t['data']} - {t['tipo']} de R$ {t['valor']:.2f}")


# ---------------------------
# Interface de Transação
# ---------------------------
class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass


# ---------------------------
# Classe Depósito
# ---------------------------
class Deposito(Transacao):
    def __init__(self, valor: float):
        self.valor = float(valor)

    def registrar(self, conta):
        if self.valor <= 0:
            conta.historico.adicionar("Depósito inválido", self.valor)
            return
        conta.saldo += self.valor
        conta.historico.adicionar("Depósito", self.valor)


# ---------------------------
# Classe Saque (SAC)
# ---------------------------
class Saque(Transacao):
    def __init__(self, valor: float):
        self.valor = float(valor)

    def registrar(self, conta):
        if self.valor <= 0:
            conta.historico.adicionar("Saque inválido", self.valor)
            return
        if conta.saldo >= self.valor:
            conta.saldo -= self.valor
            conta.historico.adicionar("Saque", self.valor)
        else:
            conta.historico.adicionar("Saque negado (saldo insuficiente)", self.valor)


# ---------------------------
# Classe Conta
# ---------------------------
class Conta:
    def __init__(self, numero: str, cliente):
        self.numero = numero
        self.cliente = cliente
        self.saldo = 0.0
        self.historico = Historico()

    def realizar_transacao(self, transacao: Transacao):
        transacao.registrar(self)


# ---------------------------
# Classe Conta Corrente
# ---------------------------
class ContaCorrente(Conta):
    def __init__(self, numero: str, cliente, limite: float = 500.0):
        super().__init__(numero, cliente)
        self.limite = float(limite)

    def realizar_transacao(self, transacao: Transacao):
        if isinstance(transacao, Saque):
            if transacao.valor > self.saldo + self.limite:
                self.historico.adicionar("Saque negado (acima do limite)", transacao.valor)
                return
        super().realizar_transacao(transacao)


# ---------------------------
# Classe Cliente
# ---------------------------
class Cliente:
    def __init__(self, nome: str, endereco: str):
        self.nome = nome
        self.endereco = endereco
        self.contas = []

    def adicionar_conta(self, conta: Conta):
        self.contas.append(conta)


# ---------------------------
# Classe Pessoa Física
# ---------------------------
class PessoaFisica(Cliente):
    def __init__(self, nome: str, endereco: str, cpf: str, data_nascimento: str):
        super().__init__(nome, endereco)
        self.cpf = cpf
        self.data_nascimento = data_nascimento


# ---------------------------
# Menu interativo
# ---------------------------
clientes = []

def encontrar_cliente_por_cpf(cpf: str):
    return next((c for c in clientes if isinstance(c, PessoaFisica) and c.cpf == cpf), None)

def selecionar_conta(cliente: PessoaFisica):
    if not cliente.contas:
        print("Cliente não possui contas.")
        return None
    print("Contas disponíveis:")
    for i, conta in enumerate(cliente.contas, start=1):
        print(f"{i} - Conta {conta.numero} (Saldo: R$ {conta.saldo:.2f})")
    try:
        idx = int(input("Escolha o número da conta: ").strip()) - 1
        if 0 <= idx < len(cliente.contas):
            return cliente.contas[idx]
        print("Conta inválida.")
        return None
    except ValueError:
        print("Entrada inválida.")
        return None

def criar_cliente():
    print("\n--- Criar cliente (Pessoa Física) ---")
    nome = input("Nome: ").strip()
    endereco = input("Endereço: ").strip()
    cpf = input("CPF: ").strip()
    nascimento = input("Data de nascimento (DD/MM/AAAA): ").strip()

    if encontrar_cliente_por_cpf(cpf):
        print("Já existe cliente com este CPF.")
        return

    cliente = PessoaFisica(nome, endereco, cpf, nascimento)
    clientes.append(cliente)
    print("Cliente criado com sucesso!")

def abrir_conta():
    print("\n--- Abrir conta corrente ---")
    cpf = input("CPF do cliente: ").strip()
    cliente = encontrar_cliente_por_cpf(cpf)
    if not cliente:
        print("Cliente não encontrado.")
        return

    numero = input("Número da conta: ").strip()
    if any(conta.numero == numero for conta in cliente.contas):
        print("Cliente já possui conta com este número.")
        return

    try:
        limite = float(input("Limite (cheque especial) [padrão 500]: ").strip() or "500")
    except ValueError:
        print("Limite inválido. Usando 500.")
        limite = 500.0

    conta = ContaCorrente(numero, cliente, limite=limite)
    cliente.adicionar_conta(conta)
    print(f"Conta {numero} criada com sucesso!")

def realizar_deposito():
    print("\n--- Depósito ---")
    cpf = input("CPF do cliente: ").strip()
    cliente = encontrar_cliente_por_cpf(cpf)
    if not cliente:
        print("Cliente não encontrado.")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    try:
        valor = float(input("Valor do depósito: ").strip())
    except ValueError:
        print("Valor inválido.")
        return

    conta.realizar_transacao(Deposito(valor))
    print("Depósito processado.")
    print(f"Saldo atual: R$ {conta.saldo:.2f}")

def realizar_saque():
    print("\n--- Saque ---")
    cpf = input("CPF do cliente: ").strip()
    cliente = encontrar_cliente_por_cpf(cpf)
    if not cliente:
        print("Cliente não encontrado.")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    try:
        valor = float(input("Valor do saque: ").strip())
    except ValueError:
        print("Valor inválido.")
        return

    conta.realizar_transacao(Saque(valor))
    print("Saque processado.")
    print(f"Saldo atual: R$ {conta.saldo:.2f}")

def mostrar_historico():
    print("\n--- Histórico ---")
    cpf = input("CPF do cliente: ").strip()
    cliente = encontrar_cliente_por_cpf(cpf)
    if not cliente:
        print("Cliente não encontrado.")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    conta.historico.mostrar()

def listar_clientes_e_contas():
    print("\n=== Clientes e contas ===")
    if not clientes:
        print("Nenhum cliente cadastrado.")
        return
    for c in clientes:
        print(f"- {c.nome} (CPF: {c.cpf})")
        if c.contas:
            for conta in c.contas:
                limite = getattr(conta, 'limite', 0.0)
                print(f"  • Conta {conta.numero} | Saldo: R$ {conta.saldo:.2f} | Limite: R$ {limite:.2f}")
        else:
            print("  • Sem contas")

def menu():
    while True:
        print("\n=== Sistema Bancário ===")
        print("1 - Criar cliente (Pessoa Física)")
        print("2 - Abrir conta corrente")
        print("3 - Depósito")
        print("4 - Saque")
        print("5 - Histórico de conta")
        print("6 - Listar clientes e contas")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()
        if opcao == "1":
            criar_cliente()
        elif opcao == "2":
            abrir_conta()
        elif opcao == "3":
            realizar_deposito()
        elif opcao == "4":
            realizar_saque()
        elif opcao == "5":
            mostrar_historico()
        elif opcao == "6":
            listar_clientes_e_contas()
        elif opcao == "0":
            print("Encerrando o sistema. Até logo!")
            break
        else:
            print("Opção inválida.")
if __name__ == "__main__":
    menu()

