from confluent_kafka import Producer, Consumer
import time

def produce_message():
    conf = {'bootstrap.servers': 'localhost:9092'}
    producer = Producer(conf)
    
    message = 'Hello, Kafka!'
    producer.produce('test-topic', value=message.encode('utf-8'))
    producer.flush()
    print(f'Сообщение отправлено: {message}')

def consume_message():
    conf = {
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'my-group',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(conf)
    consumer.subscribe(['test-topic'])
    
    print('Ожидание сообщения...')
    
    # Ждем сообщение до 10 секунд
    for i in range(10):
        msg = consumer.poll(timeout=1.0)
        if msg is not None and not msg.error():
            print(f'Сообщение получено: {msg.value().decode("utf-8")}')
            consumer.close()
            return
        print(f'Ждем... {i+1}/10')
    
    print('Сообщение не получено за 10 секунд')
    consumer.close()

if __name__ == '__main__':
    produce_message()
    time.sleep(3)  # Даем время Kafka обработать сообщение
    consume_message()