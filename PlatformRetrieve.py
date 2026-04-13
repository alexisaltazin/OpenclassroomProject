import platform
import psutil
import socket
import json
# use ./venv/

from PRGPU import get_gpu_info
from PRGPU import get_gpu_info3
from PRBrowsers import get_installed_browsers
from PRDB import get_installed_sgbds
from PRReport import create_html_report
from PRDisk import get_all_disk_info

def save_report(system_data):
    """Sauvegarde le dictionnaire de données système dans un fichier JSON."""
    try:
        with open('system_report.json', 'w', encoding='utf-8') as f:
            json.dump(system_data, f, indent=4, ensure_ascii=False)
        print("\n✅ Rapport système sauvegardé dans system_report.json")
    except Exception as e:
        print(f"\n❌ Erreur lors de la sauvegarde du fichier JSON : {e}")


def get_system_info():
    """Récupère les informations générales sur le système, le processeur et la mémoire."""
    info = {}

    # --- 1. Informations Générales / OS ---
    info['System'] = {
        'OS Name': platform.system(),
        'OS Version': platform.version(),
        'Architecture': platform.machine(),
        'Hostname': socket.gethostname(),
        'Python Version': platform.python_version()
    }

    # --- 2. Informations Processeur (CPU) ---
    info['CPU'] = {
        'Physical Cores': psutil.cpu_count(logical=False),
        'Logical Cores': psutil.cpu_count(logical=True),
        'Current Usage (%)': psutil.cpu_percent(interval=1), # Mesure sur 1 seconde
        'Processor Type': platform.processor()
    }

    # --- 3. Informations Mémoire (RAM) ---
    memory = psutil.virtual_memory()
    info['Memory'] = {
        'Total (GB)': round(memory.total / (1024**3), 2),
        'Available (GB)': round(memory.available / (1024**3), 2),
        'Used (%)': memory.percent
    }
    
    # --- 4. Informations Disque ---
    # Récupère l'utilisation pour la partition principale (ex: C:\ sur Windows, / sur Linux)
    # Plutot sur la partiticon courante.

#    try:
#        disk_usage = psutil.disk_usage('/')
#        info['Disk'] = {
#            'Total (GB)': round(disk_usage.total / (1024**3), 2),
#            'Used (GB)': round(disk_usage.used / (1024**3), 2),
#            'Used (%)': disk_usage.percent
#        }
#    except Exception as e:
#        info['Disk'] = f"Error retrieving disk info: {e}"
#
    return info

def get_cpu_info():
    info = {}
    info['CPU'] = {
        'Physical Cores': psutil.cpu_count(logical=False),
        'Logical Cores': psutil.cpu_count(logical=True),
        'Current Usage (%)': psutil.cpu_percent(interval=1), # Mesure sur 1 seconde
        'Processor Type': platform.processor()
    }    
    return info

def get_memory_info():
    info = {}
    memory = psutil.virtual_memory()
    info['Memory'] = {
        'Total (GB)': round(memory.total / (1024**3), 2),
        'Available (GB)': round(memory.available / (1024**3), 2),
        'Used (%)': memory.percent
    }    
    return info

def print_system_info(info):
    """Affiche les informations système de manière lisible."""
    for section, data in info.items():
        print(f"\n--- {section} ---")
        if isinstance(data, dict):
            for key, value in data.items():
                print(f"  * {key}: {value}")
        else:
            print(f"  {data}")



def save_data_to_json(data, filename='system_report.json'):
    """
    Sauvegarde un dictionnaire de données dans un fichier JSON.

    Args:
        data (dict): Le dictionnaire contenant toutes les informations système.
        filename (str): Le nom du fichier de sortie.
    """
    try:
        # 'w' pour écriture, 'utf-8' pour la compatibilité avec les accents et caractères spéciaux
        with open(filename, 'w', encoding='utf-8') as f:
            # indent=4 : rend le JSON lisible avec une indentation de 4 espaces
            # ensure_ascii=False : permet d'afficher les accents directement (ex: à, é)
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"\n✅ Rapport système enregistré avec succès dans {filename}")
    except Exception as e:
        print(f"\n❌ Erreur lors de l'enregistrement du fichier JSON : {e}")

# Note: Assurez-vous d'appeler cette fonction à la fin de votre script principal

if __name__ == "__main__":
#    system_data = get_system_info()
#    system_data['Disks'] = get_all_disk_info()
#    system_data['GPU & Drivers'] = get_gpu_info3()
#     system_data['Browsers'] = get_installed_browsers()
#    system_data['Databases'] = get_installed_sgbds()
    # Affichage dans la console
#    print_system_info(system_data)
#    create_html_report(system_data)

    # Optionnel: Enregistrement au format JSON
#    print("\nInformations enregistrées dans system_info.json")

    # 1. Collecte de toutes les informations
    system_data = {
        'System': get_system_info(),          # OS, architecture, hostname
        #'CPU': get_cpu_info(),                # Cores, usage
        #'Memory': get_memory_info(),          # RAM totale et utilisée
        'Disk Info': get_all_disk_info(),     # Tous les disques (structure imbriquée)
        'GPU & Drivers': get_gpu_info3(),      # Carte graphique (tableau de chaînes)
        'Browsers': get_installed_browsers(), # Navigateurs et versions (dictionnaire simple ou tableau)
        'SGBD': get_installed_sgbds()         # SGBD actifs (structure imbriquée ou dictionnaire)
    }

    # 2. Enregistrement au format JSON
    save_data_to_json(system_data, filename='system_report.json')

    # 3. (Optionnel) Génération du rapport HTML intégré
    create_html_report(system_data)

    