class Assembler:
    def __init__(self, asm_code, mri, rri, ioi):
        self.__asm_code = asm_code
        self.__mri = mri
        self.__rri = rri
        self.__ioi = ioi
        self.__sym_table = {}
        self.__bin = {}
        self.__lc = 0

    def assemble(self):
        self.__first_pass()
        self.__second_pass()
        return self.__bin

    def __first_pass(self):
        self.__lc = 0
        for line in self.__asm_code:
            line = line.split('/')[0].strip()
            if not line:
                continue
            parts = line.split()
            label = None
            if ',' in parts[0]:
                label = parts[0].replace(',', '')
                parts = parts[1:]
            if not parts:
                continue
            instr = parts[0].upper()
            operand = parts[1] if len(parts) > 1 else None
            if label:
                if label in self.__sym_table:
                    raise ValueError(f"Duplicate label: {label}")
                self.__sym_table[label] = self.__lc
            if instr == "ORG":
                self.__lc = int(operand, 16)
            elif instr in ["HEX", "DEC"]:
                self.__lc += 1
            elif instr == "END":
                break
            else:
                self.__lc += 1

    def __second_pass(self):
        self.__bin = {}
        lc = 0
        for line in self.__asm_code:
            line = line.split('/')[0].strip()
            if not line:
                continue
            parts = line.split()
            if ',' in parts[0]:
                parts = parts[1:]
            if not parts:
                continue
            instr = parts[0].upper()
            operand = parts[1] if len(parts) > 1 else None
            indirect = '0'
            if len(parts) > 2 and parts[2].upper() == 'I':
                indirect = '1'
            if instr == "ORG":
                lc = int(operand, 16)
                continue
            elif instr == "HEX":
                value = int(operand, 16)
                self.__bin[self.__to_bin(lc, 12)] = self.__to_bin(value, 16)
            elif instr == "DEC":
                value = int(operand)
                self.__bin[self.__to_bin(lc, 12)] = self.__to_bin(value, 16)
            elif instr == "END":
                break
            else:
                if instr in self.__mri:
                    if operand is None or operand not in self.__sym_table:
                        raise ValueError(f"Undefined operand: {operand}")
                    addr_bin = self.__to_bin(self.__sym_table[operand], 12)
                    code = f"{indirect}{self.__mri[instr]}{addr_bin}"
                elif instr in self.__rri:
                    code = self.__rri[instr]
                elif instr in self.__ioi:
                    code = self.__ioi[instr]
                else:
                    raise ValueError(f"Unknown instruction: {instr}")
                self.__bin[self.__to_bin(lc, 12)] = code
            lc += 1

    def __to_bin(self, value, bits):
        return format(value if value >= 0 else (1 << bits) + value, f'0{bits}b')

    def get_symbol_table(self):
        return self.__sym_table

mri = {'AND':'000','ADD':'001','LDA':'010','STA':'011','BUN':'100','BSA':'101','ISZ':'110'}
rri = {'CLA':'0111100000000000','CLE':'0111010000000000','CMA':'0111001000000000','CME':'0111000100000000','CIR':'0111000010000000','CIL':'0111000001000000','INC':'0111000000100000','SPA':'0111000000010000','SNA':'0111000000001000','SZA':'0111000000000100','SZE':'0111000000000010','HLT':'0111000000000001'}
ioi = {'INP':'1111100000000000','OUT':'1111010000000000','SKI':'1111001000000000','SKO':'1111000100000000','ION':'1111000010000000','IOF':'1111000001000000'}

print("Enter your assembly code line by line. Type 'END' to finish input:")
asm_code = []
while True:
    line = input()
    if line.strip().upper() == "END":
        asm_code.append("END")
        break
    asm_code.append(line)

assembler = Assembler(asm_code, mri, rri, ioi)
binary_output = assembler.assemble()

print("\nSymbol Table (Labels with Addresses):")
for label, addr in assembler.get_symbol_table().items():
    print(f"{label} : {format(addr, '03X')}")

print("\nBinary Output:")
for addr in sorted(binary_output.keys()):
    print(f"{addr} : {binary_output[addr]}")

