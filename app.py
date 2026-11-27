"""
Painel didatico para apresentacao:
Sistema de Gerenciamento de Oficina Mecanica.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2

from setup_database import main as preparar_banco


DB = {
    "host": "localhost",
    "database": "oficina_db",
    "user": "postgres",
    "password": "root",
    "port": "5432",
    "client_encoding": "UTF8",
}


def conectar():
    return psycopg2.connect(**DB)


class OficinaApp:
    def __init__(self, root):
        self.root = root
        root.title("Oficina Mecanica - Painel Didatico")
        root.geometry("1180x720")
        root.minsize(980, 620)

        topo = tk.Frame(root, bg="#17324d", height=82)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        tk.Label(
            topo,
            text="OFICINA MECANICA",
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#17324d",
        ).pack(side="left", padx=20, pady=20)
        tk.Label(
            topo,
            text="",
            font=("Segoe UI", 10),
            fg="#dbe8f5",
            bg="#17324d",
        ).pack(side="right", padx=20)

        botoes = ttk.Frame(root)
        botoes.pack(fill="x", padx=14, pady=8)
        ttk.Button(botoes, text="Atualizar painel", command=self.atualizar).pack(
            side="left"
        )
        ttk.Button(
            botoes, text="Preparar banco", command=self.preparar_banco
        ).pack(side="left", padx=6)
        ttk.Button(
            botoes, text="Restaurar dados de exemplo", command=self.restaurar
        ).pack(side="left")

        self.status = tk.StringVar(value="Verificando conexao...")
        ttk.Label(
            botoes, textvariable=self.status, foreground="#246b3a"
        ).pack(side="right")

        abas = ttk.Notebook(root)
        abas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self.aba1 = ttk.Frame(abas)
        self.aba2 = ttk.Frame(abas)
        self.aba3 = ttk.Frame(abas)
        abas.add(self.aba1, text=" 1. Clientes ")
        abas.add(self.aba2, text=" 2. Veiculos ")
        abas.add(self.aba3, text=" 3. Ordem de Servico ")

        self.criar_clientes()
        self.criar_veiculos()
        self.criar_ordens()

        self.verificar_conexao()
        self.atualizar()

    def executar(self, consulta, valores=(), buscar=False):
        conn = conectar()
        try:
            cur = conn.cursor()
            cur.execute(consulta, valores)
            resultado = cur.fetchall() if buscar else None
            conn.commit()
            cur.close()
            return resultado
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def verificar_conexao(self):
        try:
            self.executar("SELECT 1")
            self.status.set("PostgreSQL conectado")
        except Exception as erro:
            self.status.set("PostgreSQL desconectado")
            messagebox.showerror(
                "Erro de conexao",
                "Nao foi possivel conectar ao banco.\n\n"
                "Use o botao Preparar banco ou confira usuario e senha.\n\n"
                + str(erro),
            )

    def preparar_banco(self):
        try:
            preparar_banco()
            self.status.set("Banco preparado")
            messagebox.showinfo(
                "Banco preparado",
                "Tabelas, dados de exemplo, Procedure, Function e Trigger "
                "foram carregados.",
            )
            self.atualizar()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))

    def restaurar(self):
        if not messagebox.askyesno(
            "Confirmar restauracao",
            "Esta acao apagará os dados atuais e restaurará os dados de exemplo.",
        ):
            return
        self.preparar_banco()

    def atualizar(self):
        self.listar_clientes()
        self.listar_veiculos()
        self.listar_servicos()
        self.listar_ordens()
        self.carregar_combobox()

    def criar_tabela(self, pai, colunas, larguras, altura=None):
        tabela = ttk.Treeview(pai, columns=tuple(colunas), show="headings")
        if altura is not None:
            tabela.configure(height=altura)
        for nome, largura in zip(colunas, larguras):
            tabela.heading(nome, text=nome.upper())
            tabela.column(nome, width=largura)
        tabela.pack(fill="both", expand=True)
        return tabela

    def criar_clientes(self):
        dica = tk.Label(
            self.aba1,
            text="Bem-vindo! Cadastre clientes, edite, exclua e pesquise. ",
            bg="#eaf2fb",
            fg="#17324d",
            font=("Segoe UI", 11, "bold"),
            pady=8,
        )
        dica.pack(fill="x", padx=10, pady=(10, 6))

        form = ttk.LabelFrame(self.aba1, text="Dados do cliente", padding=12)
        form.pack(fill="x", padx=10)
        self.nome = tk.StringVar()
        self.telefone = tk.StringVar()
        self.email = tk.StringVar()
        campos = (
            ("Nome", self.nome, 28),
            ("Telefone", self.telefone, 18),
            ("E-mail", self.email, 28),
        )
        for i, (rotulo, var, largura) in enumerate(campos):
            ttk.Label(form, text=rotulo).grid(
                row=0, column=i * 2, sticky="w", padx=(4, 2)
            )
            ttk.Entry(form, textvariable=var, width=largura).grid(
                row=1, column=i * 2, padx=(4, 12), pady=5
            )

        ttk.Button(
            form, text="Cadastrar ", command=self.cadastrar_cliente
        ).grid(row=1, column=6, padx=4)
        ttk.Button(
            form, text="Salvar alteração ",
            command=self.editar_cliente,
        ).grid(row=1, column=7, padx=4)
        ttk.Button(
            form, text="Limpar", command=self.limpar_cliente
        ).grid(row=1, column=8, padx=4)

        lista = ttk.LabelFrame(self.aba1, text="Lista de clientes", padding=10)
        lista.pack(fill="both", expand=True, padx=10, pady=10)
        barra = ttk.Frame(lista)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(barra, text="Pesquisar :").pack(side="left")
        self.pesquisa = tk.StringVar()
        ttk.Entry(barra, textvariable=self.pesquisa, width=30).pack(
            side="left", padx=6
        )
        ttk.Button(barra, text="Buscar", command=self.listar_clientes).pack(
            side="left"
        )
        ttk.Button(
            barra, text="Excluir selecionado (DELETE)",
            command=self.excluir_cliente,
        ).pack(side="right")

        frame_tabela = ttk.Frame(lista)
        frame_tabela.pack(fill="both", expand=True)
        self.tabela_clientes = self.criar_tabela(
            frame_tabela,
            ("id", "nome", "telefone", "email"),
            (60, 260, 170, 260),
        )
        self.tabela_clientes.bind(
            "<<TreeviewSelect>>", self.selecionar_cliente
        )

    def criar_veiculos(self):
        dica = tk.Label(
            self.aba2,
            text="Cada veículo pertence a um cliente. "
                 "Esta relação usa uma chave estrangeira.",
            bg="#edf7ee",
            fg="#246b3a",
            font=("Segoe UI", 11, "bold"),
            pady=8,
        )
        dica.pack(fill="x", padx=10, pady=(10, 6))

        form = ttk.LabelFrame(self.aba2, text="Cadastrar veículo", padding=12)
        form.pack(fill="x", padx=10)
        self.veiculo_cliente = tk.StringVar()
        self.veiculo_marca = tk.StringVar()
        self.veiculo_modelo = tk.StringVar()
        self.veiculo_placa = tk.StringVar()
        ttk.Label(form, text="Cliente").grid(row=0, column=0, sticky="w")
        self.combo_cliente = ttk.Combobox(
            form, textvariable=self.veiculo_cliente, width=28, state="readonly"
        )
        self.combo_cliente.grid(row=1, column=0, padx=(0, 10), pady=5)
        for coluna, (rotulo, var, largura) in enumerate(
            (
                ("Marca", self.veiculo_marca, 16),
                ("Modelo", self.veiculo_modelo, 16),
                ("Placa", self.veiculo_placa, 12),
            ),
            start=1,
        ):
            ttk.Label(form, text=rotulo).grid(
                row=0, column=coluna, sticky="w"
            )
            ttk.Entry(form, textvariable=var, width=largura).grid(
                row=1, column=coluna, padx=(0, 10), pady=5
            )
        ttk.Button(
            form, text="Cadastrar veículo", command=self.cadastrar_veiculo
        ).grid(row=1, column=4, padx=5)

        lista = ttk.LabelFrame(self.aba2, text="Veículos cadastrados", padding=10)
        lista.pack(fill="both", expand=True, padx=10, pady=10)
        botoes = ttk.Frame(lista)
        botoes.pack(fill="x", pady=(0, 8))
        ttk.Button(
            botoes, text="Excluir veículo selecionado",
            command=self.excluir_veiculo,
        ).pack(side="right")
        frame_tabela = ttk.Frame(lista)
        frame_tabela.pack(fill="both", expand=True)
        self.tabela_veiculos = self.criar_tabela(
            frame_tabela,
            ("id", "cliente", "marca", "modelo", "placa"),
            (60, 250, 160, 180, 110),
        )

    def criar_ordens(self):
        topo = ttk.Frame(self.aba3)
        topo.pack(fill="x", padx=10, pady=10)

        nova = ttk.LabelFrame(topo, text="Abrir ordem (Procedure)", padding=12)
        nova.pack(side="left", fill="both", expand=True)
        self.os_veiculo = tk.StringVar()
        self.os_servico = tk.StringVar()
        self.os_problema = tk.StringVar()
        self.os_quantidade = tk.StringVar(value="1")

        ttk.Label(nova, text="Veículo").grid(row=0, column=0, sticky="w")
        self.combo_veiculo = ttk.Combobox(
            nova, textvariable=self.os_veiculo, width=34, state="readonly"
        )
        self.combo_veiculo.grid(row=1, column=0, padx=(0, 10), pady=5)

        ttk.Label(nova, text="Problema").grid(row=0, column=1, sticky="w")
        ttk.Entry(nova, textvariable=self.os_problema, width=34).grid(
            row=1, column=1, padx=(0, 10), pady=5
        )

        ttk.Label(nova, text="Serviço").grid(row=0, column=2, sticky="w")
        self.combo_servico = ttk.Combobox(
            nova, textvariable=self.os_servico, width=28, state="readonly"
        )
        self.combo_servico.grid(row=1, column=2, padx=(0, 10), pady=5)

        ttk.Label(nova, text="Quantidade").grid(row=0, column=3, sticky="w")
        ttk.Entry(nova, textvariable=self.os_quantidade, width=10).grid(
            row=1, column=3, padx=(0, 10), pady=5
        )
        ttk.Button(nova, text="Chamar", command=self.abrir_os).grid(
            row=1, column=4, padx=5
        )

        explicacao = ttk.LabelFrame(
            topo,
            text="O que acontece?",
            padding=12,
        )
        explicacao.pack(side="right", fill="y", padx=(10, 0))
        ttk.Label(
            explicacao,
            text="1. Procura o veículo e o serviço\n"
                 "2. Insere a ordem\n"
                 "3. Insere o item\n"
                 "4. Function calcula o total\n"
                 "5. COMMIT confirma ou ROLLBACK desfaz",
            justify="left",
        ).pack()

        meio = ttk.LabelFrame(
            self.aba3, text="Ordens de serviço", padding=10
        )
        meio.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        frame = ttk.Frame(meio)
        frame.pack(fill="both", expand=True)
        self.tabela_ordens = self.criar_tabela(
            frame,
            ("id", "veiculo", "problema", "status", "total"),
            (55, 230, 290, 110, 110),
        )
        botoes = ttk.Frame(meio)
        botoes.pack(fill="x", pady=(8, 0))
        ttk.Button(
            botoes, text="Calcular total",
            command=self.consultar_total,
        ).pack(side="left")
        ttk.Button(
            botoes, text="Finalizar ",
            command=self.finalizar_os,
        ).pack(side="left", padx=6)
        ttk.Button(
            botoes, text="Ver histórico",
            command=self.ver_historico,
        ).pack(side="left")

    def listar_clientes(self):
        texto = self.pesquisa.get().strip()
        if texto:
            dados = self.executar(
                """SELECT id, nome, telefone, COALESCE(email, '')
                   FROM clientes
                   WHERE nome ILIKE %s OR telefone ILIKE %s OR email ILIKE %s
                   ORDER BY id""",
                (f"%{texto}%", f"%{texto}%", f"%{texto}%"),
                True,
            )
        else:
            dados = self.executar(
                "SELECT id, nome, telefone, COALESCE(email, '') "
                "FROM clientes ORDER BY id",
                buscar=True,
            )
        self.tabela_clientes.delete(*self.tabela_clientes.get_children())
        for linha in dados:
            self.tabela_clientes.insert("", "end", values=linha)
        self.status.set(f"{len(dados)} cliente(s) encontrado(s)")

    def limpar_cliente(self):
        self.nome.set("")
        self.telefone.set("")
        self.email.set("")
        self.tabela_clientes.selection_remove(
            self.tabela_clientes.selection()
        )

    def selecionar_cliente(self, event=None):
        selecionado = self.tabela_clientes.selection()
        if not selecionado:
            return
        _, nome, telefone, email = self.tabela_clientes.item(
            selecionado[0], "values"
        )
        self.nome.set(nome)
        self.telefone.set(telefone)
        self.email.set(email)

    def cadastrar_cliente(self):
        nome = self.nome.get().strip()
        telefone = self.telefone.get().strip()
        email = self.email.get().strip()
        if not nome or not telefone:
            messagebox.showwarning("Atenção", "Preencha nome e telefone.")
            return
        try:
            self.executar(
                "INSERT INTO clientes (nome, telefone, email) "
                "VALUES (%s, %s, %s)",
                (nome, telefone, email or None),
            )
            messagebox.showinfo("Sucesso", "Cliente cadastrado com INSERT.")
            self.limpar_cliente()
            self.atualizar()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))

    def editar_cliente(self):
        selecionado = self.tabela_clientes.selection()
        if not selecionado:
            messagebox.showwarning("Atenção", "Selecione um cliente.")
            return
        cliente_id = self.tabela_clientes.item(selecionado[0], "values")[0]
        if not self.nome.get().strip() or not self.telefone.get().strip():
            messagebox.showwarning("Atenção", "Preencha nome e telefone.")
            return
        try:
            self.executar(
                "UPDATE clientes SET nome=%s, telefone=%s, email=%s WHERE id=%s",
                (
                    self.nome.get().strip(),
                    self.telefone.get().strip(),
                    self.email.get().strip() or None,
                    cliente_id,
                ),
            )
            messagebox.showinfo("Sucesso", "Cliente alterado com UPDATE.")
            self.limpar_cliente()
            self.atualizar()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))

    def excluir_cliente(self):
        selecionado = self.tabela_clientes.selection()
        if not selecionado:
            messagebox.showwarning("Atenção", "Selecione um cliente.")
            return
        cliente_id = self.tabela_clientes.item(selecionado[0], "values")[0]
        nome = self.tabela_clientes.item(selecionado[0], "values")[1]
        if not messagebox.askyesno(
            "Confirmar DELETE", f"Deseja excluir o cliente {nome}?"
        ):
            return
        try:
            self.executar("DELETE FROM clientes WHERE id=%s", (cliente_id,))
            messagebox.showinfo("Sucesso", "Cliente excluído com DELETE.")
            self.atualizar()
        except Exception as erro:
            messagebox.showerror(
                "Não foi possível excluir",
                "Um cliente só pode ser excluído se não tiver veículos.\n\n"
                + str(erro),
            )

    def listar_veiculos(self):
        dados = self.executar(
            """SELECT v.id, c.nome, v.marca, v.modelo, v.placa
               FROM veiculos v
               JOIN clientes c ON c.id = v.cliente_id
               ORDER BY v.id""",
            buscar=True,
        )
        self.tabela_veiculos.delete(*self.tabela_veiculos.get_children())
        for linha in dados:
            self.tabela_veiculos.insert("", "end", values=linha)

    def cadastrar_veiculo(self):
        cliente_texto = self.veiculo_cliente.get()
        marca = self.veiculo_marca.get().strip()
        modelo = self.veiculo_modelo.get().strip()
        placa = self.veiculo_placa.get().strip().upper()
        if not cliente_texto or not marca or not modelo or not placa:
            messagebox.showwarning(
                "Atenção", "Selecione o cliente e preencha todos os dados."
            )
            return
        try:
            cliente_id = int(cliente_texto.split(" - ", 1)[0])
            self.executar(
                "INSERT INTO veiculos "
                "(cliente_id, marca, modelo, placa) VALUES (%s, %s, %s, %s)",
                (cliente_id, marca, modelo, placa),
            )
            messagebox.showinfo("Sucesso", "Veículo cadastrado.")
            self.veiculo_marca.set("")
            self.veiculo_modelo.set("")
            self.veiculo_placa.set("")
            self.atualizar()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))

    def excluir_veiculo(self):
        selecionado = self.tabela_veiculos.selection()
        if not selecionado:
            messagebox.showwarning("Atenção", "Selecione um veículo.")
            return
        veiculo_id = self.tabela_veiculos.item(selecionado[0], "values")[0]
        if not messagebox.askyesno(
            "Confirmar DELETE", "Deseja excluir o veículo selecionado?"
        ):
            return
        try:
            self.executar("DELETE FROM veiculos WHERE id=%s", (veiculo_id,))
            messagebox.showinfo("Sucesso", "Veículo excluído.")
            self.atualizar()
        except Exception as erro:
            messagebox.showerror(
                "Não foi possível excluir",
                "Um veículo só pode ser excluído se não tiver ordens.\n\n"
                + str(erro),
            )

    def listar_servicos(self):
        dados = self.executar(
            "SELECT id, descricao, preco FROM servicos ORDER BY id",
            buscar=True,
        )
        itens = [
            f"{item_id} - {descricao} - R$ {preco:.2f}"
            for item_id, descricao, preco in dados
        ]
        self.servicos_mapa = {texto: item_id for texto, item_id in zip(
            itens,
            [linha[0] for linha in dados],
        )}
        self.combo_servico["values"] = itens
        if itens and not self.os_servico.get():
            self.combo_servico.current(0)

    def listar_ordens(self):
        dados = self.executar(
            """SELECT o.id,
                      v.marca || ' ' || v.modelo || ' - ' || v.placa,
                      o.descricao_problema,
                      o.status,
                      o.total
               FROM ordens_servico o
               JOIN veiculos v ON v.id = o.veiculo_id
               ORDER BY o.id""",
            buscar=True,
        )
        self.tabela_ordens.delete(*self.tabela_ordens.get_children())
        for ordem_id, veiculo, problema, status, total in dados:
            self.tabela_ordens.insert(
                "", "end",
                values=(ordem_id, veiculo, problema, status, f"R$ {total:.2f}")
            )

    def carregar_combobox(self):
        clientes = self.executar(
            "SELECT id, nome FROM clientes ORDER BY id",
            buscar=True,
        )
        veiculos = self.executar(
            """SELECT v.id, c.nome, v.marca, v.modelo, v.placa
               FROM veiculos v
               JOIN clientes c ON c.id = v.cliente_id
               ORDER BY v.id""",
            buscar=True,
        )
        clientes_texto = [f"{item_id} - {nome}" for item_id, nome in clientes]
        veiculos_texto = [
            f"{item_id} - {cliente} - {marca} {modelo} - {placa}"
            for item_id, cliente, marca, modelo, placa in veiculos
        ]
        self.combo_cliente["values"] = clientes_texto
        self.combo_veiculo["values"] = veiculos_texto

    def abrir_os(self):
        veiculo_texto = self.os_veiculo.get()
        servico_texto = self.os_servico.get()
        problema = self.os_problema.get().strip()
        try:
            quantidade = int(self.os_quantidade.get())
        except ValueError:
            quantidade = 0

        if not veiculo_texto or not servico_texto or not problema:
            messagebox.showwarning(
                "Atenção",
                "Selecione o veículo e o serviço e descreva o problema.",
            )
            return
        if quantidade < 1:
            messagebox.showwarning(
                "Atenção", "A quantidade deve ser maior que zero."
            )
            return

        try:
            veiculo_id = int(veiculo_texto.split(" - ", 1)[0])
            servico_id = self.servicos_mapa[servico_texto]
        except (KeyError, ValueError):
            messagebox.showwarning("Atenção", "Seleção inválida.")
            return

        conn = None
        try:
            conn = conectar()
            cur = conn.cursor()
            cur.execute(
                "CALL sp_criar_os(%s, %s, %s, %s, NULL)",
                (veiculo_id, problema, servico_id, quantidade),
            )
            ordem_id = cur.fetchone()[0]
            conn.commit()
            messagebox.showinfo(
                "COMMIT realizado",
                f"A Procedure criou a ordem #{ordem_id}.\n"
                "Os dados foram confirmados no banco.",
            )
            self.os_problema.set("")
            self.os_quantidade.set("1")
            self.atualizar()
        except Exception as erro:
            if conn:
                conn.rollback()
            messagebox.showerror(
                "ROLLBACK realizado",
                "Houve um erro e a transação foi desfeita.\n\n" + str(erro),
            )
        finally:
            if conn:
                conn.close()

    def finalizar_os(self):
        selecionado = self.tabela_ordens.selection()
        if not selecionado:
            messagebox.showwarning(
                "Atenção", "Selecione uma ordem na lista."
            )
            return
        ordem_id = self.tabela_ordens.item(selecionado[0], "values")[0]
        conn = None
        try:
            conn = conectar()
            cur = conn.cursor()
            cur.execute("CALL sp_finalizar_os(%s)", (ordem_id,))
            conn.commit()
            messagebox.showinfo(
                "Procedure + Trigger",
                f"A ordem #{ordem_id} foi finalizada.\n"
                "O Trigger registrou a mudança no histórico.",
            )
            self.atualizar()
        except Exception as erro:
            if conn:
                conn.rollback()
            messagebox.showerror(
                "ROLLBACK realizado",
                "A finalização não foi concluída.\n\n" + str(erro),
            )
        finally:
            if conn:
                conn.close()

    def consultar_total(self):
        selecionado = self.tabela_ordens.selection()
        if not selecionado:
            messagebox.showwarning(
                "Atenção", "Selecione uma ordem na lista."
            )
            return
        ordem_id = self.tabela_ordens.item(selecionado[0], "values")[0]
        dados = self.executar(
            "SELECT fn_total_os(%s)",
            (ordem_id,),
            buscar=True,
        )
        total = dados[0][0]
        messagebox.showinfo(
            "Function PostgreSQL",
            f"SELECT fn_total_os({ordem_id})\n\n"
            f"Resultado: R$ {total:.2f}",
        )

    def ver_historico(self):
        selecionado = self.tabela_ordens.selection()
        if not selecionado:
            messagebox.showwarning(
                "Atenção", "Selecione uma ordem na lista."
            )
            return
        ordem_id = self.tabela_ordens.item(selecionado[0], "values")[0]
        dados = self.executar(
            """SELECT COALESCE(status_anterior, 'CRIADA'),
                      status_novo,
                      TO_CHAR(alterado_em, 'DD/MM/YYYY HH24:MI')
               FROM historico_os
               WHERE ordem_id = %s
               ORDER BY alterado_em""",
            (ordem_id,),
            buscar=True,
        )
        if not dados:
            messagebox.showinfo(
                "Trigger",
                "Não há mudança registrada. Finalize esta ordem para "
                "ativar o trigger.",
            )
            return
        texto = "\n".join(
            f"{anterior} -> {novo} em {data}"
            for anterior, novo, data in dados
        )
        messagebox.showinfo(
            "Registro criado pelo Trigger",
            f"Ordem #{ordem_id}\n\n{texto}",
        )


if __name__ == "__main__":
    janela = tk.Tk()
    OficinaApp(janela)
    janela.mainloop()
