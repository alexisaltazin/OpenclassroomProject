import psutil
import platform
import subprocess
from collections import defaultdict

# Ports et noms de processus par défaut des SGBD courants
SGBD_CONFIG = {
    'MySQL/MariaDB': {'port': 3306, 'processes': ['mysqld', 'mariadbd']},
    'PostgreSQL': {'port': 5432, 'processes': ['postgres']},
    'SQL Server': {'port': 1433, 'processes': ['sqlservr.exe']}, # Surtout sur Windows
    'Oracle': {'port': 1521, 'processes': ['tnslsnr', 'oracle']},
    'MongoDB': {'port': 27017, 'processes': ['mongod', 'mongos']},
    'Redis': {'port': 6379, 'processes': ['redis-server']},
    'SQLite':{'port': 1443, 'processes': ['db browser for sqlite.exe']} #ajouté
}

def get_installed_sgbds():
    """
    Détecte les SGBD installés en vérifiant les processus actifs et les ports d'écoute.
    """
    detected_sgbds = defaultdict(lambda: {'Status': 'Non trouvé', 'Method': []})
    
    # --- 1. Vérification des processus actifs ---
    try:
        for proc in psutil.process_iter(['name', 'cmdline']):
            # Les noms de processus sont sensibles à la casse et à l'OS
            proc_name = proc.info['name'].lower()
                        
            for db_name, config in SGBD_CONFIG.items():
                if any(p in proc_name for p in config['processes']):
                    # Processus trouvé
                    detected_sgbds[db_name]['Status'] = 'Actif'
                    detected_sgbds[db_name]['Method'].append('Processus Actif')
                    
                    # Tente de récupérer la ligne de commande (peut contenir le chemin d'install ou la version)
                    cmdline = " ".join(proc.info['cmdline'])
                    if len(cmdline) > 5:
                         detected_sgbds[db_name]['Details'] = cmdline[:100] + ('...' if len(cmdline) > 100 else '')
    except Exception as e:
        # psutil peut lever des erreurs de Permission Denied
        detected_sgbds['Error_Process_Scan'] = f"Erreur de scan des processus: {e}"


    # --- 2. Vérification des ports d'écoute ---
    try:
        # Récupère toutes les connexions réseau
        connections = psutil.net_connections(kind='inet')
        
        for conn in connections:
            # Vérifie les connexions en état 'LISTEN' (écoute)
            if conn.status == psutil.CONN_LISTEN and conn.laddr and conn.laddr.port:
                port = conn.laddr.port
                
                for db_name, config in SGBD_CONFIG.items():
                    if port == config['port']:
                        # Port trouvé
                        detected_sgbds[db_name]['Status'] = 'Actif'
                        if 'Port d\'Écoute' not in detected_sgbds[db_name]['Method']:
                            detected_sgbds[db_name]['Method'].append('Port d\'Écoute')
                        
                        # Si l'information a été trouvée par un processus, on la garde. Sinon, on met le port.
                        if 'Details' not in detected_sgbds[db_name]:
                            detected_sgbds[db_name]['Details'] = f"Écoute sur le port {port}"

    except Exception as e:
        detected_sgbds['Error_Port_Scan'] = f"Erreur de scan des ports: {e}"

    
    # --- Formatage de la sortie ---
    final_results = {}
    for db, info in detected_sgbds.items():
        if db.startswith('Error'): # Ignore les clés d'erreur pour l'affichage final
            continue
        
        # Consolidation du statut
        status = info.get('Status', 'Non trouvé')
        details = info.get('Details', '')
        method = ", ".join(info.get('Method', []))
        
        final_results[db] = f"{status} (via {method}). Détails: {details}"

    if not final_results:
        return ["Aucun SGBD connu n'est en cours d'exécution ou en écoute sur les ports par défaut."]

    return final_results

if __name__ == "__main__":
    sgbd_data = get_installed_sgbds()
    
    print("\n--- SGBD ---")
    if isinstance(sgbd_data, dict):
        for name, details in sgbd_data.items():
            print(f"  * {name}: {details}")
    else:
        print(f"  {sgbd_data[0]}")