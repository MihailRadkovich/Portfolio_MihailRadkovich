# Kafka, Docker, CI/CD and Kubernetes

Проект по потоковой обработке данных с использованием Apache Kafka, контейнеризации через Docker и базовой инфраструктурной автоматизации.

## Описание проекта

Проект демонстрирует Python-приложение, которое отправляет и получает сообщения через Kafka. Дополнительно подготовлены файлы для контейнеризации, локального запуска инфраструктуры, CI/CD и Kubernetes-развертывания.

## Используемые технологии

* Python
* Apache Kafka
* Confluent Kafka
* Docker
* Docker Compose
* GitLab CI
* Kubernetes

## Выполненные этапы

### 1. Потоковая обработка

Реализованы producer и consumer для отправки и чтения сообщения из Kafka-топика.

### 2. Локальная инфраструктура

Подготовлен `docker-compose.yml` для запуска Kafka и ZooKeeper.

### 3. Контейнеризация

Добавлен `Dockerfile` для сборки контейнера с Python-приложением.

### 4. CI/CD

Подготовлен `.gitlab-ci.yml` с этапами сборки, тестирования и деплоя.

### 5. Kubernetes

Добавлен YAML-манифест для развертывания приложения.

## Цель проекта

Показать базовое понимание data engineering-пайплайна: поток сообщений, приложение-обработчик и инфраструктура вокруг него.

## Полученные навыки

* Работа с Kafka producer/consumer
* Контейнеризация Python-приложения
* Локальный запуск инфраструктуры через Docker Compose
* Подготовка CI/CD-пайплайна
* Базовый Kubernetes-манифест

## Возможные улучшения

* Добавить обработку ошибок Kafka.
* Разнести producer и consumer по отдельным сервисам.
* Добавить healthcheck и конфигурацию через переменные окружения.
* Подготовить GitHub Actions вместо GitLab CI для GitHub-репозитория.

## Файлы проекта

* [app.py](app.py)
* [docker-compose.yml](docker-compose.yml)
* [Dockerfile](Dockerfile)
* [requirements.txt](requirements.txt)
* [kubernetes-deployment.yaml](kubernetes-deployment.yaml)
* [.gitlab-ci.yml](.gitlab-ci.yml)

