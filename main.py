import customtkinter as ctk
from app.models.database import init_db
from app.views.cadastroOS import mostrar_tela_cadastro
from app.views.busca import mostrar_tela_busca
init_db()
window = ctk.CTk()
window.title('SocorrOS')
window.geometry('600x700')
window.resizable(False, False)

ctk.FontManager.load_font("fonts/PlusJakartaSans-Bold.ttf")
ctk.FontManager.load_font("fonts/DMSans-Regular.ttf")
ctk.FontManager.load_font("fonts/DMSans-Bold.ttf")




mostrar_tela_cadastro(window)
# mostrar_tela_busca(window)
window.mainloop()