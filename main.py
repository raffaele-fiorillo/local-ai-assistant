import sys
import ollama

def main():
    print("Welcome to your local AI Assistant!")
    print("Type 'exit' to quit the session.\n")
    
    # Keep a messages list to maintain conversation history
    messages = []
    
    while True:
        try:
            # Start an infinite loop that waits for user input with a "You: " prompt
            user_input = input("You: ")
            
            # If the user types "exit" print a goodbye message and quit
            if user_input.strip().lower() == "exit":
                print("Assistant: Goodbye! Have a great day!")
                break
            
            # Skip empty inputs
            if not user_input.strip():
                continue
                
            # Append the user message to the history with role "user"
            messages.append({"role": "user", "content": user_input})
            
            # Call ollama.chat() with model "llama3.2", the messages list, and stream=True
            try:
                response = ollama.chat(
                    model="llama3.2",
                    messages=messages,
                    stream=True
                )
                
                # Print "Assistant: " then stream the response character by character 
                print("Assistant: ", end="", flush=True)
                full_response = ""
                
                # Stream the response using print(chunk, end="", flush=True)
                for chunk_dict in response:
                    # Extract the text content from the chunk dictionary
                    chunk = chunk_dict.get("message", {}).get("content", "")
                    print(chunk, end="", flush=True)
                    full_response += chunk
                
                # Print a final newline after the stream finishes
                print()
                
                # After streaming is complete, append the full response to messages with role "assistant"
                messages.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                print(f"\nAn error occurred: {e}")
                print("Please verify that Ollama is running and you have run 'ollama run llama3.2'.")
                
        except KeyboardInterrupt:
            # Handle keyboard interrupt (Ctrl+C) gracefully
            print("\n\nSession interrupted by user. Goodbye!")
            
            sys.exit(0)

if __name__ == "__main__":
    main()
