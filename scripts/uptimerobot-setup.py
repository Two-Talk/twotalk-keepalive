#!/usr/bin/env python3
"""Cria no UptimeRobot o monitor de um serviço e o aviso no Discord (API v3).

Uso: python3 -I scripts/uptimerobot-setup.py

A chave da API e a URL do webhook são pedidas no terminal, não aparecem na tela e
não são gravadas em lugar nenhum. Rodar de novo não duplica o que já existe.
"""
import getpass
import json
import sys
import urllib.error
import urllib.request

BASE = "https://api.uptimerobot.com/v3"
secrets = []


def hide(text):
    for s in secrets:
        text = text.replace(s, "***")
    return text


def call(key, method, path, body=None):
    req = urllib.request.Request(
        BASE + path,
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "twotalk-setup",
            "x-uptimerobot-client": "twotalk-setup",
            "x-uptimerobot-command": "setup",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.status, json.loads(res.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, hide(err.read().decode(errors="replace"))[:600]
    except urllib.error.URLError as err:
        return 0, hide(str(err.reason))


def items(data):
    if isinstance(data, list):
        return data
    return data.get("data") or data.get("items") or []


def main():
    url = input("Endereço de saúde do serviço (https://.../health): ").strip()
    if not url.startswith("https://"):
        sys.exit("Informe um endereço começando com https://")
    name = input("Nome do monitor: ").strip()
    if not name:
        sys.exit("Informe um nome para o monitor.")
    key =getpass.getpass("Chave da API do UptimeRobot (Main API key): ").strip()
    if not key:
        sys.exit("Sem chave, nada a fazer.")
    secrets.append(key)

    status, data = call(key, "GET", "/monitors?limit=200")
    if status != 200:
        sys.exit(f"Não consegui listar os monitores (HTTP {status}): {data}")
    existing = [m for m in items(data) if (m.get("url") or "").rstrip("/") == url.rstrip("/")]
    if existing:
        print(f"Já existe um monitor para esse endereço: {existing[0].get('friendlyName')}. Nada foi alterado.")
        return

    contact_id = None
    status, data = call(key, "GET", "/integrations?limit=200")
    if status != 200:
        print(f"Aviso: não consegui listar as integrações (HTTP {status}): {data}")
    else:
        discord = [i for i in items(data) if str(i.get("type", "")).lower() == "discord"]
        if discord:
            contact_id = discord[0].get("id")
            print(f"Usando a integração do Discord que já existe: {discord[0].get('friendlyName') or contact_id}")

    if contact_id is None:
        hook = getpass.getpass("URL do webhook do Discord (Enter para pular): ").strip()
        if hook:
            secrets.append(hook)
            status, data = call(key, "POST", "/integrations", {
                "type": "Discord",
                "data": {
                    "webhookURL": hook,
                    "customValue": "",
                    "friendlyName": "Discord status",
                    "enableNotificationsFor": "UpAndDown",
                },
            })
            if status in (200, 201):
                contact_id = data.get("id")
                print("Integração do Discord criada.")
            else:
                print(f"O aviso no Discord não foi criado (HTTP {status}): {data}")

    monitor = {
        "friendlyName": name,
        "type": "KEYWORD",
        "url": url,
        "interval": 300,
        "timeout": 30,
        "keywordType": "ALERT_NOT_EXISTS",
        "keywordCaseType": "CaseInsensitive",
        "keywordValue": "ok",
        # Sem isto a API usa HEAD, que não traz corpo e nunca acharia a palavra.
        "httpMethodType": "GET",
    }
    if contact_id is not None:
        monitor["assignedAlertContacts"] = [{"alertContactId": contact_id, "threshold": 0, "recurrence": 0}]

    status, data = call(key, "POST", "/monitors", monitor)
    if status not in (200, 201) and contact_id is not None:
        print(f"Falhou com o aviso ligado (HTTP {status}): {data}")
        monitor.pop("assignedAlertContacts")
        status, data = call(key, "POST", "/monitors", monitor)
        if status in (200, 201):
            print("Monitor criado SEM o aviso: ligue a integração a ele no painel.")
    if status not in (200, 201):
        sys.exit(f"O monitor não foi criado (HTTP {status}): {data}")
    print(f"Monitor criado: {name}, a cada 5 minutos, alertando quando 'ok' não aparecer.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nCancelado.")
