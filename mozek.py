from ollama import chat
import pyttsx3
from poslech import main as listen

# Inicializace TTS
engine = pyttsx3.init()

#kratkodoba pamet
conversation_history = []

#mody
STANDBY = "STANDBY"
ACTIVE = "ACTIVE"

conversation_state = STANDBY
# Funkce pro komunikaci s LLM

def ask_llm(question: str) -> str:

    # Ulozeni otazky do historie
    conversation_history.append({
        "role": "user",
        "content": question
    })

    # Predani cele historie LLM
    stream = chat(
        model="gemma4",
        messages=conversation_history,
        stream=True
    )

    odpoved = ""

    for chunk in stream:
        odpoved += chunk["message"]["content"]

    # Ulozeni odpovedi do historie
    conversation_history.append({
        "role": "assistant",
        "content": odpoved
    })

    # Omezeni kratkodobe pameti na 10 vymen
    if len(conversation_history) > 20:
        del conversation_history[:-20]
    return odpoved


# Hlavni smycka BMO
print("BMO spusten. Stav: STANDBY")

while True:

    # Hlasovy vstup podle aktualniho stavu
    if conversation_state == ACTIVE:
        command = listen(timeout_seconds=120)
    else:
        command = listen()

    # Automaticky navrat do STANDBY po timeoutu
    if command == "" and conversation_state == ACTIVE:
        conversation_history.clear()
        conversation_state = STANDBY

        print("Timeout 120 sekund.")
        print("Pamet vymazana. Stav: STANDBY")

        continue

    if command is None:
        print("Poslech prerusen. Ukoncuji BMO.")
        break

    if not command.strip():
        continue

    command = command.lower().strip()
    print(f"Rozpoznano: {command}")

    # Rezim STANDBY
    if conversation_state == STANDBY:

        if "hey bitch" in command:
            conversation_state = ACTIVE
            print("BMO aktivovan! Stav: ACTIVE")

            # Generovani uvodni odpovedi
            response = chat(
                model="gemma4",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are BMO, a friendly voice assistant. "
                            "The user has just activated you. "
                            "Respond naturally in English using one short sentence."
                        )
                    },
                    {
                        "role": "user",
                        "content": "Hey bitch!"
                    }
                ]
            )

            greeting = response.message.content or "I'm listening."

            # Prehrani uvodni odpovedi
            print(f"BMO: {greeting}")
            engine.say(greeting)
            engine.runAndWait()

        continue

    # Rezim ACTIVE
    if conversation_state == ACTIVE:

        # Ukonceni konverzace
        if ("goodbye bitch" in command
                or "stop listening" in command):

            conversation_history.clear()
            conversation_state = STANDBY

            print("Konverzace ukoncena.")
            print("Pamet vymazana. Stav: STANDBY")

            continue

        # Komunikace s LLM
        full_odpoved = ask_llm(command)
        print(f"Odpoved: {full_odpoved}")

        # Hlasova odpoved
        if full_odpoved:
            engine.say(full_odpoved)
            engine.runAndWait()

# Hlavni konverzacni smycka
while conversation_state == ACTIVE:

    # Ziskani hlasoveho vstupu
    full_otazka = listen()

    if full_otazka is None:
        print("Poslech prerusen.")
        break

    if not full_otazka.strip():
        continue

    print(f"Otazka: {full_otazka}")

    # Zpracovani otazky pomoci LLM
    full_odpoved = ask_llm(full_otazka)
    print(f"Odpoved: {full_odpoved}")

    # Hlasova odpoved
    if full_odpoved:
        engine.say(full_odpoved)
        engine.runAndWait()