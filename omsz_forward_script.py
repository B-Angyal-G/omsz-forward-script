#!/usr/bin/env python3
import os
from pathlib import Path
from exchangelib import Credentials, Account, Configuration, DELEGATE, Message, Mailbox


# --- JELSZÓ BEOLVASÁSA A .env FÁJLBÓL ---
def load_password():
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        raise FileNotFoundError(f"Hiányzik a jelszófájl: {env_path}")
    
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("OMSZ_PASS="):
            return line.split("=", 1)[1].strip()
    
    raise ValueError("Nem található OMSZ_PASS bejegyzés a .env fájlban.")


# --- BEÁLLÍTÁSOK ---
EXCHANGE_SERVER = "mail.mentok.hu"
OMSZ_EMAIL = "angyal.gabor@mentok.hu"
OMSZ_USER = "angyal.gabor@mentok.hu"
OMSZ_PASS = load_password()
TARGET_GMAIL = "banovics.gabor@gmail.com"
# -------------------


def forward_unread():
    print("1. Csatlakozás az Exchange szerverhez (HTTPS/443)...")
    credentials = Credentials(username=OMSZ_USER, password=OMSZ_PASS)
    config = Configuration(server=EXCHANGE_SERVER, credentials=credentials)
    account = Account(
        primary_smtp_address=OMSZ_EMAIL,
        config=config,
        autodiscover=False,
        access_type=DELEGATE
    )
    print("   Sikeres csatlakozás!")

    # Csak az olvasatlan levelek lekérése a Beérkező mappából
    unread_emails = account.inbox.filter(is_read=False)
    count = unread_emails.count()
    print(f"2. Olvasatlan levelek száma: {count} db")

    for item in unread_emails:
        print(f"   Továbbítás: {item.subject}")

        # Feladó nevének és címének kinyerése
        sender_info = f"{item.sender.name} <{item.sender.email_address}>" if item.sender else "Ismeretlen"

        # Továbbító levél összeállítása és elküldése a saját OMSZ fiókodból
        fwd_body = (
            f"--- Továbbított üzenet ---\n"
            f"Eredeti feladó: {sender_info}\n"
            f"Időpont: {item.datetime_received}\n\n"
            f"{item.text_body or ''}"
        )

        msg = Message(
            account=account,
            subject=f"Fwd: {item.subject or '(Nincs tárgy)'}",
            body=fwd_body,
            to_recipients=[Mailbox(email_address=TARGET_GMAIL)]
        )
        msg.send()

        # Megjelölés olvasottként, hogy a következő futáskor ne küldje el újra
        item.is_read = True
        item.save(update_fields=['is_read'])

    print("Kész!")

if __name__ == "__main__":
    forward_unread()
