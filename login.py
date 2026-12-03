import os
import time

def loading():
    print("\nMemproses", end="")

    for i in range(3):
        time.sleep(0.5)
        print(".", end="", flush=True)

    print("\n")


def clearTerminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def register():
    print("|----------------------------------------------------------|")
    print("|          Register akun baru                              |")
    print("|----------------------------------------------------------|\n")
    regisusername = input("Masukkan nama orang tua: ")
    cekExit(regisusername)
    regispassword = input("Masukkan pin: ")
    cekExit(regispassword)
    


def login():
    print("|----------------------------------------------------------|")
    print("|          Login akun                                      |")
    print("|----------------------------------------------------------|\n")
    role = ["orangtua", "anak"]
    usernameQ = "orangtua"
    passwordQ = "orangtua123"

    username = input("Masukkan username: ")
    cekExit(username)
    password = input("Masukkan password: ")
    cekExit(password)

    if username == usernameQ and password == passwordQ:
        return True
    else:
        return False


def exitprojek():
    print("Terima kasih telah menggunakan sistem Anti-Candu")
    exit()

def cekExit(inputUser):
    if inputUser.lower() == "exit":
        exitprojek()

def greatings():
    print("|----------------------------------------------------------|")
    print("|          Selamat datang di sistem Anti-Candu             |")
    print("|----------------------------------------------------------|")
    print("|          Sistem ini dibuat untuk membantu orangtua       |")
    print("|          dalam mengontrol penggunaan gadget anak         |")
    print("|----------------------------------------------------------|")
    print("|          Role yang tersedia:                             |")
    print("|          - Orangtua                                      |")
    print("|          - Anak                                          |")
    print("|----------------------------------------------------------|")
    print("|          untuk keluar dari sistem ketik                  |")
    print("|          di inputan manapun:                             |")
    print("|-------------------------Exit-----------------------------|\n")
    print("Silahkan login dengan memasukkan username dan password anda")

greatings()

print("Apakah anda sudah memiliki akun? (y/n): ")
jawaban = input("Jawaban: ")
cekExit(jawaban)

loading()
clearTerminal()

if jawaban.lower() == "y":
    if login():
        loading()
        clearTerminal()
        print("Login berhasil")
    else:
        print("Login gagal, silahkan coba lagi")

elif jawaban.lower() == "n":
    register()