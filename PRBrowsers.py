import platform
import os

# Importations spécifiques à pywin32 (uniquement pour Windows)

##############################
## run >pip install pywin32 ##
##############################
try:
    import win32api
    import win32con
    IS_WINDOWS = platform.system() == "Windows"
except ImportError:
    # Marquer comme non disponible si le module n'est pas installé
    IS_WINDOWS = False

def get_file_version_windows(file_path):
    """
    Récupère la version du produit d'un fichier exécutable Windows.
    Nécessite le module pywin32.
    """
    if not IS_WINDOWS:
        return "N/A (Non-Windows)"

    try:
        # win32api.GetFileVersionInfo renvoie un objet contenant les informations de version
        info = win32api.GetFileVersionInfo(file_path, "\\")
        
        # Le champ 'FileVersion' ou 'ProductVersion' est stocké dans l'information "FixedFileInfo"
        # 'FileVersion' est souvent un tuple de 4 entiers (majeur, mineur, build, privé)
        ms = info['FileVersionMS']
        ls = info['FileVersionLS']
        
        # Le format est (major, minor, build, private)
        version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
        
        # Souvent, nous pouvons essayer d'obtenir le nom de la version textuelle
        # Ex: "123.0.6312.87"
        return version

    except win32api.error:
        return "Version non trouvée (fichier introuvable ou erreur d'accès)"
    except Exception as e:
        return f"Erreur de lecture de la version: {e}"
    

def get_installed_browsers():
    """
    Identifie les navigateurs installés en vérifiant les chemins d'accès courants.
    Note : Cette méthode n'est pas exhaustive et repose sur des emplacements standards.
    """
    system = platform.system()
    browsers = {}
    
    # --- Chemins Communs à Vérifier (avec des clés pour l'OS) ---
    browser_paths = {
        'Windows': {
            'Chrome': r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            'Chrome (x86)': r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            'Firefox': r"C:\Program Files\Mozilla Firefox\firefox.exe",
            'Firefox (x86)': r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
            'Edge': r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        },
        'Linux': {
            # Les navigateurs sur Linux sont souvent dans le PATH (ex: /usr/bin/)
            'Chrome': '/usr/bin/google-chrome',
            'Firefox': '/usr/bin/firefox',
            'Chromium': '/usr/bin/chromium-browser',
        },
        'Darwin': { # macOS
            'Chrome': '/Applications/Google Chrome.app',
            'Firefox': '/Applications/Firefox.app',
            'Safari': '/Applications/Safari.app',
            'Edge': '/Applications/Microsoft Edge.app',
        }
    }
    
    paths_to_check = browser_paths.get(system, {})
    
    # Vérification de l'existence de chaque chemin
    for name, path in paths_to_check.items():
        if system == "Windows" and os.path.isfile(path):
            version = get_file_version_windows(path)
            browsers[name] = version
        # Pour macOS, nous vérifions si le répertoire .app existe
        elif system == "Darwin" and path.endswith('.app') and os.path.isdir(path):
            # Pour macOS, nous allons simplement marquer comme 'Installé' si le .app existe, 
            # ou tenter d'exécuter l'exécutable si le chemin pointe directement vers lui (ex: Safari)
            if name == 'Safari':
                 # Tente de récupérer la version par commande si l'on est sur macOS
                 version = get_version_via_command(path)
            else:
                version = "Installé (version non parsée)"
            browsers[name] = version

        elif system == "Linux" and os.path.isfile(path):
            # Tente de récupérer la version par commande (ex: --version)
            version = get_version_via_command(path)
            browsers[name] = version

    # --- Cas Spécifique Windows : Registre ---
    # Pour être plus robuste sur Windows, il faudrait lire le Registre (HKLM\SOFTWARE\Clients\StartMenuInternet)
    # ce qui nécessite le module 'winreg' (standard, mais plus complexe à mettre en œuvre).
    
    if not browsers:
        return ["Aucun des navigateurs standards n'a été trouvé aux emplacements typiques."]

    return browsers

def get_version_via_command(executable_path):
    """(Pour Linux/macOS) Tente d'exécuter l'exécutable avec --version."""
    import subprocess
    try:
        # La plupart des programmes CLI utilisent --version ou -v
        command = [executable_path, '--version']
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )
        # La version est souvent sur la première ligne
        version_line = result.stdout.strip().split('\n')[0]
        # Tentative d'extraire le numéro (exemple: 'Google Chrome 123.0.6312.87')
        return version_line.split()[-1] 
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        # Si la commande échoue, n'est pas trouvée, ou prend trop de temps
        return "Installé (version non obtenue)"
    except Exception:
        return "Installé (erreur inconnue)"

# Intégration à votre structure :
# system_data['Browsers'] = get_installed_browsers()