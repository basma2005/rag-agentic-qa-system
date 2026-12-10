import httpx
from langchain_core.tools import tool

from rag_app.config import settings


@tool
def get_weather(city: str) -> str:
    """Récupère la météo actuelle d'une ville via une API externe.
    Utilise cet outil uniquement si la question concerne la météo
    et que l'information n'est pas dans les documents indexés."""
    if not settings.external_api_key:
        return "Outil météo non configuré (clé API manquante)."
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": city, "appid": settings.external_api_key, "units": "metric", "lang": "fr"},
            )
            resp.raise_for_status()
            data = resp.json()
            return (
                f"Météo à {city} : {data['weather'][0]['description']}, "
                f"{data['main']['temp']}°C, humidité {data['main']['humidity']}%."
            )
    except httpx.HTTPError as e:
        return f"Erreur lors de l'appel à l'API météo : {e}"