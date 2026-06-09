import json

ARQUIVO_CONFIG = "config.json"
def carregar_config():
    with open(ARQUIVO_CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)


def salvar_config(dados):
    with open(ARQUIVO_CONFIG, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4)