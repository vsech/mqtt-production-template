# Шаблон для промышленного использования MQTT

Это готовый к использованию в промышленной среде шаблон для создания микросервисов на базе MQTT с использованием Python, FastAPI и Docker.

## Архитектура

```mermaid
graph TD
    IoT_Device[Симулятор IoT устройства] -- MQTT/TLS --> Broker[Eclipse Mosquitto]
    Broker -- MQTT/TLS --> App[Сервис FastAPI]
    App -- SQL --> DB[PostgreSQL]
    App -- Metrics --> Prom[Prometheus]
    Prom --> Grafana[Grafana]
    User -- HTTP/JSON --> App
```

## Технологии

* **Бэкенд:** Python 3.12, FastAPI, Pydantic v2, `aiomqtt`
* **MQTT брокер:** Eclipse Mosquitto (v5)
* **База данных:** PostgreSQL 16
* **Наблюдаемость:** Prometheus & Grafana
* **Инфраструктура:** Docker Compose, Nginx
* **Качество:** Ruff, Black, MyPy, Pytest

## С чего начать

### Предварительные требования

* Docker и Docker Compose

### Локальная разработка

1. **Запустите инфраструктуру:**
   ```bash
   docker compose up -d
   ```

2. **Запустите симулятор устройства:**
   ```bash
   # Откройте новый терминал
   python examples/device_simulator.py
   ```

3. **Взаимодействие с API:**
   * Swagger UI: `http://localhost:8000/docs`
   * Проверка состояния (Health Check): `http://localhost:8000/health`

4. **Просмотр мониторинга:**
   * Prometheus: `http://localhost:9090`
   * Grafana: `http://localhost:3000` (По умолчанию: `admin/admin`)

## Соглашение по топикам MQTT

| Шаблон топика | Описание |
| :--- | :--- |
| `devices/{device_id}/telemetry` | Телеметрия (uplink) от устройства к бэкенду |
| `devices/{device_id}/state` | Текущее состояние устройства |
| `devices/{device_id}/command` | Команды (downlink) от бэкенда к устройству |
| `system/events` | Системные события |
| `system/alerts` | Высокоприоритетные системные уведомления |

## Безопасность

### Аутентификация
По умолчанию Mosquitto настроен для разработки. Для промышленной эксплуатации убедитесь, что:
* Для всех MQTT-соединений включен TLS.
* Аутентификация по имени пользователя/паролю строго контролируется через `passwordfile`.
* Настроены ACL (списки контроля доступа) для ограничения доступа устройств только к их соответствующим топикам.

## Структура проекта

* `app/`: Исходный код приложения.
    * `api/`: Маршруты и модели FastAPI.
    * `mqtt/`: Логика MQTT клиента, издателя и подписчика.
    * `core/`: Конфигурация, логирование и общие утилиты.
    * `services/`: Бизнес-логика.
* `docker/`: Конфигурация для Mosquitto, Nginx и т. д.
* `monitoring/`: Конфигурации Prometheus и Grafana.
* `examples/`: Скрипты для тестирования (например, симулятор устройства).
* `tests/`: Набор тестов.

## Где развернуть

Если вы планируете развертывание в облаке, вот несколько рекомендованных провайдеров:

* [NetAngels](https://netangels.ru/?p_ref=u117610)
* [Timeweb Cloud](https://timeweb.cloud/?i=26964)
* [Timeweb](https://timeweb.com/ru/?i=26964)
* [Cloud.ru](https://cloud.ru/partners/referral/form?referralCode=668600252305)
* [RUVDS](https://ruvds.com/pr33300)

## Что включено

- [x] Сервис FastAPI с интеграцией MQTT
- [x] Брокер Mosquitto с поддержкой ACL
- [x] База данных PostgreSQL
- [x] Мониторинг (Prometheus & Grafana)
- [x] Пример симулятора устройства
- [x] Оркестрация с помощью Docker Compose
