#!/usr/bin/env python3
import shutil
import os
import pickle
from datetime import datetime
import requests

# ========== НАСТРОЙКИ ==========
source_dirs = [
    "/home/decode_ein_sof/test_data",
    "/home/decode_ein_sof/Документы",
    "/home/decode_ein_sof/Изображения"
]
backup_base = "./backups"
state_file = "./.last_state.pkl"

TELEGRAM_TOKEN = "8607946898:AAFex1RyJMa3lda0uhTRcRSI18d66rJpgnA"
TELEGRAM_CHAT_ID = "290576117"
# ================================

def send_telegram(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
        requests.post(url, data=data, timeout=5)
    except Exception as e:
        print(f"⚠️ Не удалось отправить уведомление: {e}")

def load_last_state():
    if os.path.exists(state_file):
        with open(state_file, 'rb') as f:
            return pickle.load(f)
    return {}

def save_state(state):
    with open(state_file, 'wb') as f:
        pickle.dump(state, f)

def get_current_state():
    state = {}
    for source_dir in source_dirs:
        if not os.path.exists(source_dir):
            continue
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                path = os.path.join(root, file)
                state[path] = os.path.getmtime(path)
    return state

def create_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_base, f"backup_{timestamp}")
    os.makedirs(backup_path, exist_ok=True)
    
    for source_dir in source_dirs:
        if not os.path.exists(source_dir):
            continue
        dest_dir = os.path.join(backup_path, os.path.basename(source_dir))
        shutil.copytree(source_dir, dest_dir, dirs_exist_ok=True)
    
    print(f"✅ Бэкап создан: {backup_path}")
    send_telegram(f"✅ Создан бэкап: {backup_path}")
    
    all_backups = sorted([d for d in os.listdir(backup_base) if d.startswith("backup_")])
    while len(all_backups) > 5:
        oldest = all_backups.pop(0)
        shutil.rmtree(os.path.join(backup_base, oldest))
        print(f"🗑️ Удалён старый бэкап: {oldest}")
        send_telegram(f"🗑️ Удалён старый бэкап: {oldest}")
    
    return backup_path

# ========== ОСНОВНАЯ ЛОГИКА ==========
os.makedirs(backup_base, exist_ok=True)

send_telegram("🚀 Скрипт бэкапа запущен")

old_state = load_last_state()
new_state = get_current_state()

if old_state != new_state:
    print("🔍 Обнаружены изменения! Создаю бэкап...")
    create_backup()
    save_state(new_state)
else:
    print("✅ Изменений нет, бэкап не нужен")
