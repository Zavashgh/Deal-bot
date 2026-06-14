import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()


def analyze_deals(listings):

    if not listings:
        return "No listings to analyze."
    
    json_listings = json.dumps(listings, indent=2, ensure_ascii=False)
    try:
        client = genai.Client(api_key=os.environ.get('GEMINI_API_KEY'))
        prompt = (
        "You are an expert electronics reseller assistant. Analyze the following Kijiji data "
        "provided in JSON format. For each item, perform the following evaluation:\n"
        "1. Confirm if it is related to technology/computers. If NOT, skip it entirely.\n"
        "2. Provide a very brief 1-sentence summary of the device specs/condition based on its description.\n"
        "3. Determine its estimated 'Brand New Retail Price' and its typical 'Used Market Value'.\n"
        "4. Calculate if the listing's price leaves enough margin to be worth buying and flipping.\n\n"
        "Respond in a brief, concise message using this layout for each tech item:\n"
        "📦 *[Item Title]*\n"
        "• 🕒 Posted: [Time Posted from data]\n"
        "• 📝 Device Info: [1-sentence summary of specs/condition]\n"
        "• 💰 Kijiji Price: [Price from data]\n"
        "• 🛍️ Est. New Price: $[Value]\n"
        "• ⚖️ Est. Used Value: $[Value]\n"
        "• 🚀 Worth Flipping?: [Yes/No + short reason]\n"
        "• 🔗 Link: [Link from data]\n\n"
        f"Data:\n{json_listings}"
        )
        response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Gemini API Error: {e}"



