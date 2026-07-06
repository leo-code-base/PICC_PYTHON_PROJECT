import re
def crypt_address(address:str):
    pattern = re.compile(r"[区县乡镇路街村]")
    match = pattern.search(address)
    if match:
        i = match.start()
        return address[:i+1] + '*'
    else:
        return address

def crypt_identify_number(identify_number:str):
    return identify_number[:10] + "*" * 6 + identify_number[16:]

if __name__ == '__main__':
    addr1 = '玉城街道长乐路三合村'
    print(crypt_address(addr1))