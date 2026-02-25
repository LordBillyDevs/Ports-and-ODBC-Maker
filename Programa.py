import os
import subprocess
import sys
import ctypes
import winreg
import socket
import base64
from io import BytesIO
from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

def is_admin():
    """Verificar si el programa se ejecuta como administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Reiniciar el programa como administrador"""
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()

# Imagen 1: Logo MuOnline (base64)
MUONLINE_LOGO_BASE64 = """
iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAACXBIWXMAAAsTAAALEwEAmpwYAAAA
B3RJTUUH5wIHDCIz5JC5iwAAAB1pVFh0Q29tbWVudAAAAAAAQ3JlYXRlZCB3aXRoIEdJTVBkLmUH
AAABPUlEQVRYw+2XMQ6DMAxFfYCRivMvnKpSR3aqql5g5gZcAQ7QDVhY2DgCE2KDgZgQsJN8yZds
//i2YycppRQAYEE8wz4gA1KgAOoBKoFz3/4BxAnQAjXQAC1wA24D2gL3vv0DiBOgBWqgAVqgBW7A
bUBb4N63fwBxArRADTRAC7TADbgNaAvc+/YPIE6AFqiBBmiBFrgBtwFtgXvf/gHECdACNdAALdAC
N+A2oC1w79s/gDgBWqAGGqAFWuAG3Aa0Be59+wcQJ0AL1EADtEAL3IDbgLbAvW//AOIEaIEaaIAW
aIEbcBvQFrj37R9AnAAtUAMN0AItcANuA9oC9779A4gToAVqoAFaoAVuwG1AW+Det38AcQK0QA00
QAu0wA24DWgL3Pv2DyBOgBaogQZogRa4AbcBbYF73/4BxH8fQAMsG8vYpp6nAAAAAElFTkSuQmCC
"""

# Imagen 2: Logo BattleCore (base64)
BATTLECORE_LOGO_BASE64 = """
iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAACXBIWXMAAAsTAAALEwEAmpwYAAAA
B3RJTUUH5wIHDCMyYKC0gAAAAB1pVFh0Q29tbWVudAAAAAAAQ3JlYXRlZCB3aXRoIEdJTVBkLmUH
AAABO0lEQVRYw+2XMQ6DMAxFfYCRivMvnKpSR3aqql5g5gZcAQ7QDVhY2DgCE2KDgZgQsJN8yZds
//i2YycppRQAYEE8wz4gA1KgAOoBKoFz3/4BxAnQAjXQAC1wA24D2gL3vv0DiBOgBWqgAVqgBW7A
bUBb4N63fwBxArRADTRAC7TADbgNaAvc+/YPIE6AFqiBBmiBFrgBtwFtgXvf/gHECdACNdAALdAC
N+A2oC1w79s/gDgBWqAGGqAFWuAG3Aa0Be59+wcQJ0AL1EADtEAL3IDbgLbAvW//AOIEaIEaaIAW
aIEbcBvQFrj37R9AnAAtUAMN0AItcANuA9oC9779A4gToAVqoAFaoAVuwG1AW+Det38AcQK0QA00
QAu0wA24DWgL3Pv2DyBOgBaogQZogRa4AbcBbYF73/4BxAnQAjWwAZ4T8AC2m2jHZ01m6QAAAABJ
RU5ErkJggg==
"""

class ImageManager:
    @staticmethod
    def load_base64_image(base64_string):
        """Cargar imagen desde base64"""
        try:
            image_data = base64.b64decode(base64_string)
            image = Image.open(BytesIO(image_data))
            return ImageTk.PhotoImage(image)
        except:
            return None

class FirewallManager:
    @staticmethod
    def open_port(port, name):
        """Abrir un puerto en el firewall de Windows"""
        try:
            # Verificar si la regla ya existe
            check_cmd = f'netsh advfirewall firewall show rule name="{name}"'
            result = subprocess.run(check_cmd, shell=True, capture_output=True, text=True)

            if "No rules match" not in result.stdout:
                # Eliminar regla existente
                delete_cmd = f'netsh advfirewall firewall delete rule name="{name}"'
                subprocess.run(delete_cmd, shell=True, capture_output=True)

            # Crear nueva regla TCP
            command = f'netsh advfirewall firewall add rule name="{name}" dir=in action=allow protocol=TCP localport={port}'
            subprocess.run(command, shell=True, check=True, capture_output=True)

            return True
        except subprocess.CalledProcessError:
            return False

    @staticmethod
    def get_open_ports():
        """Obtener lista de puertos abiertos en el firewall"""
        try:
            command = 'netsh advfirewall firewall show rule name=all'
            result = subprocess.run(command, shell=True, capture_output=True, text=True, encoding='latin-1')

            ports = []
            lines = result.stdout.split('\n')

            for i, line in enumerate(lines):
                line_lower = line.lower()
                if 'localport' in line_lower:
                    parts = line.split(':')
                    if len(parts) > 1:
                        port_str = parts[1].strip()
                        if port_str.isdigit():
                            port = int(port_str)
                            if 1 <= port <= 65535:
                                ports.append(str(port))
            return ports
        except:
            return []

class SQLServerDetector:
    @staticmethod
    def get_sql_server_name():
        """Obtener el nombre del servidor SQL Server disponible"""
        servers = []

        # 1. Obtener nombre del equipo local
        computer_name = socket.gethostname()
        servers.append(computer_name)

        # 2. Opciones comunes para SQL Server local
        local_options = [
            computer_name,
            "localhost",
            ".",
            "(local)",
            "127.0.0.1",
            computer_name + "\\SQLEXPRESS",
            computer_name + "\\MSSQLSERVER",
            ".\\SQLEXPRESS",
            ".\\MSSQLSERVER"
        ]

        # 3. Buscar instancias en el registro
        try:
            reg_paths = [
                r"SOFTWARE\Microsoft\Microsoft SQL Server\Instance Names\SQL",
                r"SOFTWARE\Wow6432Node\Microsoft\Microsoft SQL Server\Instance Names\SQL"
            ]

            for reg_path in reg_paths:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
                    i = 0
                    while True:
                        try:
                            value_name, value_data, _ = winreg.EnumValue(key, i)
                            if value_data:
                                if value_data == "MSSQLSERVER":
                                    servers.append(computer_name)
                                    servers.append(".")
                                    servers.append("(local)")
                                else:
                                    servers.append(f"{computer_name}\\{value_data}")
                                    servers.append(f".\\{value_data}")
                                    servers.append(value_data)
                            i += 1
                        except WindowsError:
                            break
                    winreg.CloseKey(key)
                except WindowsError:
                    continue
        except:
            pass

        # 4. Eliminar duplicados y ordenar
        unique_servers = []
        for server in servers:
            if server and server not in unique_servers:
                unique_servers.append(server)

        final_servers = []
        for option in local_options:
            if option in unique_servers:
                final_servers.append(option)
                unique_servers.remove(option)

        final_servers.extend(unique_servers)
        return final_servers

    @staticmethod
    def test_sql_connection(server, username, password, timeout=5):
        """Probar conexión a SQL Server"""
        try:
            if not password:
                cmd = f'sqlcmd -S "{server}" -U "{username}" -Q "SELECT @@SERVERNAME" -t {timeout}'
            else:
                cmd = f'sqlcmd -S "{server}" -U "{username}" -P "{password}" -Q "SELECT @@SERVERNAME" -t {timeout}'

            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout+2)

            if result.returncode == 0:
                return True, "Conexión exitosa"
            else:
                error_msg = result.stderr
                if "Login failed" in error_msg:
                    return False, "Error de autenticación - Usuario/contraseña incorrectos"
                elif "Named Pipes Provider" in error_msg or "TCP Provider" in error_msg:
                    return False, "No se puede conectar al servidor - Verifique nombre/instancia"
                else:
                    return False, f"Error de conexión: {error_msg[:100]}"
        except subprocess.TimeoutExpired:
            return False, "Timeout - El servidor no responde"
        except Exception as e:
            return False, f"Error: {str(e)}"

class ODBCCreator:
    @staticmethod
    def create_odbc_32bit(dsn_name, server, database, username, password):
        """Crear DSN ODBC de 32 bits con autenticación SQL"""
        try:
            # Crear directorio temporal
            temp_dir = "C:\\temp"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)

            # Crear archivo .reg para importar
            reg_content = f'''Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\\SOFTWARE\\WOW6432Node\\ODBC\\ODBC.INI\\{dsn_name}]
"Driver"="C:\\\\Windows\\\\SysWOW64\\\\SQLSRV32.dll"
"Server"="{server}"
"Database"="{database}"
"LastUser"="{username}"
"Trusted_Connection"="No"
"Description"="DSN {dsn_name} para {database}"

[HKEY_LOCAL_MACHINE\\SOFTWARE\\WOW6432Node\\ODBC\\ODBC.INI\\ODBC Data Sources]
"{dsn_name}"="SQL Server"
'''

            # Guardar archivo .reg
            reg_file = os.path.join(temp_dir, f"{dsn_name}_32bit.reg")
            with open(reg_file, 'w', encoding='utf-8') as f:
                f.write(reg_content)

            # Importar registro
            import_cmd = f'reg import "{reg_file}"'
            result = subprocess.run(import_cmd, shell=True, capture_output=True, text=True)

            if result.returncode == 0:
                try:
                    os.remove(reg_file)
                except:
                    pass
                return True
            else:
                return False
        except:
            return False

    @staticmethod
    def create_odbc_64bit(dsn_name, server, database, username, password):
        """Crear DSN ODBC de 64 bits con autenticación SQL"""
        try:
            temp_dir = "C:\\temp"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)

            reg_content = f'''Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\\SOFTWARE\\ODBC\\ODBC.INI\\{dsn_name}]
"Driver"="C:\\\\Windows\\\\System32\\\\SQLSRV32.dll"
"Server"="{server}"
"Database"="{database}"
"LastUser"="{username}"
"Trusted_Connection"="No"
"Description"="DSN {dsn_name} para {database}"

[HKEY_LOCAL_MACHINE\\SOFTWARE\\ODBC\\ODBC.INI\\ODBC Data Sources]
"{dsn_name}"="SQL Server"
'''

            reg_file = os.path.join(temp_dir, f"{dsn_name}_64bit.reg")
            with open(reg_file, 'w', encoding='utf-8') as f:
                f.write(reg_content)

            import_cmd = f'reg import "{reg_file}"'
            result = subprocess.run(import_cmd, shell=True, capture_output=True, text=True)

            if result.returncode == 0:
                try:
                    os.remove(reg_file)
                except:
                    pass
                return True
            else:
                return False
        except:
            return False

class Application(Tk):
    def __init__(self):
        super().__init__()

        # Configuración de tema oscuro
        self.colors = {
            'bg_dark': "#1e3163",
            'bg_darker': '#16213e',
            'bg_medium': "#16213e",
            'bg_light': "#ff00dd",
            'accent': "#f85af0",
            'accent_light': "#ff0bc2",
            'text': "#05ecfd",
            'text_light': "#f700ff",
            'text_dark': "#FF00F2",
            'success': "#1100FF",
            'warning': '#2196F3',
            'error': '#2196F3',
            'info': '#2196F3',
            'border': "#ff00c8",
            'input_bg': '#2d3748',
            'button_bg': '#2d3748',
            'button_hover': '#3d4758',
            'tab_active': '#2d3748',
            'tab_inactive': '#1f2937'
        }

        # Configurar ventana principal
        self.title("Open Ports and ODBC Server - MuDevs - LordBilly")
        self.configure(bg=self.colors['bg_dark'])

        # Obtener resolución de pantalla y ajustar tamaño
        self.setup_window_size()

        # Cargar imágenes
        self.load_images()

        # Verificar permisos de administrador
        if not is_admin():
            messagebox.showwarning("Permisos requeridos",
                                 "Esta aplicación requiere permisos de administrador.\nSe reiniciará con permisos elevados.")
            run_as_admin()

        # Configurar estilo de ttk
        self.setup_styles()

        # Crear interfaz
        self.setup_ui()
        self.detect_sql_servers()

        # Configurar evento de redimensionamiento
        self.bind('<Configure>', self.on_window_resize)

    def setup_window_size(self):
        """Configurar tamaño de ventana según resolución"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Ajustar tamaño basado en resolución
        if screen_width >= 1920 and screen_height >= 1080:
            # Full HD o superior
            self.geometry("1200x800")
        elif screen_width >= 1366 and screen_height >= 768:
            # HD
            self.geometry("1000x700")
        else:
            # Resoluciones menores
            self.geometry("850x600")

        # Centrar ventana
        self.update_idletasks()
        x = (screen_width - self.winfo_width()) // 2
        y = (screen_height - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

        # Permitir redimensionamiento
        self.minsize(800, 600)
        self.resizable(True, True)

    def setup_styles(self):
        """Configurar estilos para ttk"""
        style = ttk.Style()

        # Configurar tema
        style.theme_use('clam')

        # Configurar Notebook (pestañas)
        style.configure('Custom.TNotebook',
                       background=self.colors['bg_darker'],
                       borderwidth=0)
        style.configure('Custom.TNotebook.Tab',
                       background=self.colors['tab_inactive'],
                       foreground=self.colors['text'],
                       padding=[15, 5],
                       borderwidth=0,
                       font=('Segoe UI', 10, 'bold'))
        style.map('Custom.TNotebook.Tab',
                 background=[('selected', self.colors['tab_active'])],
                 foreground=[('selected', self.colors['accent_light'])])

        # Configurar Combobox
        style.configure('Custom.TCombobox',
                       fieldbackground=self.colors['input_bg'],
                       background=self.colors['input_bg'],
                       foreground=self.colors['text'],
                       borderwidth=1,
                       relief='flat')
        style.map('Custom.TCombobox',
                 fieldbackground=[('readonly', self.colors['input_bg'])],
                 selectbackground=[('readonly', self.colors['bg_light'])])

        # Configurar Scrollbars
        style.configure('Custom.Vertical.TScrollbar',
                       background=self.colors['border'],
                       troughcolor=self.colors['bg_darker'],
                       borderwidth=0,
                       arrowsize=12)
        style.configure('Custom.Horizontal.TScrollbar',
                       background=self.colors['border'],
                       troughcolor=self.colors['bg_darker'],
                       borderwidth=0,
                       arrowsize=12)

    def load_images(self):
        """Cargar imágenes desde base64"""
        try:
            self.muonline_logo = ImageManager.load_base64_image(MUONLINE_LOGO_BASE64)
            self.battlecore_logo = ImageManager.load_base64_image(BATTLECORE_LOGO_BASE64)
        except:
            self.muonline_logo = None
            self.battlecore_logo = None

    def setup_ui(self):
        # Frame principal con scroll si es necesario
        main_container = Frame(self, bg=self.colors['bg_dark'])
        main_container.pack(fill=BOTH, expand=True)

        # Header
        self.setup_header(main_container)

        # Notebook (pestañas)
        self.setup_notebook(main_container)

        # Footer
        self.setup_footer(main_container)

    def setup_header(self, parent):
        """Configurar header con logos y título"""
        header_frame = Frame(parent, bg=self.colors['bg_darker'], height=100)
        header_frame.pack(fill=X, pady=(0, 10))
        header_frame.pack_propagate(False)

        # Contenido del header
        header_content = Frame(header_frame, bg=self.colors['bg_darker'])
        header_content.pack(fill=BOTH, expand=True, padx=20, pady=10)

        # Logo izquierdo
        if self.muonline_logo:
            logo_left = Label(header_content, image=self.muonline_logo, bg=self.colors['bg_darker'])
            logo_left.pack(side=LEFT, padx=10)

        # Título central
        title_frame = Frame(header_content, bg=self.colors['bg_darker'])
        title_frame.pack(side=LEFT, expand=True, fill=Y)

        Label(title_frame, text="LordBillyTools - MuDevs",
              font=("Segoe UI", 20, "bold"), fg=self.colors['accent'],
              bg=self.colors['bg_darker']).pack(pady=(5, 0))

        Label(title_frame, text="Open Ports and Create ODBC 32/64 Bits",
              font=("Segoe UI", 11), fg=self.colors['text_light'],
              bg=self.colors['bg_darker']).pack()

        # Logo derecho
        if self.battlecore_logo:
            logo_right = Label(header_content, image=self.battlecore_logo, bg=self.colors['bg_darker'])
            logo_right.pack(side=RIGHT, padx=10)

        # Separador
        separator = Frame(header_frame, height=2, bg=self.colors['accent'])
        separator.pack(fill=X, padx=20)

    def setup_notebook(self, parent):
        """Configurar notebook con pestañas"""
        notebook = ttk.Notebook(parent, style='Custom.TNotebook')
        notebook.pack(fill=BOTH, expand=True, padx=15, pady=(0, 15))

        # Pestaña 1: Firewall
        firewall_tab = Frame(notebook, bg=self.colors['bg_dark'])
        notebook.add(firewall_tab, text="🔥 FIREWALL")
        self.setup_firewall_tab(firewall_tab)

        # Pestaña 2: ODBC
        odbc_tab = Frame(notebook, bg=self.colors['bg_dark'])
        notebook.add(odbc_tab, text="🗄️ ODBC")
        self.setup_odbc_tab(odbc_tab)

        # Pestaña 3: Sistema
        system_tab = Frame(notebook, bg=self.colors['bg_dark'])
        notebook.add(system_tab, text="ℹ️ SISTEMA")
        self.setup_system_tab(system_tab)

    def setup_firewall_tab(self, parent):
        """Configurar pestaña de firewall"""
        # Frame principal con scroll
        main_frame = Frame(parent, bg=self.colors['bg_dark'])
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Título
        title_frame = Frame(main_frame, bg=self.colors['bg_dark'])
        title_frame.pack(fill=X, pady=(0, 15))

        Label(title_frame, text="🔥 GESTIÓN DE PUERTOS FIREWALL",
              font=("Segoe UI", 16, "bold"), fg=self.colors['text'],
              bg=self.colors['bg_dark']).pack()

        Label(title_frame, text="Configura los puertos necesarios para servidores MuOnline",
              font=("Segoe UI", 10), fg=self.colors['text_light'],
              bg=self.colors['bg_dark']).pack()

        # Sección: Puertos predefinidos
        predefined_frame = LabelFrame(main_frame,
                                    text="🎯 PUERTOS PREDEFINIDOS PARA MUONLINE",
                                    font=("Segoe UI", 11, "bold"),
                                    bg=self.colors['bg_medium'],
                                    fg=self.colors['text'],
                                    relief=FLAT,
                                    padx=15, pady=15)
        predefined_frame.pack(fill=X, pady=(0, 15))

        ports_mu = [
            ("44405", "ConnectServer", "🎮"),
            ("55901", "GameServer", "🔌"),
            ("55919", "GameServer Castle", "👥")
        ]

        self.port_vars = {}
        for port, desc, icon in ports_mu:
            frame = Frame(predefined_frame, bg=self.colors['bg_medium'])
            frame.pack(anchor=W, padx=10, pady=8)

            var = IntVar()
            chk = Checkbutton(frame, text="", variable=var,
                            bg=self.colors['bg_medium'],
                            fg=self.colors['text'],
                            selectcolor=self.colors['accent'],
                            activebackground=self.colors['bg_medium'],
                            activeforeground=self.colors['text'])
            chk.pack(side=LEFT, padx=5)

            Label(frame, text=f"{icon} Puerto {port}",
                  font=("Segoe UI", 10, "bold"),
                  fg=self.colors['text'],
                  bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

            Label(frame, text=f"- {desc}",
                  font=("Segoe UI", 9),
                  fg=self.colors['text_light'],
                  bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

            self.port_vars[port] = var

        # Botones de acción
        button_frame = Frame(predefined_frame, bg=self.colors['bg_medium'])
        button_frame.pack(pady=10)

        self.btn_open_selected = Button(button_frame,
                                       text="✅ ABRIR PUERTOS SELECCIONADOS",
                                       command=self.open_selected_ports,
                                       bg=self.colors['success'],
                                       fg=self.colors['text'],
                                       font=("Segoe UI", 10, "bold"),
                                       padx=15, pady=8,
                                       cursor='hand2',
                                       relief=FLAT,
                                       bd=0)
        self.btn_open_selected.pack(side=LEFT, padx=5)

        self.btn_open_all = Button(button_frame,
                                  text="🔓 ABRIR TODOS",
                                  command=self.open_all_ports,
                                  bg=self.colors['info'],
                                  fg=self.colors['text'],
                                  font=("Segoe UI", 10),
                                  padx=15, pady=8,
                                  cursor='hand2',
                                  relief=FLAT,
                                  bd=0)
        self.btn_open_all.pack(side=LEFT, padx=5)

        # Sección: Puerto manual
        manual_frame = LabelFrame(main_frame,
                                text="➕ AGREGAR PUERTO MANUALMENTE",
                                font=("Segoe UI", 11, "bold"),
                                bg=self.colors['bg_medium'],
                                fg=self.colors['text'],
                                relief=FLAT,
                                padx=15, pady=15)
        manual_frame.pack(fill=X, pady=(0, 15))

        input_frame = Frame(manual_frame, bg=self.colors['bg_medium'])
        input_frame.pack(pady=5)

        Label(input_frame, text="Número de Puerto:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

        self.custom_port = Entry(input_frame, width=15,
                                font=("Segoe UI", 10),
                                bg=self.colors['input_bg'],
                                fg=self.colors['text'],
                                insertbackground=self.colors['text'],
                                relief=FLAT,
                                bd=2)
        self.custom_port.pack(side=LEFT, padx=5)

        Label(input_frame, text="Descripción:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

        self.custom_desc = Entry(input_frame, width=40,
                                font=("Segoe UI", 10),
                                bg=self.colors['input_bg'],
                                fg=self.colors['text'],
                                insertbackground=self.colors['text'],
                                relief=FLAT,
                                bd=2)
        self.custom_desc.pack(side=LEFT, padx=5)

        self.btn_add_port = Button(input_frame,
                                  text="➕ AGREGAR",
                                  command=self.add_custom_port,
                                  bg=self.colors['warning'],
                                  fg=self.colors['text'],
                                  font=("Segoe UI", 10),
                                  padx=15, pady=5,
                                  cursor='hand2',
                                  relief=FLAT,
                                  bd=0)
        self.btn_add_port.pack(side=LEFT, padx=10)

        # Sección: Puertos abiertos
        status_frame = LabelFrame(main_frame,
                                text="📊 PUERTOS ACTUALMENTE ABIERTOS (TCP)",
                                font=("Segoe UI", 11, "bold"),
                                bg=self.colors['bg_medium'],
                                fg=self.colors['text'],
                                relief=FLAT,
                                padx=15, pady=15)
        status_frame.pack(fill=BOTH, expand=True)

        # Frame para lista con scroll
        list_container = Frame(status_frame, bg=self.colors['bg_medium'])
        list_container.pack(fill=BOTH, expand=True)

        # Scrollbar vertical
        scrollbar = Scrollbar(list_container,
                             bg=self.colors['border'],
                             troughcolor=self.colors['bg_darker'],
                             relief=FLAT)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Listbox
        self.ports_listbox = Listbox(list_container,
                                    height=12,
                                    yscrollcommand=scrollbar.set,
                                    font=("Consolas", 9),
                                    bg=self.colors['input_bg'],
                                    fg=self.colors['text'],
                                    selectbackground=self.colors['accent'],
                                    selectforeground=self.colors['text'],
                                    relief=FLAT,
                                    bd=0)
        self.ports_listbox.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=self.ports_listbox.yview)

        # Botón actualizar
        self.btn_update_ports = Button(status_frame,
                                      text="🔄 ACTUALIZAR LISTA",
                                      command=self.update_ports_list,
                                      bg=self.colors['border'],
                                      fg=self.colors['text'],
                                      font=("Segoe UI", 9),
                                      padx=10, pady=3,
                                      cursor='hand2',
                                      relief=FLAT,
                                      bd=0)
        self.btn_update_ports.pack(pady=5)

        # Actualizar lista inicial
        self.update_ports_list()

    def setup_odbc_tab(self, parent):
        """Configurar pestaña de ODBC"""
        # Frame principal
        main_frame = Frame(parent, bg=self.colors['bg_dark'])
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Título
        title_frame = Frame(main_frame, bg=self.colors['bg_dark'])
        title_frame.pack(fill=X, pady=(0, 15))

        Label(title_frame, text="🗄️ CONFIGURACIÓN ODBC",
              font=("Segoe UI", 16, "bold"), fg=self.colors['text'],
              bg=self.colors['bg_dark']).pack()

        Label(title_frame, text="Crea conexiones ODBC para bases de datos SQL Server",
              font=("Segoe UI", 10), fg=self.colors['text_light'],
              bg=self.colors['bg_dark']).pack()

        # Frame dividido
        left_frame = Frame(main_frame, bg=self.colors['bg_dark'])
        left_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 10))

        right_frame = Frame(main_frame, bg=self.colors['bg_dark'])
        right_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=(10, 0))

        # Configuración (izquierda)
        config_frame = LabelFrame(left_frame,
                                text="⚙️ PARÁMETROS DE CONEXIÓN",
                                font=("Segoe UI", 11, "bold"),
                                bg=self.colors['bg_medium'],
                                fg=self.colors['text'],
                                relief=FLAT,
                                padx=15, pady=15)
        config_frame.pack(fill=X, pady=(0, 15))

        # Servidor SQL
        Label(config_frame, text="🖥️ SERVIDOR SQL:",
              font=("Segoe UI", 10, "bold"),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).grid(row=0, column=0,
                                               sticky=W, padx=5, pady=10)

        server_frame = Frame(config_frame, bg=self.colors['bg_medium'])
        server_frame.grid(row=0, column=1, columnspan=2,
                         sticky=W, pady=10)

        self.sql_server = ttk.Combobox(server_frame, width=30,
                                      style='Custom.TCombobox',
                                      font=("Segoe UI", 10))
        self.sql_server.pack(side=LEFT, padx=5)

        self.btn_detect = Button(server_frame,
                                text="🔍 DETECTAR",
                                command=self.detect_sql_servers,
                                bg=self.colors['info'],
                                fg=self.colors['text'],
                                font=("Segoe UI", 9),
                                padx=10, pady=3,
                                cursor='hand2',
                                relief=FLAT,
                                bd=0)
        self.btn_detect.pack(side=LEFT, padx=5)

        self.btn_test = Button(server_frame,
                              text="🔄 PROBAR",
                              command=self.test_sql_connection,
                              bg=self.colors['success'],
                              fg=self.colors['text'],
                              font=("Segoe UI", 9),
                              padx=10, pady=3,
                              cursor='hand2',
                              relief=FLAT,
                              bd=0)
        self.btn_test.pack(side=LEFT, padx=5)

        # Base de datos
        Label(config_frame, text="🗃️ BASE DE DATOS:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).grid(row=1, column=0,
                                               sticky=W, padx=5, pady=10)

        self.db_type = ttk.Combobox(config_frame, width=33,
                                   style='Custom.TCombobox',
                                   font=("Segoe UI", 10),
                                   values=[
                                       "MuOnline"
                                   ])
        self.db_type.grid(row=1, column=1, columnspan=2,
                         sticky=W, padx=5, pady=10)
        self.db_type.set("MuOnline")

        # Nombre DSN
        Label(config_frame, text="🏷️ NOMBRE DSN:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).grid(row=2, column=0,
                                               sticky=W, padx=5, pady=10)

        self.dsn_name = Entry(config_frame, width=35,
                             font=("Segoe UI", 10),
                             bg=self.colors['input_bg'],
                             fg=self.colors['text'],
                             insertbackground=self.colors['text'],
                             relief=FLAT,
                             bd=2)
        self.dsn_name.grid(row=2, column=1, columnspan=2,
                          sticky=W, padx=5, pady=10)
        self.dsn_name.insert(0, "MuOnline_DSN")

        # Autenticación
        auth_frame = LabelFrame(config_frame,
                              text="🔐 AUTENTICACIÓN SQL SERVER",
                              font=("Segoe UI", 10, "bold"),
                              bg=self.colors['bg_medium'],
                              fg=self.colors['text'],
                              relief=FLAT,
                              padx=10, pady=10)
        auth_frame.grid(row=3, column=0, columnspan=3,
                       sticky=EW, padx=5, pady=10)

        auth_input = Frame(auth_frame, bg=self.colors['bg_medium'])
        auth_input.pack()

        Label(auth_input, text="👤 USUARIO:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

        self.sql_user = Entry(auth_input, width=20,
                             font=("Segoe UI", 10),
                             bg=self.colors['input_bg'],
                             fg=self.colors['text'],
                             insertbackground=self.colors['text'],
                             relief=FLAT,
                             bd=2)
        self.sql_user.pack(side=LEFT, padx=5)
        self.sql_user.insert(0, "sa")

        Label(auth_input, text="🔑 CONTRASEÑA:",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_medium']).pack(side=LEFT, padx=5)

        self.sql_pass = Entry(auth_input, width=20,
                             font=("Segoe UI", 10),
                             bg=self.colors['input_bg'],
                             fg=self.colors['text'],
                             show="*",
                             insertbackground=self.colors['text'],
                             relief=FLAT,
                             bd=2)
        self.sql_pass.pack(side=LEFT, padx=5)

        self.show_pass_var = IntVar()
        self.cb_show_pass = Checkbutton(auth_input,
                                       text="👁️ MOSTRAR",
                                       variable=self.show_pass_var,
                                       command=self.toggle_password_visibility,
                                       bg=self.colors['bg_medium'],
                                       fg=self.colors['text_light'],
                                       selectcolor=self.colors['accent'],
                                       activebackground=self.colors['bg_medium'],
                                       activeforeground=self.colors['text'],
                                       font=("Segoe UI", 9))
        self.cb_show_pass.pack(side=LEFT, padx=10)

        # Botones ODBC
        odbc_buttons = LabelFrame(left_frame,
                                 text="📁 CREAR ODBC",
                                 font=("Segoe UI", 11, "bold"),
                                 bg=self.colors['bg_medium'],
                                 fg=self.colors['text'],
                                 relief=FLAT,
                                 padx=15, pady=15)
        odbc_buttons.pack(fill=X, pady=10)

        btn_container = Frame(odbc_buttons, bg=self.colors['bg_medium'])
        btn_container.pack()

        self.btn_odbc32 = Button(btn_container,
                                text="📁 ODBC 32-BIT",
                                command=lambda: self.create_odbc(32),
                                bg=self.colors['warning'],
                                fg=self.colors['text'],
                                font=("Segoe UI", 10, "bold"),
                                padx=15, pady=10,
                                cursor='hand2',
                                relief=FLAT,
                                bd=0)
        self.btn_odbc32.pack(side=LEFT, padx=10, pady=5)

        self.btn_odbc64 = Button(btn_container,
                                text="📁 ODBC 64-BIT",
                                command=lambda: self.create_odbc(64),
                                bg=self.colors['info'],
                                fg=self.colors['text'],
                                font=("Segoe UI", 10, "bold"),
                                padx=15, pady=10,
                                cursor='hand2',
                                relief=FLAT,
                                bd=0)
        self.btn_odbc64.pack(side=LEFT, padx=10, pady=5)

        self.btn_odbcfull = Button(btn_container,
                                  text="📁 AMBOS ODBC",
                                  command=lambda: self.create_odbc("both"),
                                  bg=self.colors['error'],
                                  fg=self.colors['text'],
                                  font=("Segoe UI", 10, "bold"),
                                  padx=15, pady=10,
                                  cursor='hand2',
                                  relief=FLAT,
                                  bd=0)
        self.btn_odbcfull.pack(side=LEFT, padx=10, pady=5)

        # Información del servidor
        info_frame = LabelFrame(left_frame,
                              text="ℹ️ INFORMACIÓN DEL SERVIDOR",
                              font=("Segoe UI", 11, "bold"),
                              bg=self.colors['bg_medium'],
                              fg=self.colors['text'],
                              relief=FLAT,
                              padx=15, pady=15)
        info_frame.pack(fill=BOTH, expand=True)

        self.server_info_text = Text(info_frame, height=10, wrap=WORD,
                                    font=("Segoe UI", 9),
                                    bg=self.colors['input_bg'],
                                    fg=self.colors['text'],
                                    insertbackground=self.colors['text'],
                                    relief=FLAT,
                                    bd=0)
        self.server_info_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

        # Log (derecha)
        log_frame = LabelFrame(right_frame,
                              text="📝 LOG DE OPERACIONES",
                              font=("Segoe UI", 11, "bold"),
                              bg=self.colors['bg_medium'],
                              fg=self.colors['text'],
                              relief=FLAT,
                              padx=15, pady=15)
        log_frame.pack(fill=BOTH, expand=True)

        text_frame = Frame(log_frame, bg=self.colors['bg_medium'])
        text_frame.pack(fill=BOTH, expand=True)

        log_scroll = Scrollbar(text_frame,
                              bg=self.colors['border'],
                              troughcolor=self.colors['bg_darker'],
                              relief=FLAT)
        log_scroll.pack(side=RIGHT, fill=Y)

        self.log_text = Text(text_frame, height=25, wrap=WORD,
                            font=("Segoe UI", 9),
                            bg=self.colors['input_bg'],
                            fg=self.colors['text'],
                            insertbackground=self.colors['text'],
                            yscrollcommand=log_scroll.set,
                            relief=FLAT,
                            bd=0)
        self.log_text.pack(side=LEFT, fill=BOTH, expand=True)
        log_scroll.config(command=self.log_text.yview)

        # Configurar tags para colores
        self.log_text.tag_config("success", foreground=self.colors['success'])
        self.log_text.tag_config("error", foreground=self.colors['error'])
        self.log_text.tag_config("info", foreground=self.colors['info'])
        self.log_text.tag_config("warning", foreground=self.colors['warning'])

    def setup_system_tab(self, parent):
        """Configurar pestaña de información del sistema"""
        main_frame = Frame(parent, bg=self.colors['bg_dark'])
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Título
        title_frame = Frame(main_frame, bg=self.colors['bg_dark'])
        title_frame.pack(fill=X, pady=(0, 15))

        Label(title_frame, text="ℹ️ INFORMACIÓN DEL SISTEMA",
              font=("Segoe UI", 16, "bold"), fg=self.colors['text'],
              bg=self.colors['bg_dark']).pack()

        Label(title_frame, text="Detalles del sistema y configuración actual",
              font=("Segoe UI", 10), fg=self.colors['text_light'],
              bg=self.colors['bg_dark']).pack()

        # Frame para información
        info_frame = LabelFrame(main_frame,
                              text="💻 INFORMACIÓN DEL SISTEMA",
                              font=("Segoe UI", 11, "bold"),
                              bg=self.colors['bg_medium'],
                              fg=self.colors['text'],
                              relief=FLAT,
                              padx=15, pady=15)
        info_frame.pack(fill=BOTH, expand=True)

        # Text widget para información
        sys_text = Text(info_frame, height=20, wrap=WORD,
                       font=("Segoe UI", 10),
                       bg=self.colors['input_bg'],
                       fg=self.colors['text'],
                       insertbackground=self.colors['text'],
                       relief=FLAT,
                       bd=0)
        sys_text.pack(fill=BOTH, expand=True, padx=5, pady=5)

        try:
            info_lines = []

            # Nombre del equipo
            computer_name = socket.gethostname()
            info_lines.append("🔹 💻 NOMBRE DEL EQUIPO")
            info_lines.append(f"   {computer_name}\n")

            # Sistema operativo
            result = subprocess.run('systeminfo | findstr /B /C:"OS Name"',
                                  shell=True, capture_output=True, text=True, encoding='latin-1')
            if result.stdout:
                info_lines.append("🔹 🪟 SISTEMA OPERATIVO")
                info_lines.append(f"   {result.stdout.strip()}\n")

            # Arquitectura
            result = subprocess.run('wmic os get osarchitecture',
                                  shell=True, capture_output=True, text=True)
            lines = result.stdout.split('\n')
            if len(lines) > 1 and lines[1].strip():
                info_lines.append("🔹 🏗️ ARQUITECTURA")
                info_lines.append(f"   {lines[1].strip()}\n")

            # Memoria RAM
            result = subprocess.run('wmic computersystem get totalphysicalmemory',
                                  shell=True, capture_output=True, text=True)
            lines = result.stdout.split('\n')
            if len(lines) > 1 and lines[1].strip():
                mem_bytes = int(lines[1].strip())
                mem_gb = mem_bytes / (1024**3)
                info_lines.append("🔹 💾 MEMORIA RAM")
                info_lines.append(f"   {mem_gb:.1f} GB\n")

            # Direcciones IP
            result = subprocess.run('ipconfig | findstr /i "IPv4"',
                                  shell=True, capture_output=True, text=True)
            if result.stdout:
                info_lines.append("🔹 🌐 DIRECCIONES IP")
                ips = result.stdout.strip().split('\n')
                for ip in ips[:3]:
                    if ip.strip():
                        info_lines.append(f"   {ip.strip()}")

            sys_text.insert(END, "\n".join(info_lines))
            sys_text.config(state=DISABLED)

        except:
            sys_text.insert(END, "❌ Error al obtener información del sistema")
            sys_text.config(state=DISABLED)

    def setup_footer(self, parent):
        """Configurar footer"""
        footer_frame = Frame(parent, bg=self.colors['bg_darker'], height=40)
        footer_frame.pack(fill=X, pady=(10, 0))
        footer_frame.pack_propagate(False)

        # Separador
        separator = Frame(footer_frame, height=2, bg=self.colors['accent'])
        separator.pack(fill=X, padx=20)

        # Contenido del footer
        footer_content = Frame(footer_frame, bg=self.colors['bg_darker'])
        footer_content.pack(fill=BOTH, expand=True, padx=20, pady=5)

        Label(footer_content,
              text="© 2026 MuOnline LordBillyTools",
              font=("Segoe UI", 9),
              fg=self.colors['text_light'],
              bg=self.colors['bg_darker']).pack(side=LEFT)

        Label(footer_content,
              text="🔒 EJECUTAR COMO ADMINISTRADOR",
              font=("Segoe UI", 9, "bold"),
              fg=self.colors['accent_light'],
              bg=self.colors['bg_darker']).pack(side=RIGHT)

    def on_window_resize(self, event):
        """Manejar redimensionamiento de ventana"""
        # Aquí puedes agregar lógica para ajustar elementos
        # cuando la ventana cambie de tamaño
        pass

    def toggle_password_visibility(self):
        """Mostrar/ocultar contraseña"""
        if self.show_pass_var.get() == 1:
            self.sql_pass.config(show="")
        else:
            self.sql_pass.config(show="*")

    def detect_sql_servers(self):
        """Detectar servidores SQL disponibles"""
        self.log("🔍 Detectando servidores SQL Server...", "info")

        servers = SQLServerDetector.get_sql_server_name()

        if servers:
            self.sql_server['values'] = servers
            self.sql_server.set(servers[0])

            # Mostrar información
            self.server_info_text.delete(1.0, END)
            self.server_info_text.insert(END, "📊 SERVIDORES SQL DETECTADOS:\n\n")
            self.server_info_text.insert(END, "Recomendados:\n")

            for i, server in enumerate(servers[:3]):
                self.server_info_text.insert(END, f"  {i+1}. {server}\n")

            if len(servers) > 3:
                self.server_info_text.insert(END, f"\nOtros disponibles ({len(servers)-3} más):\n")
                for i, server in enumerate(servers[3:7], 4):
                    self.server_info_text.insert(END, f"  {i}. {server}\n")

            self.log(f"✅ Detectados {len(servers)} servidores SQL", "success")
        else:
            self.log("⚠️ No se detectaron servidores SQL", "warning")
            messagebox.showwarning("SQL Server",
                                 "No se detectaron servidores SQL.\n"
                                 "Asegúrese de tener SQL Server instalado y en ejecución.")

    def test_sql_connection(self):
        """Probar conexión al servidor SQL"""
        server = self.sql_server.get()
        username = self.sql_user.get()
        password = self.sql_pass.get()

        if not server:
            messagebox.showerror("Error", "Seleccione un servidor SQL")
            return

        if not username:
            messagebox.showerror("Error", "Ingrese el usuario de SQL Server")
            return

        self.log(f"🔌 Probando conexión a {server}...", "info")

        progress = Toplevel(self)
        progress.title("Probando conexión...")
        progress.geometry("300x100")
        progress.configure(bg=self.colors['bg_dark'])
        progress.transient(self)
        progress.grab_set()

        Label(progress, text="🔍 Probando conexión SQL Server...",
              font=("Segoe UI", 10),
              fg=self.colors['text'],
              bg=self.colors['bg_dark']).pack(pady=20)
        progress.update()

        try:
            success, message = SQLServerDetector.test_sql_connection(server, username, password)
            progress.destroy()

            if success:
                self.log(f"✅ {message}", "success")
                messagebox.showinfo("✅ Conexión Exitosa",
                                  f"Conexión establecida correctamente\n\n"
                                  f"🖥️ Servidor: {server}\n"
                                  f"👤 Usuario: {username}")
            else:
                self.log(f"❌ {message}", "error")
                messagebox.showerror("❌ Error de Conexión",
                                   f"No se pudo conectar al servidor\n\n"
                                   f"🖥️ Servidor: {server}\n"
                                   f"📋 Error: {message}")
        except Exception as e:
            progress.destroy()
            self.log(f"❌ Error en testeo: {str(e)}", "error")
            messagebox.showerror("❌ Error", f"Error en testeo: {str(e)}")

    def open_selected_ports(self):
        """Abrir los puertos seleccionados"""
        opened = []
        failed = []

        for port, var in self.port_vars.items():
            if var.get() == 1:
                self.log(f"🔓 Abriendo puerto {port}...", "info")
                if FirewallManager.open_port(port, f"MuDevs_Port_{port}"):
                    opened.append(port)
                    self.log(f"✅ Puerto {port} abierto correctamente", "success")
                else:
                    failed.append(port)
                    self.log(f"❌ Error al abrir puerto {port}", "error")

        if opened:
            messagebox.showinfo("✅ Éxito", f"Puertos abiertos exitosamente:\n{', '.join(opened)}")

        if failed:
            messagebox.showerror("❌ Error", f"No se pudieron abrir los puertos:\n{', '.join(failed)}")

        self.update_ports_list()

    def open_all_ports(self):
        """Abrir todos los puertos de MuOnline"""
        for var in self.port_vars.values():
            var.set(1)
        self.open_selected_ports()

    def add_custom_port(self):
        """Agregar un puerto manualmente"""
        port = self.custom_port.get().strip()
        desc = self.custom_desc.get().strip()

        if not port:
            messagebox.showerror("❌ Error", "Ingrese un número de puerto")
            return

        if not port.isdigit():
            messagebox.showerror("❌ Error", "El puerto debe ser un número válido")
            return

        port_int = int(port)
        if port_int < 1 or port_int > 65535:
            messagebox.showerror("❌ Error", "El puerto debe estar entre 1 y 65535")
            return

        if not desc:
            desc = f"Puerto personalizado {port}"

        self.log(f"🔓 Abriendo puerto personalizado {port}...", "info")

        if FirewallManager.open_port(port, desc):
            self.log(f"✅ Puerto {port} abierto: {desc}", "success")
            messagebox.showinfo("✅ Éxito", f"Puerto {port} abierto correctamente")
            self.custom_port.delete(0, END)
            self.custom_desc.delete(0, END)
            self.update_ports_list()
        else:
            self.log(f"❌ Error al abrir puerto {port}", "error")
            messagebox.showerror("❌ Error", f"No se pudo abrir el puerto {port}")

    def update_ports_list(self):
        """Actualizar lista de puertos abiertos"""
        self.ports_listbox.delete(0, END)
        ports = FirewallManager.get_open_ports()

        if ports:
            valid_ports = []
            for port in ports:
                if port.isdigit():
                    port_int = int(port)
                    if 1 <= port_int <= 65535:
                        valid_ports.append(port)

            if valid_ports:
                mu_ports = []
                other_ports = []
                mu_port_numbers = ['44405', '55901', '55919']

                for port in valid_ports:
                    if port in mu_port_numbers:
                        mu_ports.append(port)
                    else:
                        other_ports.append(port)

                if mu_ports:
                    self.ports_listbox.insert(END, "🎯 PUERTOS MUONLINE")
                    for port in sorted(mu_ports, key=int):
                        self.ports_listbox.insert(END, f"  🔸 TCP {port}")

                if other_ports:
                    if mu_ports:
                        self.ports_listbox.insert(END, "")
                    self.ports_listbox.insert(END, "📊 OTROS PUERTOS")
                    for port in sorted(other_ports, key=int):
                        self.ports_listbox.insert(END, f"  🔹 TCP {port}")

                self.ports_listbox.insert(END, f"\n📈 Total: {len(valid_ports)} puertos TCP abiertos")
            else:
                self.ports_listbox.insert(END, "⚠️ No se encontraron puertos TCP válidos abiertos")
        else:
            self.ports_listbox.insert(END, "⚠️ No se encontraron puertos TCP abiertos")

    def create_odbc(self, bitness):
        """Crear ODBC según la arquitectura especificada"""
        server = self.sql_server.get()
        if not server:
            messagebox.showerror("❌ Error", "Seleccione un servidor SQL")
            return

        if not self.dsn_name.get():
            messagebox.showerror("❌ Error", "Ingrese un nombre para el DSN")
            return

        if not self.sql_user.get():
            messagebox.showerror("❌ Error", "Ingrese el usuario de SQL Server")
            return

        db_name = self.db_type.get()
        dsn_name = self.dsn_name.get()
        username = self.sql_user.get()
        password = self.sql_pass.get()

        self.log("📁 ===== CREACIÓN DE ODBC =====", "info")
        self.log(f"🏷️ Nombre DSN: {dsn_name}", "info")
        self.log(f"🖥️ Servidor: {server}", "info")
        self.log(f"🗃️ Base de datos: {db_name}", "info")
        self.log(f"👤 Usuario: {username}", "info")

        # Probar conexión primero
        self.log("🔌 Probando conexión antes de crear ODBC...", "info")
        success_test, message = SQLServerDetector.test_sql_connection(server, username, password)

        if not success_test:
            response = messagebox.askyesno("⚠️ Advertencia",
                                          f"No se pudo verificar la conexión:\n{message}\n\n"
                                          f"¿Desea crear el ODBC de todos modos?")
            if not response:
                self.log("❌ Creación de ODBC cancelada por el usuario", "error")
                return

        success = False
        results = []

        if bitness == 32 or bitness == "both":
            self.log("🔄 Creando ODBC 32-bit...", "info")
            if ODBCCreator.create_odbc_32bit(dsn_name, server, db_name, username, password):
                self.log("✅ ODBC 32-bit creado exitosamente", "success")
                success = True
                results.append("32-bit: ✅ Creado")
            else:
                self.log("❌ Error creando ODBC 32-bit", "error")
                results.append("32-bit: ❌ Error")

        if bitness == 64 or bitness == "both":
            self.log("🔄 Creando ODBC 64-bit...", "info")
            if ODBCCreator.create_odbc_64bit(dsn_name, server, db_name, username, password):
                self.log("✅ ODBC 64-bit creado exitosamente", "success")
                success = True
                results.append("64-bit: ✅ Creado")
            else:
                self.log("❌ Error creando ODBC 64-bit", "error")
                results.append("64-bit: ❌ Error")

        if success:
            messagebox.showinfo("✅ Éxito",
                              f"✅ ODBC creado exitosamente\n\n"
                              f"📁 Nombre: {dsn_name}\n"
                              f"🔗 Servidor: {server}\n"
                              f"🗃️ Base de datos: {db_name}\n"
                              f"👤 Usuario: {username}\n\n"
                              f"📊 Resultados:\n" + "\n".join(results))
        else:
            messagebox.showerror("❌ Error",
                               "❌ No se pudo crear el ODBC\n\n"
                               "Verifique:\n"
                               "1. 🔑 Permisos de administrador\n"
                               "2. 🖥️ SQL Server en ejecución\n"
                               "3. 📋 Nombre del servidor correcto\n"
                               "4. 👥 Credenciales válidas")

    def log(self, message, tag="info"):
        """Agregar mensaje al log con formato"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.insert(END, log_message, tag)
        self.log_text.see(END)
        self.update()

def main():
    # Crear directorio temporal si no existe
    temp_dir = "C:\\temp"
    if not os.path.exists(temp_dir):
        try:
            os.makedirs(temp_dir)
        except:
            pass

    app = Application()
    app.mainloop()

if __name__ == "__main__":
    main()