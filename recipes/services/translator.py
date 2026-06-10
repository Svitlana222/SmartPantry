from googletrans import Translator

translator = Translator()

def translate_to_en(text):
    try:
        result = translator.translate(text, src='uk', dest='en')
        return result.text
    except Exception as e:
        print("TRANSLATE ERROR:", e)
        return text  # fallback