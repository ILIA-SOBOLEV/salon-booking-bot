import asyncio
import os
from datetime import date, timedelta

import db
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from dotenv import load_dotenv

load_dotenv()
db.init_db()
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()
ADMIN_ID = int(os.getenv("ADMIN_ID"))


class Booking(StatesGroup):
    name = State()  # ждём имя
    phone = State()  # ждём телефон


# Словарь услуг: ключ (для программы) -> название (для клиента)
SERVICES = {
    "haircut": "Стрижка — 1500 ₽",
    "coloring": "Окрашивание — 3500 ₽",
    "manicure": "Маникюр — 1200 ₽",
    "laying": "Укладка — 1000 ₽",
}


def services_keyboard():
    # Для каждой услуги делаем кнопку. callback_data — скрытая метка кнопки
    buttons = []
    for key, name in SERVICES.items():
        buttons.append(
            [InlineKeyboardButton(text=name, callback_data=f"service:{key}")]
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


def dates_keyboard(service_key):
    # Кнопки на 5 дней вперёд, начиная с завтра
    buttons = []
    today = date.today()
    for i in range(1, 6):
        day = today + timedelta(days=i)
        text = f"{WEEKDAYS[day.weekday()]} {day.strftime('%d.%m')}"  # "Вт 01.12"
        # В метку кнопки кладём и услугу, и дату, чтобы бот их "помнил"
        buttons.append(
            [
                InlineKeyboardButton(
                    text=text, callback_data=f"date:{service_key}:{day.isoformat()}"
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


HOURS = [10, 12, 14, 16, 18]  # часы работы салона


def times_keyboard(service_key, day):
    busy = db.get_busy_hours(day)  # список занятых часов, например [14]
    buttons = []
    for hour in HOURS:
        if hour in busy:
            continue  # занято — пропускаем, кнопку не создаём
        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"{hour}:00",
                    callback_data=f"time:{service_key}:{day}:{hour}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Здравствуйте! Я бот записи в салон.\nВыберите услугу:",
        reply_markup=services_keyboard(),
    )


# Срабатывает, когда нажали кнопку, у которой метка начинается с "service:"
@dp.callback_query(F.data.startswith("service:"))
async def choose_service(callback: CallbackQuery):
    key = callback.data.split(":")[1]
    await callback.message.answer(
        f"Вы выбрали: {SERVICES[key]}\nВыберите дату:",
        reply_markup=dates_keyboard(key),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("date:"))
async def choose_date(callback: CallbackQuery):
    _, key, day = callback.data.split(":")  # "date:haircut:2026-12-01" -> 3 части

    if len(db.get_busy_hours(day)) >= len(HOURS):
        await callback.message.answer(
            "На этот день всё занято 😔\nВыберите другую дату:",
            reply_markup=dates_keyboard(key),
        )
        await callback.answer()
        return

    await callback.message.answer(
        f"Услуга: {SERVICES[key]}\nДата: {day}\nВыберите время:",
        reply_markup=times_keyboard(key, day),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("time:"))
async def choose_time(callback: CallbackQuery, state: FSMContext):
    _, key, day, hour = callback.data.split(":")
    await state.update_data(key=key, day=day, hour=hour)  # запоминаем выбор
    await state.set_state(Booking.name)  # теперь ждём имя
    await callback.message.answer("Как вас зовут?")
    await callback.answer()


@dp.message(Booking.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Booking.phone)
    await message.answer("Ваш номер телефона:")


@dp.message(Booking.phone)
async def get_phone(message: Message, state: FSMContext):
    data = await state.get_data()  # всё, что запомнили
    hour = int(data["hour"])

    # Проверка: вдруг пока клиент вводил имя, это время занял другой
    if hour in db.get_busy_hours(data["day"]):
        await message.answer(
            "Извините, это время только что заняли 😔\nНачните заново: /start"
        )
        await state.clear()
        return

    db.add_booking(
        data["key"], data["day"], hour, data["name"], message.text, message.from_user.id
    )
    text = (
        f"Услуга: {SERVICES[data['key']]}\n"
        f"Дата: {data['day']}\n"
        f"Время: {data['hour']}:00\n"
        f"Имя: {data['name']}\n"
        f"Телефон: {message.text}"
    )
    await message.answer("Спасибо! Вы записаны ✅\n\n" + text)
    await bot.send_message(ADMIN_ID, "🔔 Новая запись!\n\n" + text)
    await state.clear()  # забываем, запись окончена


async def main():
    print("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
