#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import random
import tempfile
import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
from deep_translator import GoogleTranslator

INSTRUCTIONS = """
🎙️  ДОБРО ПОЖАЛОВАТЬ В ИГРУ "ENGLISH VOICE CHALLENGE" 🎙️

Правила простые:
1. Вам будет показано слово на русском языке.
2. Произнесите его перевод на английском ВСЛУХ.
3. Программа запишет ваш голос (несколько секунд), распознает речь и сравнит с правильным переводом.
4. За каждый правильный ответ начисляются баллы.
5. Если ответ неверный — ИГРА ЗАКАНЧИВАЕТСЯ 😵

Удачи! 🍀
"""

# ---------------------------- НАСТРОЙКИ ----------------------------
SAMPLE_RATE = 44100

# Словари слов по уровням сложности (русские слова)
WORDS_EASY = [
    "кот", "собака", "дом", "машина", "солнце",
    "вода", "огонь", "цветок", "книга", "стол"
]
WORDS_MEDIUM = [
    "разработчик", "удивительный", "путешествие", "впечатление", "достопримечательность",
    "эксперимент", "воображение", "рекомендация", "к сожалению", "оборудование"
]
WORDS_HARD = [
    "эквивалентность", "рефракционный", "субкомпонент", "дифференциация", "антидизестеблишментализм",
    "эндотермический", "фотосинтезировать", "микрофильмирование", "электроэнцефалограф", "псевдопсевдогипопаратиреоз"
]

LEVELS = {
    "1": {"name": "ЛЁГКИЙ", "words": WORDS_EASY, "points": 5, "record_time": 6, "color": "🟢"},
    "2": {"name": "СРЕДНИЙ", "words": WORDS_MEDIUM, "points": 10, "record_time": 5, "color": "🟡"},
    "3": {"name": "СЛОЖНЫЙ", "words": WORDS_HARD, "points": 15, "record_time": 4, "color": "🔴"}
}

# ---------------------------- ФУНКЦИИ ЗАПИСИ И РАСПОЗНАВАНИЯ ----------------------------
def record_audio(duration, samplerate=SAMPLE_RATE):
    """Запись звука с микрофона. Возвращает путь к временному .wav файлу"""
    print(f"\n🎤 ГОВОРИТЕ! (запись {duration} сек) ...", end="", flush=True)
    recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='int16')
    sd.wait()
    print(" готово! 🎙️")
    fd, temp_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    wav.write(temp_path, samplerate, recording)
    return temp_path

def transcribe_audio(audio_file):
    """Распознаёт речь из .wav файла, возвращает текст на английском в нижнем регистре"""
    recognizer = sr.Recognizer()
    with sr.AudioFile(audio_file) as source:
        recognizer.adjust_for_ambient_noise(source)
        audio_data = recognizer.record(source)
    try:
        text = recognizer.recognize_google(audio_data, language="en-US")
        return text.lower().strip()
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        print("❌ Ошибка сети. Проверьте подключение к интернету.")
        return None

def translate_to_english(russian_word):
    """Переводит русское слово на английский через Google Translator (deep_translator)"""
    try:
        translator = GoogleTranslator(source='ru', target='en')
        translation = translator.translate(russian_word)
        return translation.lower().strip()
    except Exception as e:
        print(f"⚠️ Ошибка перевода: {e}")
        return None

# ---------------------------- ОСНОВНАЯ ИГРА ----------------------------
def play_game(level):
    level_data = LEVELS[level]
    words = level_data["words"].copy()
    random.shuffle(words)
    points_per_word = level_data["points"]
    record_time = level_data["record_time"]
    total_score = 0
    round_number = 1

    print(f"\n{'='*50}")
    print(f"   {level_data['color']} УРОВЕНЬ: {level_data['name']} {level_data['color']}")
    print(f"   Баллов за слово: {points_per_word} | Время на ответ: {record_time} сек")
    print(f"   Всего слов: {len(words)}")
    print("   Неправильный ответ = ПОРАЖЕНИЕ!")
    print("="*50)

    for russian_word in words:
        print(f"\n🔹 РАУНД {round_number} 🔹")
        print(f"📖 Русское слово: {russian_word.upper()}")
        print("⏳ Приготовьтесь произнести перевод...")
        time.sleep(1.5)

        # Запись и распознавание с одной дополнительной попыткой
        audio_path = record_audio(record_time)
        spoken = transcribe_audio(audio_path)
        os.unlink(audio_path)

        if spoken is None:
            print("🤖 Речь не распознана. Даём ещё одну попытку для этого слова!")
            audio_path = record_audio(record_time)
            spoken = transcribe_audio(audio_path)
            os.unlink(audio_path)
            if spoken is None:
                print("😵 Речь так и не распознана. Игра окончена!")
                break

        if spoken is None:
            break

        correct_translation = translate_to_english(russian_word)
        if correct_translation is None:
            print("❌ Ошибка получения перевода. Игра прервана.")
            break

        print(f"🗣️  Вы сказали: {spoken}")
        print(f"✅ Правильный перевод: {correct_translation}")

        if spoken == correct_translation:
            total_score += points_per_word
            print(f"🎉 ВЕРНО! +{points_per_word} очков! Текущий счёт: {total_score} 🎉")
        else:
            print(f"💀 НЕВЕРНО! Вы проиграли. Итоговый счёт: {total_score} 💀")
            break

        round_number += 1
        time.sleep(1)

    else:
        print("\n✨ ПОЗДРАВЛЯЕМ! Вы прошли уровень! ✨")
        print(f"🏆 ФИНАЛЬНЫЙ СЧЁТ: {total_score} очков 🏆")

    return total_score

# ---------------------------- ГЛАВНАЯ ФУНКЦИЯ ----------------------------
def main():
    
    print(INSTRUCTIONS)
    input("Нажмите ENTER, чтобы начать...")

    print("\nВыберите уровень сложности:")
    for key, val in LEVELS.items():
        print(f"  {key}. {val['color']} {val['name']}  ( {val['points']} очков/слово, {val['record_time']} сек )")
    level_choice = input("Ваш выбор (1/2/3): ").strip()

    while level_choice not in LEVELS:
        print("❗ Некорректный ввод. Выберите 1, 2 или 3.")
        level_choice = input("Ваш выбор: ").strip()

    score = play_game(level_choice)

    print("\n" + "="*40)
    print(f"🎮 ИГРА ЗАВЕРШЕНА. Ваш итоговый счёт: {score} 🎮")
    print("Спасибо за игру! 👋")
    print("="*40)

if __name__ == "__main__":
    main()
