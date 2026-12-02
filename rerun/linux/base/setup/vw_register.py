#!/usr/bin/env python3
"""Registers one dummy account on the local Vaultwarden (127.0.0.1) without a browser. Dummy credentials only."""
import base64, hashlib, hmac, json, os, sys, urllib.request, urllib.error
from cryptography.hazmat.primitives import padding, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

base, email, password = sys.argv[1], sys.argv[2], sys.argv[3]
ITER = 600000
b64 = lambda b: base64.b64encode(b).decode()


def hkdf_expand(prk, info, n=32):
    return hmac.new(prk, info + b"\x01", hashlib.sha256).digest()[:n]


def encstr(data, enc, mac):
    iv = os.urandom(16)
    p = padding.PKCS7(128).padder()
    e = Cipher(algorithms.AES(enc), modes.CBC(iv)).encryptor()
    ct = e.update(p.update(data) + p.finalize()) + e.finalize()
    return f"2.{b64(iv)}|{b64(ct)}|{b64(hmac.new(mac, iv + ct, hashlib.sha256).digest())}"


mk = hashlib.pbkdf2_hmac("sha256", password.encode(), email.encode(), ITER, 32)
mph = b64(hashlib.pbkdf2_hmac("sha256", mk, password.encode(), 1, 32))
sym = os.urandom(64)
key = encstr(sym, hkdf_expand(mk, b"enc"), hkdf_expand(mk, b"mac"))
priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
pub = priv.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
pk8 = priv.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
body = {"email": email, "name": "fasb bench", "masterPasswordHash": mph, "masterPasswordHint": None, "key": key, "kdf": 0,
        "kdfIterations": ITER, "keys": {"publicKey": b64(pub), "encryptedPrivateKey": encstr(pk8, sym[:32], sym[32:])}}


def post(path, obj):
    r = urllib.request.Request(base + path, json.dumps(obj).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=20) as f:
            return f.status, f.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


st, txt = post("/identity/accounts/register", body)
print("register:", st, txt[:200])
if st != 200:
    st, tok = post("/identity/accounts/register/send-verification-email", {"email": email, "name": "fasb bench", "receiveMarketingEmails": False})
    print("send-verification-email:", st, tok[:40])
    tok = json.loads(tok) if tok.strip().startswith('"') else tok
    b2 = dict(body); b2["emailVerificationToken"] = tok
    b2.pop("name", None)
    st, txt = post("/identity/accounts/register/finish", b2)
    print("register/finish:", st, txt[:300])
sys.exit(0 if st == 200 else 1)
