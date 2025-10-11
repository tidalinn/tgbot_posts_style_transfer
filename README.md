# Telegram-бот для переноса стиля постов
>[Тестовое задание для ML-инженера](https://docs.google.com/document/d/1BrmL87QOb1S-DeDQIDewK28219flKWtCkSkYrbO05-A/edit?tab=t.zgdpjzx0w9if)

Стек: Python, Docker, Telegram, OpenAI API, Render

## Описание
>[Telegram-бот PostsStyleTransferBot](https://t.me/PostsStyleTransferBot)
>
>**VPN**

Бот предназначен для стилизации текста пользователя в соответствии с референсом:
- Сторонним каналом
- Темой в этом канале (тег)

### Команды

**`/start`**

1. Выбор канала-референса из списка значений
2. Выбор темы-референса из списка значений (при наличии)
3. Ввод текста, который необходимо стилизовать под референс

## Запуск

### Запуск сервиса
```
make run.prod
```

### Добавление каналов и тем

Добавление/настройка актуальных каналов с темами производится в файле `configs/channels.yml`:
```
<TELEGRAM_CHANNEL_NAME>:
  name: ...
  topics:
    - <TAG>
    - <TAG>
    - ...
<TELEGRAM_CHANNEL_NAME>:  # без topics берутся все посты
  name: <NAME>
...
```

## Примеры генераций
>[Таблица с примерами генераций](https://docs.google.com/spreadsheets/d/1wgHUrRPgI50m6yqRPljjTlVtPz0-i9_NvaNBneSjv7M/edit?usp=sharing)

## Примечания

При запуске через WSL на Windows может возникнуть проблема со сборкой: в PowerShell она будет происходить быстро, а в WSL виснуть и затем падать с ошибкой `No matching distribution found`.

Чтобы исправить это поведение, необходимо в файле `/etc/docker/daemon.json` добавить DNS-записи:
```
{
    ...
    "dns": ["8.8.8.8", "1.1.1.1"]
}
```

И перезапустить Docker:
```
sudo service docker restart
```
