from transformers import pipeline

# Modelo de emociones
emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    top_k=1
)

# Modelo de toxicidad
toxicity_model = pipeline(
    "text-classification",
    model="unitary/toxic-bert",
    top_k=1
)

def analizar_texto(texto):
    emocion = emotion_model(texto)[0][0]
    toxicidad = toxicity_model(texto)[0][0]

    return {
        "emocion": emocion["label"],
        "emocion_score": round(emocion["score"], 2),
        "toxicidad": toxicidad["label"],
        "toxicidad_score": round(toxicidad["score"], 2)
    }