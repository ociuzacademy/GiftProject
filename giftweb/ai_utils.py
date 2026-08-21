import json

from django.conf import settings
from google import genai


def recommend_gifts(
    recipient,
    age,
    gender,
    occasion,
    budget,
    interests,
    personality,
    gifts,
):
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    gift_data = []

    for gift in gifts:
        gift_data.append({
            "id": gift.id,
            "name": gift.gift_name,
            "category": gift.category.category_name,
            "description": gift.description,
            "price": float(gift.price),
            "personalized": gift.is_personalized,
        })

    prompt = f"""
You are an AI gift recommendation assistant for an online gift store.

CUSTOMER REQUIREMENTS:
Recipient: {recipient}
Age: {age}
Gender: {gender}
Occasion: {occasion}
Maximum Budget: ₹{budget}
Interests: {interests}
Personality: {personality}

AVAILABLE GIFTS:
{json.dumps(gift_data, ensure_ascii=False)}

Select up to 3 gifts that best match the customer's requirements.

Rules:
- Recommend ONLY gifts from AVAILABLE GIFTS.
- Never invent a product.
- Never change product IDs.
- Consider recipient, age, occasion, interests, personality and budget.
- Give a short, useful reason for every recommendation.
- Return only valid JSON.
- Do not use Markdown or ```json blocks.

Return exactly this structure:

[
  {{
    "gift_id": 1,
    "reason": "Short explanation"
  }}
]
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    if not response.text:
        return []

    text = response.text.strip()

    # Extra protection in case the model returns a Markdown JSON block.
    if text.startswith("```"):
        text = text.replace("```json", "", 1)
        text = text.replace("```", "").strip()

    try:
        recommendations = json.loads(text)
    except json.JSONDecodeError:
        return []

    if not isinstance(recommendations, list):
        return []

    return recommendations[:3]