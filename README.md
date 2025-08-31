# Projeto: API Assíncrona com FastAPI e RabbitMQ

Esta é uma Prova de Conceito (POC) que demonstra a implementação de uma arquitetura de microserviços assíncrona utilizando FastAPI como produtor de mensagens, RabbitMQ como *message broker* e um worker Python como consumidor.

O projeto é totalmente containerizado com Docker e gerenciado pelo Docker Compose.

## Arquitetura da Aplicação

O diagrama abaixo ilustra o fluxo de uma requisição através dos componentes do sistema:

<img src="diagram.png" alt="Diagrama da Aplicação" />

## Tecnologias Utilizadas

  * **Python 3.13**
  * **FastAPI:** Para a construção da API web (Producer Service).
  * **RabbitMQ:** Como Message Broker para gerenciar a fila de notificações.
  * **Docker & Docker Compose:** Para containerização e orquestração dos serviços.
  * **uv:** Como gerenciador de pacotes e ambiente virtual.

## Estrutura do Projeto

```
/
|-- producer_api_async.py   # API FastAPI (Produtor)
|-- worker_async.py         # Worker (Consumidor)
|-- pyproject.toml          # Definição do projeto e dependências
|-- Dockerfile              # Receita para construir a imagem da aplicação
|-- docker-compose.yml      # Orquestrador dos containers
|-- diagram.png        # Diagrama da arquitetura
`-- README.md               # Este arquivo
```

## Pré-requisitos

Antes de começar, garanta que você tenha o [Docker](https://www.docker.com/products/docker-desktop/) instalado e em execução na sua máquina.

## Como Executar

1.  Clone este repositório ou garanta que todos os arquivos listados na estrutura acima estejam na mesma pasta.
2.  Abra um terminal na raiz do projeto.
3.  Execute o seguinte comando para construir as imagens e iniciar todos os containers em modo anexo:
    ```bash
    docker-compose up --build
    ```
4.  O terminal exibirá os logs dos três serviços (API, worker e RabbitMQ). A aplicação estará pronta quando você vir as mensagens de "Application startup complete" (da API) e "Aguardando por mensagens" (do worker).

## Como Testar

1.  Com os containers em execução, abra um **novo terminal**.

2.  Envie uma requisição POST para a API usando o `curl`:

    ```bash
    curl -X POST "http://localhost:8000/send-notification" \
    -H "Content-Type: application/json" \
    -d '{"email_to": "teste@gmail.com", "message": "Mensagem 1"}'
    ```

3.  Você receberá uma resposta **imediata** no seu terminal:

    ```json
    {"message":"Notificação enviada para a fila de processamento."}
    ```

4.  Observe o primeiro terminal (onde o `docker-compose` está rodando). Você verá os logs do `worker_service` indicando que a mensagem foi recebida e processada após a simulação de 10 segundos.

