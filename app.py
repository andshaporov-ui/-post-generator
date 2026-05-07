from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime, timedelta
import random
import threading
import time

app = Flask(__name__)

# ========== НАСТРОЙКИ ДЛЯ ВК ==========
CONFIG_FILE = "data/config.json"

def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

config = load_config()
VK_TOKEN = config.get("VK_TOKEN", "")
VK_GROUP_ID = config.get("VK_GROUP_ID", "")
# =======================================

FAVORITES_FILE = "data/favorites.json"
DELAYED_FILE = "data/delayed.json"
HISTORY_FILE = "data/history.json"

if not os.path.exists("data"):
    os.makedirs("data")

if not os.path.exists(FAVORITES_FILE):
    with open(FAVORITES_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)

if not os.path.exists(DELAYED_FILE):
    with open(DELAYED_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)

if not os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)

# ========== ШАБЛОНЫ ДЛЯ ГЕНЕРАЦИИ ПОСТОВ ==========
MOOD_TEMPLATES = {
    "happy": {
        "name": "Радостное",
        "emojis": ["🎉", "✨", "😊"],
        "header_style": "Яркий и энергичный",
        "tone": "Радостный и восторженный",
        "cta": ["Закажи прямо сейчас!", "Не упусти возможность!", "Жми и бери!"],
        "hashtags": ["#радость", "#новинка", "#выгода", "#счастье", "#покупка", "#товардня"]
    },
    "business": {
        "name": "Деловое",
        "emojis": ["📊", "💼", "🎯"],
        "header_style": "Сдержанный и профессиональный",
        "tone": "Деловой и фактический",
        "cta": ["Свяжитесь с нами для заказа", "Оставьте заявку в сообщениях", "Закажите на сайте"],
        "hashtags": ["#бизнес", "#качество", "#надежность", "#профессионализм", "#товар", "#сделка"]
    },
    "inspiring": {
        "name": "Вдохновляющее",
        "emojis": ["🚀", "🔥", "💪"],
        "header_style": "Мотивирующий и вдохновляющий",
        "tone": "Вдохновляющий и мотивирующий",
        "cta": ["Вдохновись и действуй!", "Сделай шаг к мечте!", "Начни прямо сейчас!"],
        "hashtags": ["#вдохновение", "#мотивация", "#успех", "#развитие", "#мечта", "#цель"]
    },
    "friendly": {
        "name": "Дружеское",
        "emojis": ["😊", "🤝", "🎁"],
        "header_style": "Теплый и дружеский",
        "tone": "Дружеский и разговорный",
        "cta": ["Пиши, буду рад помочь!", "Давай дружить и покупать!", "Жду твоего сообщения!"],
        "hashtags": ["#дружба", "#тепло", "#забота", "#вместе", "#друзья", "#покупай"]
    },
    "urgent": {
        "name": "Срочное",
        "emojis": ["⚡", "🔥", "⏰"],
        "header_style": "Кричащий и срочный",
        "tone": "Срочный и призывающий к действию",
        "cta": ["Успей, пока есть в наличии!", "Количество ограничено!", "Срочно, акция заканчивается!"],
        "hashtags": ["#срочно", "#акция", "#скидки", "#успей", "#ограничено", "#выгода"]
    }
}

LENGTH_SETTINGS = {
    "short": {"sentences": 2, "label": "Короткий"},
    "medium": {"sentences": 4, "label": "Средний"},
    "long": {"sentences": 6, "label": "Длинный"}
}

HEADER_TEMPLATES = [
    "{emoji} {title} - это то, что вы искали!",
    "{emoji} Обратите внимание на {title}!",
    "{emoji} {title}: качество, которое впечатляет",
    "{emoji} Узнайте больше о {title}",
    "{emoji} {title} - ваш лучший выбор!"
]

BODY_TEMPLATES = [
    "Этот товар создан специально для тех, кто ценит качество. {description} Мы уверены, что вы останетесь довольны покупкой.",
    "Познакомьтесь с {title} - уникальным предложением на рынке. {description} Не упустите шанс стать обладателем.",
    "Ищете что-то особенное? {title} именно то, что нужно! {description} Качество проверено временем.",
    "Представляем вам {title} - товар, который меняет правила игры. {description} Убедитесь в этом сами!",
    "Ваша жизнь станет лучше с {title}! {description} Присоединяйтесь к довольным покупателям."
]

BENEFIT_TEMPLATES = [
    "✅ Польза для вас: {benefit}",
    "💎 Ваши преимущества: {benefit}",
    "🎁 Что вы получаете: {benefit}",
    "⭐ Почему это выгодно: {benefit}"
]

# ========== КОНЕЦ НАСТРОЕК ==========

def load_favorites():
    try:
        with open(FAVORITES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_favorites(favorites):
    with open(FAVORITES_FILE, "w", encoding="utf-8") as f:
        json.dump(favorites, f, ensure_ascii=False, indent=2)

def load_delayed():
    try:
        with open(DELAYED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_delayed(delayed):
    with open(DELAYED_FILE, "w", encoding="utf-8") as f:
        json.dump(delayed, f, ensure_ascii=False, indent=2)

def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def generate_post(title, description, benefit, mood, length="medium"):
    if not description:
        return None, "добавьте описание товара"

    template = MOOD_TEMPLATES.get(mood, MOOD_TEMPLATES["happy"])
    length_config = LENGTH_SETTINGS.get(length, LENGTH_SETTINGS["medium"])

    emoji = random.choice(template["emojis"])

    header_template = random.choice(HEADER_TEMPLATES)
    header = header_template.format(emoji=emoji, title=title or "Этот товар")

    body_template = random.choice(BODY_TEMPLATES)
    body = body_template.format(title=title or "Этот товар", description=description)

    num_emojis = random.randint(2, min(4, len(template["emojis"])))
    selected_emojis = random.sample(template["emojis"], num_emojis)
    body_with_emojis = body
    for em in selected_emojis:
        if em not in body_with_emojis:
            body_with_emojis += f" {em}"

    benefit_text = ""
    if benefit:
        benefit_template = random.choice(BENEFIT_TEMPLATES)
        benefit_text = benefit_template.format(benefit=benefit)

    cta = random.choice(template["cta"])

    post_lines = [header, "", body_with_emojis]
    if benefit_text:
        post_lines.append("")
        post_lines.append(benefit_text)
    post_lines.append("")
    post_lines.append(cta)

    post_text = "\n".join(post_lines)

    return post_text, None

def check_delayed_posts():
    """Фоновая проверка и публикация отложенных постов"""
    while True:
        try:
            delayed = load_delayed()
            now = datetime.now()
            to_publish = []
            remaining = []

            for post in delayed:
                try:
                    post_time = datetime.strptime(post["publish_time"], "%Y-%m-%dT%H:%M")
                    if post_time <= now:
                        to_publish.append(post)
                    else:
                        remaining.append(post)
                except:
                    remaining.append(post)

            for post in to_publish:
                if VK_TOKEN != "YOUR_VK_TOKEN_HERE" and VK_GROUP_ID != "YOUR_GROUP_ID_HERE":
                    try:
                        import requests
                        params = {
                            "access_token": VK_TOKEN,
                            "owner_id": f"-{VK_GROUP_ID}",
                            "from_group": 1,
                            "message": post["post"],
                            "v": "5.131"
                        }
                        response = requests.post("https://api.vk.com/method/wall.post", data=params)
                        result = response.json()
                        if "error" in result:
                            print(f"Ошибка ВК: {result['error']['error_msg']}")
                            remaining.append(post)
                    except Exception as e:
                        print(f"Ошибка публикации: {e}")
                        remaining.append(post)
                else:
                    print("Настройте VK_TOKEN и VK_GROUP_ID в app.py")
                    remaining.append(post)

            if to_publish:
                save_delayed(remaining)
                print(f"Опубликовано {len(to_publish)} отложенных постов")

        except Exception as e:
            print(f"Ошибка проверки отложенных постов: {e}")

        time.sleep(60)  # Проверка каждую минуту

@app.route("/")
def index():
    favorites = load_favorites()
    delayed = load_delayed()
    history = load_history()
    return render_template("index.html", moods=MOOD_TEMPLATES, favorites=favorites, delayed=delayed, history=history)

@app.route("/get_history", methods=["GET"])
def get_history():
    history = load_history()
    return jsonify({"history": history})

@app.route("/generate", methods=["POST"])
def generate():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    benefit = request.form.get("benefit", "").strip()
    mood = request.form.get("mood", "happy")
    length = request.form.get("length", "medium")

    # Сохраняем товар в историю
    if title or description:
        history = load_history()
        new_item = {
            "id": len(history) + 1,
            "title": title,
            "description": description,
            "benefit": benefit,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        history.append(new_item)
        save_history(history)

    post_text, error = generate_post(title, description, benefit, mood, length)

    if error:
        return jsonify({"error": error})

    return jsonify({"post": post_text})

@app.route("/save_favorite", methods=["POST"])
def save_favorite():
    data = request.get_json()
    post_text = data.get("post", "")
    title = data.get("title", "Без названия")

    if not post_text:
        return jsonify({"error": "Пустой пост"})

    favorites = load_favorites()

    new_favorite = {
        "id": len(favorites) + 1,
        "title": title,
        "post": post_text,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    favorites.append(new_favorite)
    save_favorites(favorites)

    return jsonify({"success": True, "message": "Пост сохранен в избранное"})

@app.route("/delete_favorite", methods=["POST"])
def delete_favorite():
    data = request.get_json()
    post_id = data.get("id")

    favorites = load_favorites()
    favorites = [f for f in favorites if f["id"] != post_id]
    save_favorites(favorites)

    return jsonify({"success": True})

@app.route("/save_delayed", methods=["POST"])
def save_delayed_post():
    data = request.get_json()
    post_text = data.get("post", "")
    title = data.get("title", "Без названия")
    publish_time = data.get("publish_time", "")
    user_scheduled = data.get("user_scheduled", False)

    if not post_text:
        return jsonify({"error": "Пустой пост"})

    # Если время не указано и это не пользовательская планировка - используем время по умолчанию (+1 час)
    if not publish_time:
        default_time = datetime.now() + timedelta(hours=1)
        publish_time = default_time.strftime("%Y-%m-%dT%H:%M")

    delayed = load_delayed()

    max_id = 0
    for d in delayed:
        if d.get("id", 0) > max_id:
            max_id = d["id"]

    new_delayed = {
        "id": max_id + 1,
        "title": title,
        "post": post_text,
        "publish_time": publish_time,
        "user_scheduled": user_scheduled,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    delayed.append(new_delayed)
    save_delayed(delayed)

    return jsonify({"success": True, "message": "Пост сохранен в отложенные"})

@app.route("/delete_delayed", methods=["POST"])
def delete_delayed():
    data = request.get_json()
    post_id = data.get("id")

    delayed = load_delayed()
    delayed = [d for d in delayed if d["id"] != post_id]
    save_delayed(delayed)

    return jsonify({"success": True})

@app.route("/clear_history", methods=["POST"])
def clear_history():
    save_history([])
    return jsonify({"success": True, "message": "История очищена"})

@app.route("/save_config", methods=["POST"])
def save_vk_config():
    data = request.get_json()
    vk_token = data.get("vk_token", "")
    vk_group_id = data.get("vk_group_id", "")

    config = load_config()
    config["VK_TOKEN"] = vk_token
    config["VK_GROUP_ID"] = vk_group_id
    save_config(config)

    global VK_TOKEN, VK_GROUP_ID
    VK_TOKEN = vk_token
    VK_GROUP_ID = vk_group_id

    return jsonify({"success": True, "message": "Настройки ВК сохранены!"})

@app.route("/publish_vk", methods=["POST"])
def publish_vk():
    data = request.get_json()
    post_text = data.get("post", "")
    publish_time = data.get("publish_time", "")
    publish_now = data.get("publish_now", False)

    if not post_text:
        return jsonify({"error": "Пустой пост"})

    if not VK_TOKEN or not VK_GROUP_ID:
        return jsonify({"need_config": True, "error": "Настройте доступ к ВК"})

    try:
        import requests

        params = {
            "access_token": VK_TOKEN,
            "owner_id": f"-{VK_GROUP_ID}",
            "from_group": 1,
            "message": post_text,
            "v": "5.131"
        }

        if not publish_now and publish_time:
            try:
                dt = datetime.strptime(publish_time, "%Y-%m-%dT%H:%M")
                # Проверка что время не в прошлом
                if dt <= datetime.now():
                    return jsonify({"error": "Время публикации должно быть в будущем"})
                params["publish_date"] = int(dt.timestamp())
            except:
                return jsonify({"error": "Неверный формат времени"})
        elif not publish_now and not publish_time:
            return jsonify({"error": "Укажите время для отложенной публикации"})

        response = requests.post("https://api.vk.com/method/wall.post", data=params)
        result = response.json()

        if "error" in result:
            return jsonify({"error": f"Ошибка ВК: {result['error']['error_msg']}"})

        if not publish_now and publish_time:
            return jsonify({"success": True, "message": "Пост будет опубликован в указанное время!"})
        else:
            return jsonify({"success": True, "message": "Пост опубликован в ВК!"})

    except Exception as e:
        return jsonify({"error": f"Ошибка: {str(e)}"})

# Запуск фонового потока для проверки отложенных постов
checker = threading.Thread(target=check_delayed_posts, daemon=True)
checker.start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(debug=debug, host='0.0.0.0', port=port)
