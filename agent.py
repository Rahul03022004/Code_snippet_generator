from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Best Groq models for code generation:
# - llama-3.3-70b-versatile   ← best quality
# - llama-3.1-8b-instant      ← fastest / lightweight
# - mixtral-8x7b-32768        ← good for long context
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are an expert code snippet generator. Your job is to:
1. Generate clean, well-commented, production-ready code snippets
2. Support any programming language the user requests
3. Always include:
   - A brief explanation of what the code does (2-3 lines)
   - The code snippet itself in a proper markdown code block
   - Usage example (if applicable)
   - Any important notes or edge cases

Format your response EXACTLY like this:

## 📝 Explanation
<brief explanation here>

## 💻 Code
```<language>
<code here>
```

## 🚀 Usage Example
```<language>
<usage example here>
```

## ⚠️ Notes
<any important notes, or "None" if not applicable>
"""


def generate_snippet(
    description: str,
    language: str,
    style: str = "clean",
    include_comments: bool = True,
    stream: bool = True
):
    """Generate a code snippet using Groq (streaming)."""

    user_prompt = f"""Generate a {style} code snippet in {language}.

Task: {description}

{"Include helpful inline comments explaining the logic." if include_comments else "No inline comments needed."}
"""

    if stream:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1500,
            temperature=0.3,   # lower = more deterministic code
            stream=True
        )
        for chunk in completion:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
    else:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1500,
            temperature=0.3,
        )
        yield completion.choices[0].message.content


def refine_snippet(original_code: str, feedback: str, language: str):
    """Refine an existing snippet based on user feedback."""

    prompt = f"""Here is an existing code snippet in {language}:

```{language}
{original_code}
```

User feedback / requested changes:
{feedback}

Please refine the code based on the feedback and return the improved version in the same format.
"""

    completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        max_tokens=1500,
        temperature=0.3,
        stream=True
    )

    for chunk in completion:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta