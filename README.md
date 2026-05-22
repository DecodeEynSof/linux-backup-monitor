# Linux Backup Monitor

Скрипт для автоматического бэкапа нескольких папок с ротацией и Telegram-уведомлениями.

## Возможности

- Мониторинг изменений в файлах
- Автоматическое создание бэкапов с временными метками
- Ротация: хранятся только последние 5 копий
- Уведомления в Telegram о создании и удалении бэкапов
- Настройка через cron для автоматического запуска

## Запуск локально

`bash
git clone https://github.com/DecodeEynSof/linux-backup-monitor.git
cd linux-backup-monitor
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python backup.py

## Запуск через Docker
docker build -t backup-monitor .
docker run backup-monitor

## Автотесты
pytest test_backup.py -v

## Настройка Telegram

В файле backup.py укажите свои:

· TELEGRAM_TOKEN — токен бота
· TELEGRAM_CHAT_ID — ваш ID

## Стек

· Python 3.13
· requests
· pytest
· Docker
