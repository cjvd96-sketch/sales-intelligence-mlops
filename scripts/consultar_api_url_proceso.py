"""Lee exclusivamente API_URL del bloque de entorno del proceso indicado."""
import ctypes
import json
import sys
from ctypes import wintypes

pid = int(sys.argv[1])
k = ctypes.WinDLL('kernel32', use_last_error=True)
n = ctypes.WinDLL('ntdll')
k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k.OpenProcess.restype = wintypes.HANDLE
k.ReadProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k.ReadProcessMemory.restype = wintypes.BOOL
h = k.OpenProcess(0x0410, False, pid)
if not h:
    raise ctypes.WinError(ctypes.get_last_error())

class PBI(ctypes.Structure):
    _fields_ = [('reserved',ctypes.c_void_p),('peb',ctypes.c_void_p),('r2',ctypes.c_void_p*2),('pid',ctypes.c_void_p),('parent',ctypes.c_void_p)]

def read(addr, size):
    b=ctypes.create_string_buffer(size); got=ctypes.c_size_t()
    if not k.ReadProcessMemory(h,addr,b,size,ctypes.byref(got)):
        raise ctypes.WinError(ctypes.get_last_error())
    return b.raw[:got.value]

def ptr(addr):
    return int.from_bytes(read(addr,8),'little')

try:
    info=PBI(); status=n.NtQueryInformationProcess(h,0,ctypes.byref(info),ctypes.sizeof(info),None)
    if status: raise OSError(f'NtQueryInformationProcess: {status}')
    params=ptr(info.peb+0x20); address=ptr(params+0x80)
    data=b''
    for i in range(0,1048576,2):
        pair=read(address+i,2); data+=pair
        if data.endswith(b'\x00\x00\x00\x00'): break
    entries=data.decode('utf-16-le').split('\0')
    found=[e.split('=',1)[1] for e in entries if e.upper().startswith('API_URL=')]
    print(json.dumps({'pid':pid,'API_URL_env':found[0] if found else None,'API_URL_env_present':bool(found)}))
finally:
    k.CloseHandle(h)
