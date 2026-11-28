import customtkinter as ctk
from app.views.cadastroOS import mostrar_tela_cadastro
from app.views.busca import mostrar_tela_busca

window = ctk.CTk()
window.title('SocorrOS')
window.geometry('600x700')
window.resizable(False, False)

ctk.FontManager.load_font("fonts/PlusJakartaSans-Bold.ttf")
ctk.FontManager.load_font("fonts/DMSans-Regular.ttf")
ctk.FontManager.load_font("fonts/DMSans-Bold.ttf")

listaDispositivos = []


mostrar_tela_cadastro(window, listaDispositivos)
# mostrar_tela_busca(window, listaDispositivos)
window.mainloop()