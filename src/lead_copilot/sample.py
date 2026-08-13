from __future__ import annotations
from .store import Store

SAMPLES=[
 {"channel":"website","external_id":"web-1001","name":"Анна Морозова","phone":"+7 999 120-44-10","email":"anna@northstar.ru","message":"Срочно нужна интеграция Битрикс24 с AI для отдела продаж из 35 сотрудников. Хотим демо сегодня.","consent":True},
 {"channel":"telegram","external_id":"tg-7742","name":"Илья Петров","phone":"+7 916 555-10-20","email":"","message":"Подскажите стоимость автоматизации обработки заявок и можно ли показать демо?","consent":True},
 {"channel":"phone","external_id":"call-0091","name":"Мария Лебедева","phone":"+7 903 444-18-08","email":"","message":"У нас не работает бот, заявки перестали попадать в CRM. Нужна помощь сегодня.","consent":True},
 {"channel":"email","external_id":"mail-441","name":"Сергей Волков","phone":"","email":"sergey@example.org","message":"Интересует общая информация о ваших услугах.","consent":True},
]

def seed(store:Store)->None:
    if store.list():return
    for item in SAMPLES:store.ingest(item)
