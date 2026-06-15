from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
import requests
from io import BytesIO
from PIL import Image
import numpy as np
from googletrans import Translator

# Импортируем модели
from tensorflow.keras.applications.vgg19 import (
    VGG19, 
    decode_predictions as vgg_decode, 
    preprocess_input as vgg_preprocess
)

from tensorflow.keras.applications.resnet50 import (
    ResNet50,
    preprocess_input as resnet_preprocess,
    decode_predictions as resnet_decode
)

from tensorflow.keras.preprocessing.image import img_to_array

app = FastAPI()

# Создаём переводчик
translator = Translator()

def translate_label(eng_label: str) -> str:
    """Переводит метку с английского на русский"""
    try:
        text = eng_label.replace('_', ' ')
        result = translator.translate(text, src='en', dest='ru')
        return result.text
    except Exception as e:
        print(f"Ошибка перевода '{eng_label}': {e}")
        return eng_label

# Загружаем модели ОДИН раз при запуске
print("Загружаю модели...")
vgg_model = VGG19(weights="imagenet")
resnet_model = ResNet50(weights="imagenet")
print("Модели загружены!")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/predict", response_class=HTMLResponse)
async def predict_image(
    request: Request, 
    image_url: str = Form(...),
    model_name: str = Form("vgg"),
    top_n: int = Form(3)  # НОВЫЙ ПАРАМЕТР: количество топ-предсказаний
):
    # Проверяем корректность top_n
    if top_n < 1:
        top_n = 1
    elif top_n > 100:  # Ограничиваем максимальное количество
        top_n = 100
    
    # 1. Скачиваем изображение
    try:
        response = requests.get(image_url)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))
    except Exception as e:
        return f"<h2>Ошибка: {e}</h2><a href='/'>Назад</a>"

    # 2. Подготовка изображения
    img = img.resize((224, 224))
    x = img_to_array(img)
    x = np.expand_dims(x, axis=0)
    
    results = ""
    
    # 3. ВЫБОР МОДЕЛИ
    if model_name == "vgg":
        x_vgg = vgg_preprocess(x.copy())
        preds = vgg_model.predict(x_vgg)
        top_preds = vgg_decode(preds, top=top_n)[0]
        
        results = f"""
        <h3>Результаты VGG19 (топ-{top_n}):</h3>
        <p><b>{translate_label(top_preds[0][1])}</b> (вероятность: {top_preds[0][2]:.2f})</p>
        <p>Топ-{top_n}:<br/>
        {'<br/>'.join([f'{i+1}. {translate_label(p[1])}: {p[2]:.2f}' for i, p in enumerate(top_preds)])}
        </p>
        """
        
    elif model_name == "resnet":
        x_resnet = resnet_preprocess(x.copy())
        preds = resnet_model.predict(x_resnet)
        top_preds = resnet_decode(preds, top=top_n)[0]
        
        results = f"""
        <h3>Результаты ResNet50 (топ-{top_n}):</h3>
        <p><b>{translate_label(top_preds[0][1])}</b> (вероятность: {top_preds[0][2]:.2f})</p>
        <p>Топ-{top_n}:<br/>
        {'<br/>'.join([f'{i+1}. {translate_label(p[1])}: {p[2]:.2f}' for i, p in enumerate(top_preds)])}
        </p>
        """
        
    elif model_name == "both":
        # VGG19
        x_vgg = vgg_preprocess(x.copy())
        preds_vgg = vgg_model.predict(x_vgg)
        top_vgg = vgg_decode(preds_vgg, top=top_n)[0]
        
        # ResNet50
        x_resnet = resnet_preprocess(x.copy())
        preds_resnet = resnet_model.predict(x_resnet)
        top_resnet = resnet_decode(preds_resnet, top=top_n)[0]
        
        results = f"""
        <h3>Результаты VGG19 (топ-{top_n}):</h3>
        <p><b>{translate_label(top_vgg[0][1])}</b> (вероятность: {top_vgg[0][2]:.2f})</p>
        <p>Топ-{top_n}:<br/>
        {'<br/>'.join([f'{i+1}. {translate_label(p[1])}: {p[2]:.2f}' for i, p in enumerate(top_vgg)])}
        </p>
        
        <h3>Результаты ResNet50 (топ-{top_n}):</h3>
        <p><b>{translate_label(top_resnet[0][1])}</b> (вероятность: {top_resnet[0][2]:.2f})</p>
        <p>Топ-{top_n}:<br/>
        {'<br/>'.join([f'{i+1}. {translate_label(p[1])}: {p[2]:.2f}' for i, p in enumerate(top_resnet)])}
        </p>
        """
    
    # 4. Формируем HTML ответ
    html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <title>Результат</title>
    </head>
    <body>
        <h2>Классификация изображения</h2>
        
        <form action="/predict" method="post">
            <label>Ссылка на изображение:</label><br/>
            <input type="text" name="image_url" value="{image_url}" size="50"/><br/><br/>
            
            <label>Количество топ-предсказаний (N):</label><br/>
            <input type="number" name="top_n" value="{top_n}" min="1" max="100" style="width: 80px;"><br/><br/>
            
            <label>Выберите модель:</label><br/>
            <input type="radio" name="model_name" value="vgg" {'checked' if model_name == 'vgg' else ''}>
            <label>VGG19</label><br/>
            <input type="radio" name="model_name" value="resnet" {'checked' if model_name == 'resnet' else ''}>
            <label>ResNet50</label><br/>
            <input type="radio" name="model_name" value="both" {'checked' if model_name == 'both' else ''}>
            <label>Обе модели</label><br/><br/>
            
            <button type="submit">Классифицировать</button>
        </form>
        
        <hr/>
        
        <h3>Изображение:</h3>
        <img src="{image_url}" style="max-width:400px;"/>
        
        {results}
        
        <p><a href="/">Вернуться на главную</a></p>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html)