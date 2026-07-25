from openai import OpenAI

client = OpenAI(
    api_key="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",
    base_url="https://openrouter.ai/api/v1",
)

response = client.chat.completions.create(
    model="qwen/qwen3-coder",
    messages=[
        {"role": "user", "content": "Say hello"}
    ],
    max_tokens=100,
)

print(response.choices[0].message.content)
