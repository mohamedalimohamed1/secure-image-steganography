import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from PIL import Image

# --- MOTORLARI İÇERİ ALIYORUZ ---
# (Make sure these files exist in your src folder)
from src.crypto_manager import CryptoManager
from src.stego_manager import StegoManager

class SecureStegoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("StegoCrypt Pro")
        self.root.geometry("900x700")
        
        # --- MOTORLARI BAŞLAT ---
        self.crypto_engine = CryptoManager()
        self.stego_engine = StegoManager()

        # --- ARAYÜZ YAPILANDIRMASI ---
        self.main_container = ctk.CTkFrame(root, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_view = ctk.CTkTabview(self.main_container, width=850, height=650)
        self.tab_view.pack(fill="both", expand=True)
        
        self.tab_view.configure(segmented_button_selected_color="#3B8ED0",
                                segmented_button_selected_hover_color="#36719F")

        self.tab_keys = self.tab_view.add(" 🔑 Anahtar Merkezi ")
        self.tab_encrypt = self.tab_view.add(" 🔒 Şifrele (Gönder) ")
        self.tab_decrypt = self.tab_view.add(" 🔓 Çöz (Al) ")

        self.setup_keys_tab()
        self.setup_encrypt_tab()
        self.setup_decrypt_tab()

    # --------------------------------------------------------------------------
    # YARDIMCI: KART OLUŞTURUCU
    # --------------------------------------------------------------------------
    def create_card(self, parent, title):
        card = ctk.CTkFrame(parent, fg_color=("#EBEBEB", "#2B2B2B"), corner_radius=15)
        card.pack(fill="x", pady=10, padx=10)
        
        if title:
            lbl = ctk.CTkLabel(card, text=title, font=("Roboto Medium", 14), text_color="gray")
            lbl.pack(anchor="w", padx=15, pady=(10, 0))
        return card

    # --------------------------------------------------------------------------
    # TAB 1: ANAHTAR MERKEZİ
    # --------------------------------------------------------------------------
    def setup_keys_tab(self):
        center_frame = ctk.CTkFrame(self.tab_keys, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(center_frame, text="🔐", font=("Arial", 60)).pack(pady=(0, 10))
        ctk.CTkLabel(center_frame, text="RSA Kimlik Kartı", font=("Roboto Medium", 24)).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            center_frame, 
            text="Güvenli iletişim için önce kendi anahtarlarınızı oluşturmalısınız.\nBu işlem sadece bir kez yapılır.",
            font=("Roboto", 14), text_color="gray", justify="center"
        ).pack(pady=(0, 30))

        btn_gen = ctk.CTkButton(
            center_frame, 
            text="Anahtarlarımı Oluştur",
            font=("Roboto Medium", 16),
            height=55, width=250,
            fg_color="#2CC985", hover_color="#229964",
            corner_radius=30,
            command=self.action_generate_keys
        )
        btn_gen.pack()

        self.lbl_status_keys = ctk.CTkLabel(center_frame, text="", font=("Roboto", 12))
        self.lbl_status_keys.pack(pady=15)

    # --------------------------------------------------------------------------
    # TAB 2: ŞİFRELEME
    # --------------------------------------------------------------------------
    def setup_encrypt_tab(self):
        self.tab_encrypt.columnconfigure(0, weight=3) 
        self.tab_encrypt.columnconfigure(1, weight=2) 
        self.tab_encrypt.rowconfigure(0, weight=1)

        # --- SOL PANEL ---
        left_panel = ctk.CTkFrame(self.tab_encrypt, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        card_msg = self.create_card(left_panel, "1. Gizli Mesajınız")
        self.txt_msg_input = ctk.CTkTextbox(card_msg, height=120, font=("Roboto", 14))
        self.txt_msg_input.pack(fill="x", padx=15, pady=10)

        card_files = self.create_card(left_panel, "2. Dosya Ayarları")
        
        self.btn_img_select = ctk.CTkButton(card_files, text="Resim Seç (Kapak)", fg_color="#3B8ED0", command=self.browse_image_encrypt)
        self.btn_img_select.pack(fill="x", padx=15, pady=5)
        self.lbl_img_path = ctk.CTkLabel(card_files, text="Seçilmedi", font=("Roboto", 11), text_color="gray")
        self.lbl_img_path.pack(pady=(0, 10))

        self.btn_pub_select = ctk.CTkButton(card_files, text="Alıcı Anahtarını Seç (Public)", fg_color="#555555", command=self.browse_pub_key)
        self.btn_pub_select.pack(fill="x", padx=15, pady=5)
        self.lbl_pub_path = ctk.CTkLabel(card_files, text="Seçilmedi", font=("Roboto", 11), text_color="gray")
        self.lbl_pub_path.pack(pady=(0, 10))

        btn_action = ctk.CTkButton(left_panel, text="ŞİFRELE VE KAYDET ➔", height=50, font=("Roboto Medium", 15), command=self.action_encrypt)
        btn_action.pack(fill="x", pady=20, padx=10)

        # --- SAĞ PANEL ---
        right_panel = ctk.CTkFrame(self.tab_encrypt, fg_color=("#EBEBEB", "#232323"), corner_radius=15)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=20)
        
        ctk.CTkLabel(right_panel, text="Resim Önizleme", font=("Roboto Medium", 14)).pack(pady=15)
        
        self.lbl_preview_encrypt = ctk.CTkLabel(right_panel, text="", text_color="gray")
        self.lbl_preview_encrypt.pack(expand=True)
        
        # FIX 1: Assign placeholder to self so we can destroy it later
        self.placeholder_encrypt = ctk.CTkLabel(right_panel, text="📸", font=("Arial", 40), text_color="#444")
        self.placeholder_encrypt.place(relx=0.5, rely=0.5, anchor="center")

    # --------------------------------------------------------------------------
    # TAB 3: ÇÖZME
    # --------------------------------------------------------------------------
    def setup_decrypt_tab(self):
        self.tab_decrypt.columnconfigure(0, weight=3)
        self.tab_decrypt.columnconfigure(1, weight=2)
        self.tab_decrypt.rowconfigure(0, weight=1)

        # --- SOL PANEL ---
        left_panel = ctk.CTkFrame(self.tab_decrypt, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        card_files = self.create_card(left_panel, "1. Gerekli Dosyalar")
        
        self.btn_stego_select = ctk.CTkButton(card_files, text="Şifreli Resmi Seç", fg_color="#3B8ED0", command=self.browse_image_decrypt)
        self.btn_stego_select.pack(fill="x", padx=15, pady=5)
        self.lbl_stego_path = ctk.CTkLabel(card_files, text="Seçilmedi", font=("Roboto", 11), text_color="gray")
        self.lbl_stego_path.pack(pady=(0, 10))

        self.btn_priv_select = ctk.CTkButton(card_files, text="Kendi Anahtarını Seç (Private)", fg_color="#555555", command=self.browse_priv_key)
        self.btn_priv_select.pack(fill="x", padx=15, pady=5)
        self.lbl_priv_path = ctk.CTkLabel(card_files, text="Seçilmedi", font=("Roboto", 11), text_color="gray")
        self.lbl_priv_path.pack(pady=(0, 10))

        card_out = self.create_card(left_panel, "3. Okunan Mesaj")
        self.txt_msg_output = ctk.CTkTextbox(card_out, height=150, font=("Roboto", 14), state="disabled", fg_color="transparent")
        self.txt_msg_output.pack(fill="x", padx=15, pady=10)

        btn_action = ctk.CTkButton(left_panel, text="ŞİFREYİ ÇÖZ 🔓", height=50, fg_color="#D35B58", hover_color="#C72C41", font=("Roboto Medium", 15), command=self.action_decrypt)
        btn_action.pack(fill="x", pady=20, padx=10, side="top")

        # --- SAĞ PANEL ---
        right_panel = ctk.CTkFrame(self.tab_decrypt, fg_color=("#EBEBEB", "#232323"), corner_radius=15)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=20)
        
        ctk.CTkLabel(right_panel, text="Gelen Resim", font=("Roboto Medium", 14)).pack(pady=15)
        
        self.lbl_preview_decrypt = ctk.CTkLabel(right_panel, text="")
        self.lbl_preview_decrypt.pack(expand=True)

        # FIX 2: Assign placeholder to self so we can destroy it later
        self.placeholder_decrypt = ctk.CTkLabel(right_panel, text="🖼️", font=("Arial", 40), text_color="#444")
        self.placeholder_decrypt.place(relx=0.5, rely=0.5, anchor="center")


    # --------------------------------------------------------------------------
    # GÖRSEL FONKSİYONLAR (DÜZELTİLDİ)
    # --------------------------------------------------------------------------
    def update_image_preview(self, image_path, label_widget):
        try:
            pil_image = Image.open(image_path)
            
            # Resmi kutuya sığacak şekilde orantılı ayarla
            base_width = 300
            w_percent = (base_width / float(pil_image.size[0]))
            h_size = int((float(pil_image.size[1]) * float(w_percent)))
            new_size = (base_width, h_size)
            
            # Eğer yükseklik çok fazlaysa yüksekliğe göre oranla
            if h_size > 400:
                base_height = 400
                h_percent = (base_height / float(pil_image.size[1]))
                w_size = int((float(pil_image.size[0]) * float(h_percent)))
                new_size = (w_size, base_height)

            my_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=new_size)
            
            # FIX 3: Garbage Collection Prevention
            label_widget.image = my_image 
            label_widget.configure(image=my_image, text="") 

            # FIX 4: Destroy the specific placeholder when an image is loaded
            if label_widget == self.lbl_preview_encrypt and hasattr(self, 'placeholder_encrypt'):
                self.placeholder_encrypt.destroy()
                del self.placeholder_encrypt # Remove reference
            
            elif label_widget == self.lbl_preview_decrypt and hasattr(self, 'placeholder_decrypt'):
                self.placeholder_decrypt.destroy()
                del self.placeholder_decrypt

        except Exception as e:
            print(f"Hata: {e}")
            messagebox.showerror("Hata", f"Resim yüklenemedi: {e}")

    # --------------------------------------------------------------------------
    # AKSİYONLAR VE DOSYA SEÇİMLERİ
    # --------------------------------------------------------------------------
    def browse_image_encrypt(self):
        f = filedialog.askopenfilename(filetypes=[("PNG", "*.png"), ("JPG", "*.jpg")])
        if f: 
            self.entry_img_path = f
            self.lbl_img_path.configure(text=os.path.basename(f))
            self.update_image_preview(f, self.lbl_preview_encrypt)

    def browse_pub_key(self):
        f = filedialog.askopenfilename(filetypes=[("PEM", "*.pem")])
        if f: 
            self.entry_pubkey_path = f
            self.lbl_pub_path.configure(text=os.path.basename(f), text_color="#2CC985")

    def browse_image_decrypt(self):
        f = filedialog.askopenfilename(filetypes=[("PNG", "*.png")])
        if f: 
            self.entry_stego_path = f
            self.lbl_stego_path.configure(text=os.path.basename(f))
            self.update_image_preview(f, self.lbl_preview_decrypt)

    def browse_priv_key(self):
        f = filedialog.askopenfilename(filetypes=[("PEM", "*.pem")])
        if f: 
            self.entry_privkey_path = f
            self.lbl_priv_path.configure(text=os.path.basename(f), text_color="#2CC985")

    def action_generate_keys(self):
        dialog = ctk.CTkInputDialog(text="Özel anahtar şifresi:", title="Güvenlik")
        pwd = dialog.get_input()
        if not pwd: return
        save_dir = filedialog.askdirectory()
        if save_dir:
            try:
                self.crypto_engine.generate_keys(save_dir, pwd)
                messagebox.showinfo("Başarılı", "Anahtarlar oluşturuldu!")
            except Exception as e: messagebox.showerror("Hata", str(e))

    def action_encrypt(self):
        if not hasattr(self, 'entry_img_path') or not hasattr(self, 'entry_pubkey_path'):
            messagebox.showwarning("Eksik", "Lütfen dosyaları seçin.")
            return
            
        msg = self.txt_msg_input.get("1.0", "end").strip()
        if not msg: messagebox.showwarning("Eksik", "Mesaj yazmalısınız."); return

        try:
            encrypted_payload = self.crypto_engine.encrypt_hybrid(msg, self.entry_pubkey_path)
            dir_name, file_name = os.path.split(self.entry_img_path)
            
            # Save as PNG to avoid compression loss
            output_filename = "secret_" + os.path.splitext(file_name)[0] + ".png"
            output_path = os.path.join(dir_name, output_filename)
            
            self.stego_engine.embed(self.entry_img_path, encrypted_payload, output_path)
            messagebox.showinfo("Başarılı", f"Dosya kaydedildi:\n{output_path}")
        except Exception as e: messagebox.showerror("Hata", str(e))

    def action_decrypt(self):
        if not hasattr(self, 'entry_stego_path') or not hasattr(self, 'entry_privkey_path'):
            messagebox.showwarning("Eksik", "Dosyaları seçin.")
            return

        dialog = ctk.CTkInputDialog(text="Anahtar Şifresi:", title="Doğrulama")
        pwd = dialog.get_input()
        if not pwd: return

        try:
            payload = self.stego_engine.extract(self.entry_stego_path)
            text = self.crypto_engine.decrypt_hybrid(payload, self.entry_privkey_path, pwd)
            
            self.txt_msg_output.configure(state="normal")
            self.txt_msg_output.delete("1.0", "end")
            self.txt_msg_output.insert("1.0", text)
            self.txt_msg_output.configure(state="disabled")
            messagebox.showinfo("Başarılı", "Mesaj çözüldü.")
        except Exception as e: messagebox.showerror("Hata", f"Hata: {e}\nŞifre yanlış veya veri bozuk.")