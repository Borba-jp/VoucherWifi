import random
import os
import tempfile
import qrcode
import csv
from Config import carregar_config
from routeros_api import RouterOsApiPool
from datetime import datetime
from fpdf import FPDF

#CONFIGURAÇÕES (EDITAR POR LOJA)
config = carregar_config()

MIKROTIK_IP = config["mk_ip"]
MIKROTIK_USER = config["mk_user"]
MIKROTIK_SENHA = config["mk_senha"]
SSID_WIFI = config["ssid_wifi"]
NUM_LOJA = config["num_loja"]
PERFIL = "VISITANTES"
NOME_LOJA = f"Pense Farma - Loja {NUM_LOJA}"
HOTSPOT_URL = f"http:/{MIKROTIK_IP}/login"


#GERAR CÓDIGO ALEATÓRIO (Acho que dá para Melhorar)
def gerar_codigo(tamanho=6):
    caracteres = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return ''.join(random.choice(caracteres) for _ in range(tamanho))

def gerar_voucher():
    codigo = gerar_codigo()

    #CONECTAR NO MIKROTIK
    connection = RouterOsApiPool(
        MIKROTIK_IP,
        username=MIKROTIK_USER,
        password=MIKROTIK_SENHA,
        plaintext_login=True
    )

    #CRIAR USUÁRIO
    api = connection.get_api()
    users = api.get_resource('/ip/hotspot/user')
    try:
        users.add(
            name = codigo,
            password = codigo,
            profile = PERFIL
        )
    except Exception as e:
        print("Erro na criação de usuários:", repr(e))
    connection.disconnect()
    
    #CRIAR LOGS
    os.makedirs("logs", exist_ok=True)
    arquivo_log = f"logs/vouchers_{datetime.now().strftime('%Y-%m-%d')}.csv"
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    with open(arquivo_log, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile, delimiter=';')
        if csvfile.tell() == 0:
            writer.writerow([
                "Data Hora",
                "Codigo",
                "Pefil"
            ])
        writer.writerow([
            data_hora,
            codigo,
            PERFIL,
        ])

    #PASTA TEMP
    temp_dir = tempfile.gettempdir()

    #GERAR QR CODE WIFI ()
    login_url = f"{HOTSPOT_URL}?username={codigo}&password={codigo}"
    qr = qrcode.make(login_url)
    arquivo_qr = os.path.join(temp_dir, f"wifi_qr{codigo}.png")
    qr.save(arquivo_qr)

    #GERAR CUPOM
    arquivo_pdf = os.path.join(temp_dir,f"voucher_{codigo}.pdf")

    pdf = FPDF(orientation="P",unit="mm",format=(80, 150))
    pdf.add_page() 

    #TITULO
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 8, NOME_LOJA, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Wi-Fi Visitantes", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    
    #DADOS
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 6, f"Rede: {SSID_WIFI}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Login: {codigo}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Senha: {codigo}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Validade: 30 minutos", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    
    #TEXTO QR
    pdf.cell(
        0,
        6,
        "Escaneie para conectar:",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT"
    )
    pdf.ln(2)

    #QR CENTRALIZADO
    largura_qr = 35
    x_qr = (80 - largura_qr) / 2
    pdf.image(
        arquivo_qr,
        x=x_qr,
        w=largura_qr
    )
    pdf.ln(40)
    pdf.set_font("Arial", "", 10)
    pdf.cell(
        0,
        6,
        "Obrigado pela preferencia!",
        align="C"
    )
    pdf.output(arquivo_pdf)

    return {
    "codigo": codigo,
    "arquivo_qr": arquivo_qr,
    "arquivo_pdf": arquivo_pdf
    }