import json
import platform

def create_html_report(system_data):
    """Génère un fichier HTML intégrant directement le JSON."""
    
    # Sérialisation du dictionnaire en chaîne JSON
    json_data_str = json.dumps(system_data, indent=4, ensure_ascii=False)
    
    # Template HTML (modifié pour intégrer les données)
    html_content = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Rapport d'Information Système</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>Rapport d'Information Système</h1>
        <div id="report-container">
            <p>Affichage du rapport...</p>
        </div>
    </div>

    <script>
        // DONNÉES INTÉGRÉES DIRECTEMENT PAR PYTHON
        const reportData = {json_data_str};
        
        document.addEventListener('DOMContentLoaded', () => {{
            const container = document.getElementById('report-container');
            container.innerHTML = ''; 

            for (const sectionTitle in reportData) {{
                const sectionData = reportData[sectionTitle];
                
                const h2 = document.createElement('h2');
                h2.textContent = sectionTitle.toUpperCase();
                container.appendChild(h2);
                ///////////////////////////
                // sectionData is a list //
                ///////////////////////////
                if (Array.isArray(sectionData)) {{
                    const ul = document.createElement('ul');
                    ul.className = 'details-list';
                    sectionData.forEach(item => {{
                        const li = document.createElement('li');
                        li.textContent = item;
                        ul.appendChild(li);
                    }});
                    container.appendChild(ul);
                }} 

                
                //////////////////////////////
                // sectionData is an object //
                //////////////////////////////                
                else if (typeof sectionData === 'object' && sectionData !== null) {{
                //-------------------------------------------------------------------------
                //Verifier si les valeurs de l'objet sont aussi des objets :
                const firstKey = Object.keys(sectionData)[0];
                const firstValue = sectionData[firstKey];
    
                // Vérifie si la première valeur est un objet (indique une structure imbriquée)
                const isNestedStructure = typeof firstValue === 'object' && firstValue !== null && !Array.isArray(firstValue);

                // --- CAS A : Structure Imbriquée (Ex: Disques, SGBD) ---
                if (isNestedStructure) {{
                    
                    for (const primaryKey in sectionData) {{
                        const nestedDetails = sectionData[primaryKey];

                        // Créer un titre pour chaque élément primaire (ex: nom du disque, nom du SGBD)
                        const h3 = document.createElement('h3');
                        h3.textContent = primaryKey;
                        //h3.style.marginTop = '15px';
                        //h3.style.color = '#28a745'; 
                        container.appendChild(h3);

                        // Créer le tableau de détails (sous-tableau)
                        const subTable = document.createElement('table');
                        const thead = subTable.createTHead();
                        const headerRow = thead.insertRow();
                       
                        // Création explicite des <th>
                        const th1 = document.createElement('th');
                        th1.textContent = 'Propriété';
                        headerRow.appendChild(th1);
                        
                        const th2 = document.createElement('th');
                        th2.textContent = 'Valeur';
                        headerRow.appendChild(th2);

                        const tbody = subTable.createTBody();

                        // Remplir le sous-tableau
                        for (const detailKey in nestedDetails) {{
                            const row = tbody.insertRow();
                            row.insertCell().textContent = detailKey;
                            row.insertCell().textContent = nestedDetails[detailKey];
                        }}
                        container.appendChild(subTable);
                    }}
                }}
                // --- CAS B : Structure Plate (Ex: CPU, Memory, System) ---
                else {{
                    const table = document.createElement('table');
                    
                    // Créer l'en-tête du tableau (Tableau simple)
                    const thead = table.createTHead();
                    const headerRow = thead.insertRow();
                    //headerRow.style.backgroundColor = '#B3E5FC'; 
                    
                    const th1 = document.createElement('th');
                    th1.textContent = 'Propriété';
                    headerRow.appendChild(th1);
                    
                    const th2 = document.createElement('th');
                    th2.textContent = 'Valeur';
                    headerRow.appendChild(th2);
                    
                    // Créer le corps du tableau
                    const tbody = table.createTBody();
                    for (const key in sectionData) {{
                        const row = tbody.insertRow();
                        row.insertCell().textContent = key;
                        row.insertCell().textContent = sectionData[key];
                    }}
                    container.appendChild(table);
                }}
            }} 
            // 3. CAS VALEUR SIMPLE (Ex: Erreur brute ou tout autre élément non objet/tableau)
            else {{
                const p = document.createElement('p');
                p.textContent = sectionData;
                container.appendChild(p);
            }}
                }}
        }});
    </script>
</body>
</html>
"""
    with open('report.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    print("\n✅ Rapport HTML intégré généré dans report.html. Double-cliquez pour ouvrir.")


# Pour l'utiliser, assurez-vous que system_data contient toutes vos informations:
# all_data = {...} # (vos données collectées)
# create_html_report(all_data)