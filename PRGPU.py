import subprocess
import platform

def get_gpu_info():
    """Tente de récupérer les informations GPU via des commandes système."""
    system = platform.system()
    print (system)
    try:
        if system == "Windows":
            # Utilisation de WMIC pour la carte vidéo (plus simple que PowerShell)
            result = subprocess.run(['wmic', 'path', 'win32_videocontroller', 'get', 'name, driverversion'], capture_output=True, text=True, check=True)
            print(result)
            return [line.strip() for line in result.stdout.split('\n') if line.strip() and "Name" not in line and "DriverVersion" not in line]
        elif system == "Linux":
            # Utilisation de lspci pour Linux
            result = subprocess.run(['sh', '-c', 'lspci -k | grep -i vga -A3'], capture_output=True, text=True, check=True)
            return result.stdout.strip()
        elif system == "Darwin": # macOS
            # Utilisation de system_profiler
            result = subprocess.run(['system_profiler', 'SPDisplaysDataType'], capture_output=True, text=True, check=True)
            return result.stdout.strip()
        else:
            return "OS non supporté pour la détection GPU via commandes."
    except subprocess.CalledProcessError as e:
        return f"Erreur lors de l'exécution de la commande: {e.stderr.strip()}"
    except FileNotFoundError:
        return "Commande système non trouvée."

# Pour l'intégrer au code principal:
# system_data['GPU & Drivers'] = get_gpu_info()


def get_gpu_info2():
    """Tente de récupérer les informations GPU via des commandes système."""
    system = platform.system()
    
    if system == "Windows":
        try:
            # Commande WMIC pour obtenir le nom de la carte vidéo et la version du pilote
            command = 'wmic path win32_videocontroller get Name, DriverVersion /format:list'
            

            #########################################
            ## WMIC no longer supported by Windows ##
            #########################################
            
            # Utilisation de subprocess.run avec shell=True pour une meilleure compatibilité Windows
            result = subprocess.run(
                command, 
                capture_output=True, 
                text=True, 
                check=True, 
                shell=True,
                encoding='cp437' #'utf-8' # Assurez-vous de l'encodage
            )
            
            # Nettoyage et formatage de la sortie
            output_lines = result.stdout.strip().split('\n')
            gpu_info = {}
            current_gpu = {}
            
            for line in output_lines:
                line = line.strip()
                if not line:
                    continue
                
                # Le format /format:list donne des lignes comme 'Name=NVIDIA GeForce GTX 1070'
                if '=' in line:
                    key, value = line.split('=', 1)
                    if key == 'Name':
                        current_gpu['Name'] = value.strip()
                    elif key == 'DriverVersion':
                        current_gpu['DriverVersion'] = value.strip()
            
            # Compilation des résultats
            if current_gpu.get('Name'):
                return [f"{current_gpu['Name']} (Driver: {current_gpu.get('DriverVersion', 'N/A')})"]
            else:
                return ["Aucune information GPU trouvée via WMIC."]

        except subprocess.CalledProcessError as e:
            error_message = e.stderr.strip() if e.stderr else "Message d'erreur non disponible."
            return [f"Erreur lors de l'exécution de la commande WMIC. Code d'erreur: {e.returncode}. Message: {error_message}"]
    
        except Exception as e:
            return [f"Une erreur inattendue est survenue lors de la détection GPU: {e}"]
        
    elif system == "Linux":
        # ... (Laisser la partie Linux/macOS telle quelle si vous n'êtes pas sur ces OS)
        return ["Fonctionnalité Linux non implémentée."]
    elif system == "Darwin":
        return ["Fonctionnalité macOS non implémentée."]
    else:
        return ["OS non supporté."]


# Exemple d'appel (si vous testez la fonction seule)
# gpu_data = get_gpu_info2()
# print(gpu_data)


def get_gpu_info3():
    """Tente de récupérer les informations GPU via PowerShell (Windows) ou commandes standard (Linux/macOS)."""
    system = platform.system()
    gpu_data = []

    if system == "Windows":
        try:
            # Commande PowerShell pour obtenir le nom de la carte vidéo et la version du pilote
            # C'est l'équivalent moderne de la commande WMIC
            command = 'PowerShell -Command "Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion | ConvertTo-Json"'
            
            # Exécution de la commande PowerShell
            result = subprocess.run(
                command, 
                capture_output=True, 
                text=True, 
                check=True, 
                shell=True,
                encoding='utf-8' # L'encodage UTF-8 est généralement fiable pour PowerShell
            )
            
            # La sortie de PowerShell au format JSON est facile à parser
            import json
            # Le résultat peut contenir des données vides ou du bruit, on essaie de le nettoyer
            json_output = result.stdout.strip()
            
            # Certaines sorties PowerShell peuvent inclure des caractères non imprimables, 
            # on tente de parser ce qui ressemble à du JSON valide (qui commence par '[' ou '{')
            start_index = json_output.find('[')
            end_index = json_output.rfind(']')
            
            if start_index == -1 or end_index == -1:
                # Si ce n'est pas un tableau JSON, essayons de traiter la sortie telle quelle si elle existe
                return ["Sortie PowerShell inattendue ou vide. Erreur brute: " + json_output]


            json_data = json_output[start_index : end_index + 1]
            
            video_controllers = json.loads(json_data)
            
            if isinstance(video_controllers, list):
                for controller in video_controllers:
                    name = controller.get('Name', 'Inconnu')
                    driver = controller.get('DriverVersion', 'N/A')
                    gpu_data.append(f"{name} (Driver: {driver})")
            
            if not gpu_data:
                return ["Aucune carte graphique détectée par PowerShell."]

            return gpu_data

        except subprocess.CalledProcessError as e:
            error_message = e.stderr.strip() if e.stderr else "Message d'erreur non disponible."
            return [f"Erreur lors de l'exécution de la commande PowerShell. Code d'erreur: {e.returncode}. Message: {error_message}"]
        except json.JSONDecodeError:
             return [f"Erreur de décodage JSON de la sortie PowerShell. Sortie brute: {result.stdout.strip()}"]
        except Exception as e:
            return [f"Une erreur inattendue est survenue lors de la détection GPU: {e}"]
        
    elif system == "Linux":
        # Votre ancienne logique pour Linux
        try:
            result = subprocess.run(['sh', '-c', 'lspci -k | grep -i vga -A3'], capture_output=True, text=True, check=True)
            return result.stdout.strip().split('\n')
        except:
             return ["Erreur: Impossible d'exécuter la commande lspci sur Linux."]
    elif system == "Darwin": # macOS
        # Votre ancienne logique pour macOS
        try:
            result = subprocess.run(['system_profiler', 'SPDisplaysDataType'], capture_output=True, text=True, check=True)
            # On retourne la sortie brute car le formatage est complexe
            return result.stdout.strip().split('\n') 
        except:
            return ["Erreur: Impossible d'exécuter la commande system_profiler sur macOS."]
    else:
        return ["OS non supporté."]