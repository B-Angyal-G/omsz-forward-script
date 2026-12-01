# Automatizálás beállítása

## 1. Venv környezet beállítása
python3 -m venv venv
./venv/bin/pip install -r requirements.txt



## 2. Jelszó beállítása (.env fájl)
echo 'OMSZ_PASS=IDE_IRD_A_JELSZAVAT' > .env
chmod 600 .env
chmod 700 omsz_forward_script.py



## 3. Systemd időzítés bekötése
mkdir -p ~/.config/systemd/user

# Megfelelő elérési út
# service file-on belül útvonal ellenőrzése!
ln -sf "$(pwd)/omsz-forward-script.service" ~/.config/systemd/user/
ln -sf "$(pwd)/omsz-forward-script.timer" ~/.config/systemd/user/

systemctl --user daemon-reload
systemctl --user enable --now omsz-forward-script.timer



## 4. Ellenőrzés / Kézi teszt
systemctl --user start omsz-forward-script.service
journalctl --user -u omsz-forward-script.service -n 10
