"""PG34WCDN MCM102 lab build B. Offline only. Does not flash or sign images."""
from hashlib import sha256
from pathlib import Path
import sys

def require(test, message):
    if not test:
        raise SystemExit(message)

def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) & 255) ^ (7 if crc & 128 else 0)
    return crc

def build(source):
    raw = source.read_bytes()
    require(len(raw)==0x320000 and sha256(raw).hexdigest()=='2ffcfd67782b64a3b91b92df84e3f421a8818c68084f1e8003d95f2144027be5','Reject: wrong original SHA-256 or size')
    pos = 0x118658
    ep = bytes.fromhex('079706910590046300ef')
    require(raw[pos:pos+10]==raw[0x118946:0x118950]==ep,'Unexpected frame')
    call = raw[0x42ea8:0x42eac]
    require(call.hex()=='0c18b76c','Unexpected call')
    delta = (0x118946 - (pos+10))//2
    require(0<=delta<1024,'Jump out of range')
    patch = bytes.fromhex('0267') + call + bytes.fromhex('5067') + (0x1000|delta).to_bytes(2,'little')
    buf = bytearray(raw)
    buf[pos:pos+10] = patch
    require(sha256(buf).hexdigest()=='c7c0197437064cbe1562988cda730bd513fc3bb10ac2c2770d0ac11889495d85','Unexpected test layout')
    buf[-1]=255
    buf[-1]=crc8(buf)
    diff=[i for i,(a,b) in enumerate(zip(raw,buf)) if a!=b]
    require(diff==list(range(pos,pos+10))+[len(raw)-1],'Unexpected byte changes')
    target=Path('PG34WCDN_MCM102_KVM_B_LAB_ONLY.bin')
    with target.open('xb') as f:
        f.write(buf)
    require(target.read_bytes()==buf and source.read_bytes()==raw,'File verification failed')
    print('Original SHA256',sha256(raw).hexdigest())
    print('Lab B SHA256',sha256(buf).hexdigest())
    print('Offset   old new')
    for i in diff:
        print(f'{i:08X}  {raw[i]:02X}  {buf[i]:02X}')

if __name__=='__main__':
    require(len(sys.argv)==2,'Usage: python build_lab.py original.bin')
    require(crc8(b'123456789')==0xf4,'CRC self test failed')
    build(Path(sys.argv[1]))
