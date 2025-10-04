from openai import OpenAI
client = OpenAI()

response = client.responses.create(
    model="gpt-4o-mini",
    input="Echo hello world if you're alive. Network test."
)

print(response.output_text)
