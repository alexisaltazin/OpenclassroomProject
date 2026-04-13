import psutil
import platform
from collections import defaultdict

def get_all_disk_info():
    """
    Récupère les informations détaillées sur l'utilisation pour toutes les partitions montées.
    """
    disk_info = {}
    system = platform.system()
    
    # Récupère la liste de toutes les partitions/disques
    partitions = psutil.disk_partitions()

    if not partitions:
        return ["Erreur : Aucune partition n'a été trouvée."]

    for partition in partitions:
        # psutil.disk_partitions() retourne des informations sur les lecteurs
        # mais aussi potentiellement des systèmes de fichiers spéciaux (ex: 'tmpfs', 'squashfs')
        # Nous allons exclure certains types qui ne sont pas des disques physiques courants
        
        # Filtre de base pour exclure les montages temporaires ou virtuels (spécifique à Linux)
        if system == "Linux" and partition.fstype in ['tmpfs', 'squashfs', 'devtmpfs']:
            continue
            
        # Sur Windows, les types 'CDROM' ou autres peuvent être exclus, 
        # mais la vérification 'device' ou 'mountpoint' est souvent suffisante.

        mount_point = partition.mountpoint
        device_name = partition.device
        
        try:
            # Récupérer l'utilisation du disque pour ce point de montage
            usage = psutil.disk_usage(mount_point)
            
            # Formater les données pour le rapport
            disk_data = {
                'File System': partition.fstype,
                'Total (GB)': round(usage.total / (1024**3), 2),
                'Used (GB)': round(usage.used / (1024**3), 2),
                'Free (GB)': round(usage.free / (1024**3), 2),
                'Used (%)': usage.percent
            }
            
            # Utiliser le nom du disque/point de montage comme clé
            key_name = f"{device_name} (Mount: {mount_point})"
            disk_info[key_name] = disk_data

        except FileNotFoundError:
            # Peut se produire si le point de montage est valide mais inaccessible
            disk_info[device_name] = f"Point de montage ({mount_point}) inaccessible ou non monté."
        except Exception as e:
            disk_info[device_name] = f"Erreur lors de la lecture des données : {e}"

    if not disk_info:
        return ["Aucun disque ou partition utilisable n'a été trouvé après filtrage."]

    return disk_info

# --- Intégration dans le script principal ---
# system_data['Disk Info'] = get_all_disk_info()