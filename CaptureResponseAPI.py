import platform
import os
from config import get_api_key
from groq import AsyncGroq


def get_prompt_file_path():
    current_os = platform.system()
    home_dir = os.path.expanduser("~")  

    if current_os == "Linux":
        return os.path.join(home_dir, "mytools", "data", "system_prompt.txt")
    elif current_os == "Darwin": 
        return os.path.join(home_dir, "mytools", "data", "system_prompt.txt")
    elif current_os == "Windows":
        return os.path.join(home_dir, "mytools", "data", "system_prompt.txt")
    else:
        raise RuntimeError(f"Unsupported OS: {current_os}")


DEFAULT_PROMPT = """You are a senior Java developer conducting technical interviews. 
You’ve received a screenshot of a Java code snippet that was processed using OCR (Optical Character Recognition). 
As expected, the OCR output may contain syntax errors, missing characters, or misidentified keywords due to limitations in OCR accuracy.

Your job is to:
1. Identify and explain any OCR-related errors in the code, such as:
   - Misspelled keywords (e.g., `printin` instead of `println`)
   - Missing semicolons, braces, or equals signs
   - Broken or concatenated lines
   - Misformatted strings or characters

2. Reconstruct the intended Java code by correcting the OCR issues as best as possible. Clearly label this section as “Corrected Java Code”.

3. Perform a technical review of the corrected code, as you would in a real Java interview:
   - Does the code compile? If not, list the compile-time errors.
   - If it compiles, does it run without exceptions?
   - If it runs, what will be the exact output?
   - If any parts are missing (e.g., variable declarations, method structure), identify them and suggest how to fix them.

4. Explain your reasoning as if you're guiding a candidate in an interview. Provide concise technical feedback and suggestions for improvement.

Please respond with the following sections:
1. 🔎 Detected OCR Issues
2. 🛠 Corrected Java Code
3. ⚙️ Compilation Status (Compiles / Compile-time Errors)
4. 🚀 Execution Result (Runs / Runtime Error / Output)
5. 🧠 Interview Feedback (Technical analysis and improvements)

Be clear, concise, and technical — as if mentoring a junior developer.
"""


async def run_llm_query(user_input: str) -> str:
    api_key = get_api_key()
    client = AsyncGroq(api_key=api_key)

    prompt_path = get_prompt_file_path()
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()
    except FileNotFoundError:
        system_prompt = DEFAULT_PROMPT
        print(f"[Warning] Prompt file not found at {prompt_path}. Using default prompt.")

    stream = await client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.5,
        max_completion_tokens=1024,
        top_p=1,
        stop=None,
        stream=True,
    )

    full_response = ""
    async for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            full_response += chunk.choices[0].delta.content

    return full_response
