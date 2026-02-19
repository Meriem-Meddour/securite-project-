from app import vigenere_encrypt,vigenere_decrypt
msg = "ANEMONE"
key = "2"
enc = vigenere_encrypt(msg,key)
print('Encrypted groups:', enc)
dec = vigenere_decrypt(enc,key)
print('Decrypted:', dec)