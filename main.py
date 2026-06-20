import customtkinter as ctk
from src.ui_app import SecureStegoApp

def main():
    # Arayüz ayarları
    ctk.set_appearance_mode("Dark")  # Mod: "System", "Dark", "Light"
    ctk.set_default_color_theme("blue")  # Tema: "blue", "green", "dark-blue"

    # Ana pencereyi oluştur
    root = ctk.CTk()
    
    # Uygulamayı başlat
    app = SecureStegoApp(root)
    
    # Döngüyü çalıştır
    root.mainloop()

if __name__ == "__main__":
    main()