# chat.py

from pipeline import ask


def main():
    print("=" * 50)
    print("   Flower Shop RAG Chatbot")
    print("   type 'quit' to exit")
    print("=" * 50)

    while True:
        # get user input
        question = input("\nYou: ").strip()

        # exit conditions
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        # skip empty input
        if not question:
            continue

        # run the pipeline
        response = ask(question)

        # show generated SQL (helpful for debugging)
        print(f"\nSQL: {response['sql']}")

        # show the answer
        print(f"\nBot: {response['answer']}")


if __name__ == "__main__":
    main()