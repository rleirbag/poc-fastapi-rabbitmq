import asyncio
import json
import aio_pika

RABBITMQ_URL = "amqp://guest:guest@rabbitmq/"
QUEUE_NAME = "notification_queue_async"


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)

    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(QUEUE_NAME, durable=True)

        print(" [*] Aguardando por mensagens")

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    print(" [x] Mensagem Recebida...")
                    data = json.loads(message.body.decode())
                    email = data.get("email_to")

                    print(f" [>] Processando notificação para: {email}")

                    await asyncio.sleep(10)

                    print(f" Notificação para {email} processada!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Interrompido")
