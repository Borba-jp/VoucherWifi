import tkinter as tk
import os
import win32print
import win32api
import tempfile
import glob
from tkinter import simpledialog
from tkinter import messagebox
from tkinter import Toplevel
from voucher import gerar_voucher
from Config import carregar_config, salvar_config
codigo_atual = ""
pdf_atual = ""
SENHA_MK = "config_mk"

def limpar_temp():
    temp_dir = tempfile.gettempdir()
    arquivos = (
        glob.glob(os.path.join(temp_dir, "voucher_*.pdf")) +
        glob.glob(os.path.join(temp_dir, "wifi_qr*.png"))
    )

    for arquivo in arquivos:
        try:
            os.remove(arquivo)
        except Exception as e:
            print(f"Não foi possível remover {arquivo}: {e}")

def carregar_voucher():
    global codigo_atual
    global pdf_atual

    try:
        resultado = gerar_voucher()

        codigo_atual = resultado["codigo"]
        pdf_atual = resultado["arquivo_pdf"]

        texto_credenciais.config(text=f"Login: {codigo_atual}\nSenha: {codigo_atual}")
    except Exception as e:
        messagebox.showerror("Erro",f"Falha ao gerar voucher:\n\n{e}")

#Botão1
def imprimir_voucher():
    global pdf_atual

    try:
        if not pdf_atual:
            messagebox.showwarning(
                "Aviso",
                "Nenhum voucher foi gerado."
            )
            return
        win32api.ShellExecute(
            0,
            "print",
            pdf_atual,
            f'/d:"{win32print.GetDefaultPrinter()}"',
            ".",
            0
        )
        messagebox.showinfo(
            "Sucesso",
            "Voucher enviado para impressão."
        )

    except Exception as e:
        messagebox.showerror(
            "Erro",
            f"Falha ao imprimir:\n\n{e}"
        )
    print("PDF enviado para impressão")

#Botão02
def novo_voucher():
    resposta = messagebox.askyesno(
        "Confirmar",
        "Deseja gerar um novo voucher?"
    )
    if resposta:
        carregar_voucher()

#Botão3
def configuracao():
    senha = simpledialog.askstring(
    "Acesso",
    "Senha do administrador:",
    show="*"
    )
    if senha is None:
        return
    if senha != SENHA_MK:
        messagebox.showerror(
            "Senha incorreta"
        )
        return

    janela_config = Toplevel(janela)

    janela_config.title("Configurações")
    janela_config.geometry("250x300")

    config = carregar_config()

    tk.Label(janela_config, text="IP Mikrotik").pack(pady=(10, 2))

    entry_ip = tk.Entry(janela_config, width=30)
    entry_ip.pack(pady=(0, 10))
    entry_ip.insert(0, config["mk_ip"])

    tk.Label(janela_config, text="Usuário").pack(pady=(0, 2))

    entry_user = tk.Entry(janela_config, width=30)
    entry_user.pack(pady=(0, 10))
    entry_user.insert(0, config["mk_user"])

    tk.Label(janela_config, text="Senha").pack(pady=(0, 2))

    entry_senha = tk.Entry(janela_config, width=30, show="*")
    entry_senha.pack(pady=(0, 10))
    entry_senha.insert(0, config["mk_senha"])

    tk.Label(janela_config, text="Número da Loja").pack(pady=(0, 2))

    entry_loja = tk.Entry(janela_config, width=30)
    entry_loja.pack(pady=(0, 10))
    entry_loja.insert(0, config["num_loja"])
    
    def salvar():
        novos_dados = {"mk_ip": entry_ip.get(),
            "mk_user": entry_user.get(),
            "mk_senha": entry_senha.get(),
            "num_loja": entry_loja.get(),
            "ssid_wifi": config["ssid_wifi"],
        }

        salvar_config(novos_dados)

        messagebox.showinfo("Sucesso",
            "Configurações salvas."
        )
        janela_config.destroy()

    frame_botoes = tk.Frame(janela_config)
    frame_botoes.pack(pady=20)

    tk.Button(
        frame_botoes,
        text="Salvar",
        width=10,
        command=salvar
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="Cancelar",
        width=10,
        command=janela_config.destroy
    ).pack(side="left", padx=5)


#Botão4
def sair():
    limpar_temp()
    janela.destroy()


janela = tk.Tk()
janela.title("Voucher Wi-Fi")
janela.geometry("420x450")
janela.resizable(False, False)

titulo = tk.Label(
    janela,
    text="Voucher Wi-Fi",
    font=("Arial", 18, "bold")
)
titulo.pack(pady=10)

texto_credenciais = tk.Label(
    janela,
    text="Gerando voucher...",
    font=("Arial", 16)
)
texto_credenciais.pack(pady=20)

#BOTÃO IMPRIMIR
btn_imprimir = tk.Button(
    janela,
    text="Imprimir Voucher",
    command=imprimir_voucher,
    font=("Arial", 12),
    bg="#4CAF50",
    fg="white",
    width=20,
    height=2
)
btn_imprimir.pack(pady=5)

#BOTÃO NOVO
btn_novo = tk.Button(
    janela,
    text="Gerar Novo Voucher",
    command=novo_voucher,
    font=("Arial", 12),
    bg="#2196F3",
    fg="white",
    width=20,
    height=2
)
btn_novo.pack(pady=5)

#BOTÃO CONFIG
btn_config = tk.Button(
    janela,
    text="Configurações",
    command=configuracao,
    font=("Arial", 12),
    bg="#FF9800",
    fg="white",
    width=20,
    height=2
)
btn_config.pack(pady=5)

# BOTÃO SAIR
btn_sair = tk.Button(
    janela,
    text="Sair",
    command=sair,
    font=("Arial", 12),
    bg="#F44336",
    fg="white",
    width=20,
    height=2
)
btn_sair.pack(pady=5)

#GERAR AO ABRIR
carregar_voucher()

janela.mainloop()