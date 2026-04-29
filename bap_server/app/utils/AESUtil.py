# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: AESUtil.py
@Software: PyCharm
@Time    : 2022/1/5 3:38 下午
"""
import base64
import json
from binascii import b2a_hex, a2b_hex

from Crypto.Cipher import AES


def add_to_16(value):
    while len(value) % 16 != 0:
        value += "\0"
    return str(value)


def pkcs7padding(text):
    """
    明文使用PKCS7填充
    """
    bs = 16
    length = len(text)
    bytes_length = len(text.encode("utf-8"))
    padding_size = length if (bytes_length == length) else bytes_length
    padding = bs - padding_size % bs
    padding_text = chr(padding) * padding
    return text + padding_text


def decrypt_oralce(text, key):
    aes = AES.new(key.encode("utf-8"), AES.MODE_ECB)
    # 优先逆向解密base64成bytes
    base64_decrypted = base64.decodebytes(text.encode(encoding="utf-8"))
    # 执行解密密并转码返回str
    decrypted_text = str(aes.decrypt(base64_decrypted), encoding="utf-8")
    return decrypted_text[: -ord(decrypted_text[-1])]


# 先bash64解密 拿出 iv和pwd
def aes_decode(text):
    obj = json.loads(base64.decodebytes(text.encode(encoding="utf-8")))
    return decrypt_oralce(obj["password"], obj["iv"])


if __name__ == "__main__":
    key = "tzErF3KDM503DwE4"
    # text = "GFTIVw0hYLRm1wc+vs0tEg=="
    text = "eyJwYXNzd29yZCI6IlVhblhteEVBdU14RzBqdklpYmhuUkE9PSIsIml2IjoiRVJtWXZVbGk1MTZubXU0eCJ9"
    aes_decode(text)
    # print(decrypt_oralce(text, key))
