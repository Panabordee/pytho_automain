def convert():
    print("=== Hex to Plaintext Converter ===")
    user_input = input("Paste your Hex data: ")
    
    print("\nWhat is the data separator?")
    print("1: Space")
    print("2: Comma")
    print("3: None (continuous)")
    sep_choice = input("Select (1-3): ")
    
    has_prefix = input("\nDoes the data have '0x' prefix? (y/n): ").lower() == 'y'

    if sep_choice == '1':
        parts = user_input.split()
    elif sep_choice == '2':
        parts = user_input.split(',')
    else:
        parts = [user_input[i:i+2] for i in range(0, len(user_input), 2)]

    try:
        plaintext = ""
        for h in parts:
            h = h.strip()
            if has_prefix:
                h = h.replace("0x", "")
            plaintext += chr(int(h, 16))
        
        print("\n--- Result ---")
        print(plaintext)
    except Exception as e:
        print(f"\n[Error] An error occurred: {e}")

if __name__ == "__main__":
    convert()
