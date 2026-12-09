
import requests

API_URL = "https://large-language-mode-llm-project.onrender.com/chat"

print("MEEK AI is ready!")
print("Type 'exit' to stop.\n")
print("we")
while True:
    inp = input("you: ")

    if inp.lower() == "exit":
        print("MEEK: Goodbye!")
        break

    try:
        response = requests.post(
            API_URL,
            json={
                "message": inp
            },
            timeout=120
        )

        if response.status_code == 200:
            data = response.json()

            print("MEEK:", data.get("response",
                  data.get("assistant", data)))

        else:
            print("Error:", response.status_code)
            print(response.text)

    except requests.exceptions.RequestException as e:
        print("Connection error:", e)
