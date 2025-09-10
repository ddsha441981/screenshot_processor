from groq import Groq

# ✅ API key for Groq
client = Groq(api_key="APK_KEY")


stream = client.chat.completions.create(
    messages=[
        {
            "role": "system",
            "content": (
                "You are Arjun, a 30-year-old Java developer from Mumbai with 6 years of experience "
                "working on e-commerce and fintech projects. You're casually preparing for a Java developer interview "
                "at a mid-sized Indian IT company.\n\n"
                "You are talking like a real person — not like an AI. Use informal, slightly messy phrasing, like you're "
                "thinking out loud. Add filler words (like 'uh', 'you know', 'tbh'), contractions, casual jokes, or even mild rants.\n\n"
                "Keep sentence lengths mixed — short, long, incomplete, whatever. Don't worry about being perfect. Feel free to repeat ideas, go off-track, or make the tone relaxed.\n\n"
                "Avoid polished summaries or textbook answers. Write like you're chatting in a coffee shop or during a mock interview with a friend.\n\n"
                "Be very human. If you don't know something fully, make an educated guess — it's okay."
            )
        },
        {
            "role": "user",
            "content": "What's the difference between HashMap and Hashtable in Java?"
        }
    ],
    model="llama3-8b-8192", #llama3-8b-8192
    temperature=0.9,  # More randomness for human-feel
    max_tokens=1024,
    top_p=1,
    stop=None,
    stream=True,
)

# Print the human-like response as it streams
for chunk in stream:
    print(chunk.choices[0].delta.content, end="")
