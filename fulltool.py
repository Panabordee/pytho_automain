import struct

def to_hex_list(text):
    return [hex(ord(c)) for c in text]

def from_hex_list(hex_str):
    # รองรับการรับค่าแบบ 0x11 0x22 หรือ 1122 หรือ 11,22
    clean = hex_str.replace("0x", "").replace(" ", "").replace(",", "")
    parts = [clean[i:i+2] for i in range(0, len(clean), 2)]
    return "".join([chr(int(h, 16)) for h in parts])

def swap_endian(hex_str, endian='little'):
    clean = hex_str.replace("0x", "").replace(" ", "").replace(",", "")
    # แยกทีละ byte
    byte_list = [clean[i:i+2] for i in range(0, len(clean), 2)]
    if endian == 'little':
        byte_list.reverse()
    return " ".join([f"0x{b}" for b in byte_list])

def create_payload(address, endian='little'):
    # รับค่า address เช่น 0x401169
    val = int(address, 16)
    # แพ็คเป็น 8 bytes (64-bit)
    if endian == 'little':
        packed = struct.pack('<Q', val)
    else:
        packed = struct.pack('>Q', val)
    return " ".join([hex(b) for b in packed])

def menu():
    while True:
        print("\n--- Hex Toolbox ---")
        print("1: Text to Hex List")
        print("2: Hex to Text")
        print("3: Swap Endianness (Big <-> Little)")
        print("4: Create Memory Payload (Address to Hex)")
        print("5: Exit")
        choice = input("Select: ")
        
        if choice == '1':
            txt = input("Enter text: ")
            print(to_hex_list(txt))
        elif choice == '2':
            h = input("Enter hex (e.g. 0x70 0x69): ")
            print(from_hex_list(h))
        elif choice == '3':
            h = input("Enter hex: ")
            e = input("Target (little/big): ")
            print(swap_endian(h, e))
        elif choice == '4':
            addr = input("Enter address (e.g. 0x401169): ")
            e = input("Endian (little/big): ")
            print(create_payload(addr, e))
        else:
            break

if __name__ == "__main__":
    menu()
