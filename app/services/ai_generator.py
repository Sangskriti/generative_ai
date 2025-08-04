# import os
# import openai
# from dotenv import load_dotenv
# load_dotenv()

# openai.api_key = os.getenv("OPENAI_API_KEY")

# def generate_website_content(business_type, industry):
#     prompt = f"Generate content for a {business_type} business in the {industry} industry. Include hero text, about section, and services."
#     response = openai.Completion.create(
#         engine="text-davinci-003",
#         prompt=prompt,
#         max_tokens=500
#     )
#     text = response.choices[0].text.strip()
#     return {
#         "title": f"{business_type} - {industry}",
#         "hero_text": text.split("\n")[0],
#         "about": text,
#         "services": ["Service 1", "Service 2", "Service 3"]
#     }


import os
import openai
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_website_content(business_type, industry):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # or "gpt-4" if you have access
            messages=[
                {"role": "system", "content": "You are a website content generator."},
                {"role": "user", "content": f"Generate homepage content for a {business_type} in the {industry} industry."}
            ]
        )
        content_text = response['choices'][0]['message']['content']

        return {
            "business_type": business_type,
            "industry": industry,
            "content": content_text
        }
    except Exception as e:
        return {"error": "AI generation failed", "details": str(e)}
