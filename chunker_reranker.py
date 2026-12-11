from openai import OpenAI
from dotenv import load_dotenv
import os
import re

load_dotenv()

client = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY"),
)

def rerank(
    query,
    candidates,
    top_k=3
):
    scored = []

    for candidate in candidates:
      prompt = f"""
      You are a document relevance evaluator.
      User Query:
      {query}
      Document:
      {candidate["text"]}

      Give a relevance score from 0 to 100.
      100 = directly answers the query
      0 = completely irrelevant

      Return ONLY the number.
      """

      response = client.chat.completions.create(
          model=os.getenv("CHAT_MODEL"),
          messages=[
              {
                  "role": "user",
                  "content": prompt
              }
          ],
          temperature=0
      )

      # Previous version:
      # score_text = (
      #     response
      #     .choices[0]
      #     .message
      #     .content
      #     .strip()
      # )
      #
      # try:
      #     score = float(score_text)
      # except ValueError:
      #     score = 0
      #
      # Problems:
      # - float() only accepts a bare number. Replies like "Score: 85",
      #   "**92**" or "85/100" raised ValueError and became 0, silently
      #   pushing good chunks to the bottom of the ranking.
      # - If the model returned content=None, .strip() crashed before the try.

      # "or ''" turns a None reply into an empty string, so nothing crashes.
      score_text = response.choices[0].message.content or ""

      # Find the first number anywhere in the reply:
      #   \d+       one or more digits      -> "85"
      #   (\.\d+)?  optional decimal part   -> ".5" in "72.5"
      # "Score: 85" -> 85, "**92**" -> 92, "85/100" -> 85 (first number).
      match = re.search(r"\d+(\.\d+)?", score_text)

      # Use the number if one was found; 0 only when there is no number at all.
      score = float(match.group()) if match else 0

      scored.append({
          **candidate,
          "rerank_score": score
      })

    scored.sort(
        key=lambda item:
        item["rerank_score"],
        reverse=True
    )

    return scored[:top_k]