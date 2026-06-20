def auto_detect_convert():
    user_input = input("Paste your Hex data: ").strip()
    print("\n--- Auto-Detection Results ---")

    strategies = [
        ("No spaces/commas (Continuous)", user_input.replace("0x", "").replace(" ", "").replace(",", "")),
        ("Comma separated", user_input.replace("0x", "").replace(" ", "")),
        ("Space separated", user_input.replace("0x", "").replace(",", ""))
    ]

    for label, cleaned in strategies:
        try:
            parts = [cleaned[i:i+2] for i in range(0, len(cleaned), 2)]
            plaintext = "".join([chr(int(h, 16)) for h in parts])
            
            print(f"[{label}]: {plaintext}")
        except:
            print(f"[{label}]: Failed to convert")

def main():
    print("=== Smart Auto-Detector ===")
    auto_detect_convert()

if __name__ == "__main__":
    main()
