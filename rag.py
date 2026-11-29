from openai import OpenAI
from dotenv import load_dotenv
from retriever import load_documents, create_embedding
from similarity import cosine_similarity
import os

load_dotenv()

def main():
  client = OpenAI(
     base_url=os.getenv("BASE_URL"),
     api_key=os.getenv("API_KEY")
     )
  
  documents = load_documents()
  documents_embeddings = {}
  for filename, content in documents.items():
        documents_embeddings[filename] = create_embedding(content)

  print("="*40)
  print("         My AI Assistant with RAG")
  print("="*40)

  print("\nHello, I'm ready to help you.\n")
  print("Type 'quit' anytime to exit.\n")

  while True:
      user_input = input("\nYou (Ask a question or type 'quit' to exit): ")
      transformed_user_input = user_input.lower()

      if transformed_user_input == "quit":
        print("\nAI: Goodbye! Have a great day.")
        break

      question_embedding = create_embedding(transformed_user_input)

      best_score = -1
      best_document = None

      for filename, embedding in documents_embeddings.items():
          score = cosine_similarity(question_embedding, embedding)
          if score > best_score:
              best_score = score
              best_document = filename

      context = documents[best_document]
      prompt = f"""
      Answer the question using only the following information.
      Context: {context}
      Question: {transformed_user_input}
      """

      response = client.chat.completions.create(
          model=os.getenv("CHAT_MODEL"),
          messages=[
            {"role": "system", "content": "Answer only from the provided context."},
            {"role": "user", "content": prompt}
            ]
      )
      print(f"\nAI: {response.choices[0].message.content}")
    
if __name__ == "__main__":
    main()