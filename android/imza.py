"""Sezan Akademi – deterministik imza anahtarı.

Aynı şifre her zaman aynı anahtarı (ve aynı SHA256 parmak izini) üretir.
Böylece anahtar dosyası hiçbir yerde saklanmaz; sadece şifre GitHub
Secrets'ta (ANDROID_IMZA_SIFRE) durur. Şifre bu depoda YOKTUR.

Kullanım: python3 imza.py <çıktı.p12>   (şifre IMZA_SIFRE ortam değişkeninden)
"""
import datetime
import hashlib
import os
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID


class DRBG:
    """SHA-256 sayaç modu: tohumdan sınırsız, tekrarlanabilir bayt üretir."""

    def __init__(self, tohum: bytes):
        self.tohum, self.sayac = tohum, 0

    def bayt(self, n: int) -> bytes:
        out = b""
        while len(out) < n:
            out += hashlib.sha256(self.tohum + self.sayac.to_bytes(8, "big")).digest()
            self.sayac += 1
        return out[:n]

    def sayi(self, bit: int) -> int:
        return int.from_bytes(self.bayt(bit // 8), "big")


KUCUK_ASALLAR = [p for p in range(3, 2000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def asal_mi(n: int, r: DRBG, tur: int = 64) -> bool:
    if n < 2:
        return False
    for p in KUCUK_ASALLAR:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(tur):
        a = 2 + r.sayi(1024) % (n - 3)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def asal_uret(r: DRBG, bit: int, e: int) -> int:
    while True:
        p = r.sayi(bit) | (3 << (bit - 2)) | 1  # en üst 2 bit dolu, tek sayı
        if (p - 1) % e and asal_mi(p, r):
            return p


def anahtar(sifre: str):
    tohum = hashlib.scrypt(sifre.encode("utf-8"), salt=b"sezan-akademi-android-imza-v1",
                           n=2 ** 15, r=8, p=1, maxmem=64 * 1024 * 1024, dklen=32)
    r, e = DRBG(tohum), 65537
    while True:
        p, q = asal_uret(r, 1024, e), asal_uret(r, 1024, e)
        if p != q and (p * q).bit_length() == 2048:
            break
    if p < q:
        p, q = q, p
    n = p * q
    d = pow(e, -1, (p - 1) * (q - 1))
    pub = rsa.RSAPublicNumbers(e, n)
    priv = rsa.RSAPrivateNumbers(p, q, d, d % (p - 1), d % (q - 1), pow(q, -1, p), pub)
    return priv.private_key()


def main():
    sifre = os.environ.get("IMZA_SIFRE", "")
    if len(sifre) < 12:
        sys.exit("IMZA_SIFRE en az 12 karakter olmalı")
    k = anahtar(sifre)
    ad = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Sezan Akademi"),
                    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Sezan Akademi"),
                    x509.NameAttribute(NameOID.COUNTRY_NAME, "TR")])
    seri = int.from_bytes(hashlib.sha256(k.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).digest()[:16], "big") >> 1
    sert = (x509.CertificateBuilder().subject_name(ad).issuer_name(ad).public_key(k.public_key())
            .serial_number(seri)
            .not_valid_before(datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc))
            .not_valid_after(datetime.datetime(2076, 1, 1, tzinfo=datetime.timezone.utc))
            .sign(k, hashes.SHA256()))  # RSA PKCS#1 v1.5: deterministik imza
    p12 = pkcs12.serialize_key_and_certificates(b"sezan", k, sert, None,
                                                serialization.BestAvailableEncryption(sifre.encode("utf-8")))
    with open(sys.argv[1], "wb") as f:
        f.write(p12)
    print("SHA256:", ":".join(f"{b:02X}" for b in sert.fingerprint(hashes.SHA256())))


if __name__ == "__main__":
    main()
