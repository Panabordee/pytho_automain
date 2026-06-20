import re
import struct
import binascii
import string

class AutoPwnTool:
    def __init__(self):
        self.running = True
        # Track components for the custom payload builder
        self.builder_queue = []
        self.builder_info = []

    def _do_math(self, h1, h2):
        n1, n2 = int(h1, 16), int(h2, 16)
        add_val, sub_val, xor_val = n1 + n2, abs(n1 - n2), n1 ^ n2
        
        print(f"\n[*] Auto-detected Hex Calculation for {hex(n1)} and {hex(n2)}")
        print(f"    [+] Add (+) : {hex(add_val).ljust(10)} | Base 10: {add_val}")
        print(f"    [-] Sub (-) : {hex(sub_val).ljust(10)} | Base 10: {sub_val}")
        print(f"    [^] XOR (^) : {hex(xor_val).ljust(10)} | Base 10: {xor_val}")

    def _generate_cyclic(self, length):
        res = ""
        chars = string.ascii_lowercase
        for a in chars:
            for b in chars:
                for c in chars:
                    for d in chars:
                        if len(res) >= length:
                            return res[:length]
                        res += a + b + c + d
        return res[:length]

    def _pack_address(self, ret_addr):
        """Helper to pack hex address to Little Endian bytes."""
        addr_int = int(ret_addr, 16)
        if addr_int <= 0xFFFFFFFF:
            return struct.pack("<I", addr_int), "32-bit"
        else:
            return struct.pack("<Q", addr_int), "64-bit"

    def _enter_builder_mode(self):
        """Interactive sub-shell to configure custom payloads layer by layer."""
        print("\n" + "="*20 + " Payload Builder Mode " + "="*20)
        print("Commands:")
        print("  junk <val> <len>  : Add padding (e.g., 'junk A 64' or 'junk 0x90 16')")
        print("  addr <hex>        : Add Little-Endian packed address (e.g., 'addr 0xdeadbeef')")
        print("  raw <hex_string>  : Add raw hex bytes/shellcode (e.g., 'raw 31c0b001bb00000000cd80')")
        print("  text <string>     : Add plain text string (e.g., 'text /bin/sh')")
        print("  show              : View current payload structure")
        print("  clear             : Clear current configuration")
        print("  build             : Compile and generate files/scripts")
        print("  exit              : Return to main menu")
        print("="*62)

        builder_active = True
        while builder_active:
            try:
                cmd_input = input("snowball@Snowflex payload-builder> ").strip()
                if not cmd_input: continue
                
                parts = cmd_input.split()
                base_cmd = parts[0].lower()

                if base_cmd == 'exit':
                    builder_active = False
                    print("[*] Exited Builder Mode.")
                
                elif base_cmd == 'clear':
                    self.builder_queue.clear()
                    self.builder_info.clear()
                    print("[*] Payload cleared.")

                elif base_cmd == 'show':
                    print("\n[*] Current Payload Layout:")
                    if not self.builder_queue:
                        print("    [Empty]")
                    else:
                        total_sz = 0
                        for idx, info in enumerate(self.builder_info):
                            sz = len(self.builder_queue[idx])
                            total_sz += sz
                            print(f"    [{idx}] {info.ljust(30)} ({sz} bytes)")
                        print(f"    Total Size: {total_sz} bytes")

                elif base_cmd == 'junk' and len(parts) == 3:
                    val, length = parts[1], int(parts[2])
                    if val.startswith("0x"):
                        byte_val = bytes([int(val, 16)]) * length
                    else:
                        byte_val = val[0].encode() * length
                    self.builder_queue.append(byte_val)
                    self.builder_info.append(f"Junk ({parts[1]} x {length})")
                    print(f"[+] Added {length} bytes of padding.")

                elif base_cmd == 'addr' and len(parts) == 2:
                    packed_bytes, arch = self._pack_address(parts[1])
                    self.builder_queue.append(packed_bytes)
                    self.builder_info.append(f"Address ({parts[1]} - {arch})")
                    print(f"[+] Added {arch} packed address.")

                elif base_cmd == 'raw' and len(parts) == 2:
                    cleaned_hex = re.sub(r'(0x|[\s,])', '', parts[1])
                    raw_bytes = binascii.unhexlify(cleaned_hex)
                    self.builder_queue.append(raw_bytes)
                    self.builder_info.append(f"Raw Hex / Shellcode")
                    print(f"[+] Added {len(raw_bytes)} bytes of raw hex.")

                elif base_cmd == 'text' and len(parts) >= 2:
                    text_str = cmd_input.split(' ', 1)[1]
                    self.builder_queue.append(text_str.encode())
                    self.builder_info.append(f"Text String ('{text_str}')")
                    print(f"[+] Added text string.")

                elif base_cmd == 'build':
                    if not self.builder_queue:
                        print("[-] Cannot build an empty payload.")
                        continue
                    
                    final_payload = b"".join(self.builder_queue)
                    hex_encoded = binascii.hexlify(final_payload).decode()
                    
                    # 1. Output to File
                    filename = "payload.bin"
                    with open(filename, "wb") as f:
                        f.write(final_payload)
                    print(f"\n[+] [FILE] Saved raw bytes to -> {filename} ({len(final_payload)} bytes)")

                    # 2. Output Python 1-Liner (Uses robust hex loading to prevent bash escape issues)
                    print(f"[+] [1-LINER] Python Command (Copy & Paste):")
                    print(f"    python3 -c \"import sys; sys.stdout.buffer.write(bytes.fromhex('{hex_encoded}'))\"")

                    # 3. Output Netcat Pwntools Script
                    nc_choice = input("\n[?] Do you want to generate a remote nc exploit script? (y/n): ").strip().lower()
                    if nc_choice == 'y':
                        ip = input("    Enter Target IP/Host: ").strip()
                        port = input("    Enter Target Port   : ").strip()
                        
                        script = f"""
# ==========================================
# Auto-Generated Pwntools Exploit Script
# ==========================================
from pwn import *
import binascii

HOST = '{ip}'
PORT = {port}

print(f"[*] Connecting to {{HOST}}:{{PORT}}...")
target = remote(HOST, PORT)

# Custom configured payload loaded from Hex
payload = bytes.fromhex('{hex_encoded}')

print(f"[*] Sending custom payload ({{len(payload)}} bytes)...")
target.sendline(payload)

target.interactive()
"""
                        print("\n[+] [NETCAT SCRIPT] Copy the code below:")
                        print(script)
                else:
                    print("[-] Unknown command or wrong arguments inside builder.")
            except Exception as e:
                print(f"[-] Builder Error: {e}")

    def _quick_payload(self, offset, ret_addr):
        """Standard quick payload generation."""
        packed, arch = self._pack_address(ret_addr)
        payload = (b"A" * offset) + packed
        hex_encoded = binascii.hexlify(payload).decode()
        
        with open("payload.bin", "wb") as f:
            f.write(payload)
            
        print(f"\n[+] Payload saved to file : payload.bin ({len(payload)} bytes)")
        print(f"[+] Python 1-Liner Command:")
        print(f"    python3 -c \"import sys; sys.stdout.buffer.write(bytes.fromhex('{hex_encoded}'))\"")

    def _try_hex_decode(self, data):
        cleaned = re.sub(r'(0x|[\s,])', '', data)
        if not cleaned or len(cleaned) % 2 != 0: return
        try:
            decoded = binascii.unhexlify(cleaned).decode('utf-8', errors='ignore')
            if decoded.strip():
                print(f"[>] Hex Decode   : {decoded}")
        except Exception:
            pass

    def _try_ascii_decode(self, data):
        nums = re.findall(r'\d+', data)
        if not nums: return
        try:
            decoded = ''.join(chr(int(n)) for n in nums if 0 <= int(n) <= 1114111)
            if decoded.strip():
                print(f"[>] ASCII Decode : {decoded}")
        except Exception:
            pass

    def analyze(self, raw_data):
        print("-" * 60)
        
        # Trigger Custom Config Builder
        if raw_data.lower() == "payload custom":
            self._enter_builder_mode()
            print("-" * 60)
            return

        # Quick Payload Mode
        if raw_data.lower().startswith("payload "):
            parts = raw_data.split()
            if len(parts) == 3:
                try:
                    self._quick_payload(int(parts[1]), parts[2])
                except ValueError:
                    print("[-] Error: Invalid format. Use: payload <offset> <address>")
            else:
                print("[-] Quick Payload: payload <offset> <address>")
                print("[-] Custom Payload: payload custom")
            print("-" * 60)
            return

        if raw_data.lower().startswith("cyclic "):
            parts = raw_data.split()
            if len(parts) == 2:
                try:
                    print(f"[*] Cyclic Pattern:\n    {self._generate_cyclic(int(parts[1]))}")
                except ValueError:
                    print("[-] Error: Length must be an integer.")
            print("-" * 60)
            return

        explicit_hex = re.findall(r'0x[0-9a-fA-F]+', raw_data)
        if len(explicit_hex) >= 2:
            self._do_math(explicit_hex[0], explicit_hex[1])
            print("-" * 60)
            return

        self._try_hex_decode(raw_data)
        self._try_ascii_decode(raw_data)
        print("-" * 60)

    def run(self):
        print("=== Ultimate AutoPwn Tool ===")
        print("Commands:")
        print("  payload custom       : Enter Interactive Payload Config Builder [NEW]")
        print("  payload <off> <addr> : Quick Payload Generation")
        print("  cyclic <len>         : Generate Cyclic Pattern")
        print("  [Or just paste Hex/ASCII/Math values directly]")
        print("Type 'exit' or 'q' to quit.\n")
        
        while self.running:
            try:
                cmd = input("snowball@Snowflex pwn> ").strip()
                if cmd.lower() in ['exit', 'q']:
                    print("[*] Shutting down...")
                    break
                if cmd:
                    self.analyze(cmd)
            except KeyboardInterrupt:
                print("\n[*] Interrupted. Exiting...")
                break

if __name__ == "__main__":
    tool = AutoPwnTool()
    tool.run()
