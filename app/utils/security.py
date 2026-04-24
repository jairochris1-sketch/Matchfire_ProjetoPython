import re

# Lista de termos proibidos (Exemplos - você pode expandir esta lista)
PROHIBITED_WORDS = [
    "porn", "xxx", "sexo", "puta", "caralho", "vadi", "cacete", 
    "buceta", "pau", "penis", "vagina", "nude", "safad"
]

def contains_bad_words(text: str) -> bool:
    """Verifica se o texto contém palavras proibidas."""
    if not text:
        return False
    
    text = text.lower()
    for word in PROHIBITED_WORDS:
        # Busca a palavra como termo isolado ou parte de algo para ser mais rigoroso
        if re.search(rf"\b{word}\b", text) or word in text.replace(" ", ""):
            return True
    return False

def validate_profile_content(name: str, bio: str):
    """Valida nome e bio contra palavras impróprias."""
    if contains_bad_words(name):
        return False, "O nome contém termos impróprios."
    if contains_bad_words(bio):
        return False, "A descrição contém termos impróprios."
    return True, ""
