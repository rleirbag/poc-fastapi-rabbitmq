import asyncio
import time
from contextlib import asynccontextmanager

import aio_pika
from aio_pika.abc import AbstractChannel
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class NotificationRequest(BaseModel):
    email_to: str
    message: str


RABBITMQ_URL = "amqp://guest:guest@rabbitmq/"
QUEUE_NAME = "notification_queue_async"
rabbitmq_resources = {}


async def connect_to_rabbitmq(max_retries: int = 10, delay: int = 5):
    for attempt in range(max_retries):
        try:
            print(f"Tentativa {attempt + 1}/{max_retries} de conexão com RabbitMQ...")
            loop = asyncio.get_running_loop()
            connection = await aio_pika.connect_robust(RABBITMQ_URL, loop=loop)
            channel = await connection.channel()
            await channel.declare_queue(QUEUE_NAME, durable=True)

            print("Conexão com RabbitMQ estabelecida com sucesso!")
            return connection, channel

        except Exception as e:
            print(f"Erro na tentativa {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                print(f"Aguardando {delay} segundos antes da próxima tentativa...")
                await asyncio.sleep(delay)
            else:
                raise


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Iniciando aplicação")
    try:
        connection, channel = await connect_to_rabbitmq()

        rabbitmq_resources["connection"] = connection
        rabbitmq_resources["channel"] = channel

        yield

    except Exception as e:
        print(f"Erro durante inicialização: {str(e)}")
        raise
    finally:
        print("Fechando conexão com RabbitMQ...")
        if "channel" in rabbitmq_resources:
            await rabbitmq_resources["channel"].close()
        if "connection" in rabbitmq_resources:
            await rabbitmq_resources["connection"].close()
        print("Conexão com RabbitMQ fechada.")


app = FastAPI(title="API Producer Assíncrona com RabbitMQ", lifespan=lifespan)


@app.post("/send_notification", status_code=202)
async def send_notification(notification: NotificationRequest):
    try:
        if "channel" not in rabbitmq_resources:
            raise HTTPException(status_code=503, detail="RabbitMQ não disponível")

        channel: AbstractChannel = rabbitmq_resources["channel"]
        message_body = notification.model_dump_json().encode()
        message = aio_pika.Message(
            body=message_body, delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )

        await channel.default_exchange.publish(message, routing_key=QUEUE_NAME)

        print(f"Notificação enviada: {notification.email_to}")
        return {"message": "Notificação enviada para a fila de processamento"}

    except Exception as e:
        print(f"Erro ao enviar notificação: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@app.get("/")
def read_root():
    return {"status": "API OK", "timestamp": time.time()}


@app.get("/health")
async def health_check():
    rabbitmq_status = "connected" if "channel" in rabbitmq_resources else "disconnected"

    return {
        "api_status": "healthy",
        "rabbitmq_status": rabbitmq_status,
        "timestamp": time.time(),
    }
