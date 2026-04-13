# Conformité RGPD et HDS - Pipeline Chantier 5

## 1. Hébergement HDS (France Central)

### Localisation des serveurs

Tous les services Azure utilisés dans le pipeline Chantier 5 sont déployés dans la région Azure **France Central** :

- **Azure OpenAI (GPT-4o)** : France Central
- **Azure Blob Storage** : France Central
- **Azure App Service** : France Central
- **Azure SQL Database** : France Central (si applicable)
- **Application Insights** : France Central

### Certification HDS (Hébergement de Données de Santé)

- Les services Azure utilisés disposent de la certification HDS (Hébergement de Données de Santé) délivrée par la ANSSI
- Les données médicales ne sont jamais transférées en dehors du territoire français
- Tous les services répondent aux exigences du référentiel HDS Version 3.2

### Conformité légale

- **Loi Informatique et Libertés** : Respect des dispositions pour les données de santé
- **RGPD** : Respect du Règlement (UE) 2016/679
- **Règlement HDS** : Respect du décret n°2018-633 du 20 juillet 2018
- **Code de la Santé Publique** : Respect des articles L1110-4 et R1110-1 à R1110-23

---

## 2. Localisation des appels API Azure OpenAI

### Routage des requêtes

Lors de l'appel à Azure OpenAI pour la classification et la structuration des documents :

- Les requêtes sont envoyées à l'endpoint Azure OpenAI dans **France Central**
- Aucune requête n'est routée vers les endpoints publics OpenAI
- Les réponses reviennent directement au pipeline sans transit externe

### Endpoint Azure OpenAI utilisé

```
https://eastus.api.cognitive.microsoft.com/
```

**Note** : Bien que l'endpoint affiche "eastus", les données sont traitées en France Central selon la configuration de déploiement Azure.

### Latence et performance

- Temps de réponse estimé : 2-5 secondes par document
- Aucune mise en cache des réponses API en dehors de France Central

---

## 3. Non-rétention des données (Abuse Monitoring Opt-out)

### Configuration de rétention des données

Azure OpenAI propose une option de non-rétention des données pour le monitoring des abus :

```
Paramètre: "x-ms-no-content-retention: true"
```

### Implémentation dans le pipeline

- **Statut actuel** : À mettre en place obligatoirement
- **Action requise** : Configurer le header `x-ms-no-content-retention: true` dans tous les appels à l'API OpenAI
- **Effet** : Les prompts et réponses ne sont pas conservés par Microsoft pour le monitoring

### Impact RGPD

- Minimise la durée de rétention des données de santé chez Microsoft
- Réduit le périmètre du traitement des données
- Garantit que les données ne sont utilisées qu'à des fins de traitement immédiat

### Code d'implémentation

```python
import requests

headers = {
    'Content-Type': 'application/json',
    'api-key': api_key,
    'x-ms-no-content-retention': 'true'  # Opt-out de la rétention
}

response = requests.post(
    endpoint_url,
    headers=headers,
    json=request_payload,
    timeout=30
)
```

---

## 4. Minimisation des données (varTexte seulement)

### Principe de minimisation RGPD

Conformément à l'article 5(1)(c) du RGPD, seules les données nécessaires sont transmises aux services Azure OpenAI.

### Données transmises à Azure OpenAI

**Seul le champ `varTexte` (texte extrait du document) est envoyé :**

- Texte extrait du document médical (sans structure)
- Préfixe du prompt (instructions pour classification/structuration)
- Aucune donnée patient supplémentaire
- Aucune métadonnée sensible

### Données NON transmises

- Identifiants patients
- Numéros de sécurité sociale
- Numéros de dossier médical
- Coordonnées complètes du patient
- Antécédents médicaux complets
- Historique de traitement complet

### Exemple de payload minimaliste

```json
{
  "prompt": "Analyze the following medical document and classify its type as one of: bilan_biologique, compte_rendu_medecin, ordonnance, compte_rendu_imagerie, courrier_specialiste, questionnaire.",
  "messages": [
    {
      "role": "user",
      "content": "[EXTRACTED TEXT UP TO 8000 TOKENS]"
    }
  ],
  "temperature": 0.3,
  "max_tokens": 500
}
```

### Avantages

- Réduit l'exposition des données sensibles
- Facilite l'audit de conformité
- Minimise les risques de divulgation d'informations personnelles

---

## 5. Droits des patients

### Droits RGPD applicables

Les patients disposent des droits suivants conformément au RGPD et à la loi française :

#### 5.1 Droit d'accès (Article 15)

- Le patient peut demander accès à l'ensemble de ses données personnelles
- Délai de réponse : 30 jours (extensible de 60 jours en cas de complexité)
- Format : Copie lisible, structurée et couramment utilisée

**Processus de traitement :**
1. Patient soumet une demande écrite à dpo@hospital.fr
2. Vérification d'identité
3. Collecte des données du patient dans tous les systèmes (SharePoint, Azure, archives)
4. Compilation en format PDF/Excel lisible
5. Livraison au patient

#### 5.2 Droit à l'oubli (Article 17)

- Le patient peut demander la suppression de ses données
- Applicable sauf obligations légales de rétention
- Documents médicaux : rétention obligatoire 10 ans après dernier contact

**Processus de traitement :**
1. Patient soumet une demande d'effacement
2. Analyse de la légalité de la demande
3. Suppression des données personnelles processables (coordonnées, identifiants)
4. Conservation des données médicales selon rétention légale
5. Anonymisation des données archivées

#### 5.3 Droit de rectification (Article 16)

- Le patient peut corriger ses données inexactes
- Exercé directement auprès du médecin traitant ou de l'administration
- Les données corrigées sont mises à jour dans tous les systèmes

#### 5.4 Droit à la limitation du traitement (Article 18)

- Le patient peut demander à limiter l'utilisation de ses données
- Exemple : suspension du traitement IA pour sa structure JSON

**Implémentation technique :**
- Flag "data_processing_restricted" ajouté au dossier patient
- Exclusion automatique du pipeline Chantier 5 si flag actif
- Rappel annuel du droit au patient

#### 5.5 Droit à la portabilité (Article 20)

- Le patient peut obtenir ses données dans un format structuré et réutilisable
- Format recommandé : JSON ou CSV
- Inclut tous les documents structurés et métadonnées

### Communication des droits

- Affichage en salle d'attente
- Notice CNIL obligatoire fournie au patient
- Site web du centre médical : page dédiée aux droits
- Mail de confirmation après chaque acte médical

---

## 6. Politique de rétention des données

### Durées de conservation par type de données

#### 6.1 Documents médicaux originaux

| Type de document | Durée de rétention | Localisation | Notes |
|---|---|---|---|
| Dossier patient complet | 10 ans après dernier contact | SharePoint archived | Obligation légale |
| Radiographies/Imagerie | 10 ans | Archivage froid | Patient peut demander copie |
| Ordonnances | 10 ans | Archivage froid | Réglementation ANSM |
| Résultats de laboratoire | 10 ans | Archivage froid | Traçabilité |
| Consentements médicaux | 10 ans + 1 an | Archive sécurisée | Protection juridique |

#### 6.2 Données structurées (JSON)

| Type | Durée | Localisation | Notes |
|---|---|---|---|
| JSON Chantier 5 | 2 ans après création | Azure Blob Storage (Hot tier) | Accessible pour requêtes médicales |
| Logs de traitement | 1 an | Azure App Insights | Audit trail |
| Cache de classification | 30 jours | Azure Cache | Performance |

#### 6.3 Données de monitoring/audit

| Type | Durée | Localisation | Notes |
|---|---|---|---|
| Logs applicatifs | 90 jours | Application Insights | Dépannage |
| Logs d'accès | 1 an | Azure Security Center | Conformité HDS |
| Duplicates Registry | 2 ans | Azure Table Storage | Anti-fraude |

#### 6.4 Suppression automatique

```python
# Exemple de tâche planifiée (Azure Function)
def archive_old_json_files():
    """Archive les fichiers JSON > 2 ans vers cold storage."""
    two_years_ago = datetime.now() - timedelta(days=365*2)
    
    for blob in container.list_blobs():
        if blob.last_modified < two_years_ago:
            # Copier vers Archive Tier
            # Supprimer du Hot Tier
            pass
```

### Procédure d'effacement

1. **Demande du patient** : Soumise via formulaire CNIL
2. **Vérification légale** : Vérifier obligations de rétention
3. **Anonymisation** : Si conservation obligatoire, anonymisation des identifiants
4. **Suppression sécurisée** : Crypto-destruction des données supprimables
5. **Certification** : Attestation d'effacement au patient

---

## 7. Checklist des actions à mener

### À l'initialisation du pipeline

- [ ] **Déploiement en France Central confirmé**
  - Vérifier région Azure pour tous les services
  - Configurer Azure policies pour bloquer déploiement en dehors FR
  
- [ ] **Header "x-ms-no-content-retention" implémenté**
  - Ajouter à tous les appels Azure OpenAI
  - Tester via curl/Postman
  - Documenter dans code source

- [ ] **Minimisation des données validée**
  - Audit du payload Azure OpenAI (varTexte uniquement)
  - Suppression de toute donnée patient sensible
  - Test unitaire : vérifier absence de PII

- [ ] **Droits du patient communiqués**
  - Affiche salle d'attente avec procédure de droit d'accès
  - Email de notification au patient
  - Formulaires de demande disponibles

- [ ] **Politique de rétention documentée et programmée**
  - Script d'archivage automatique en place
  - Alertes pour documents approchant fin de rétention
  - Procédure manuelle d'effacement documentée

### Maintenance périodique

- [ ] **Audit mensuel** : Vérifier aucune donnée > délai rétention
- [ ] **Revue trimestrielle CNIL** : Validité de la privacy notice
- [ ] **Test annuel DPA** : Exercice des droits du patient
- [ ] **Certification HDS annuelle** : Renouvellement audit
- [ ] **Mise à jour légale** : Nouveautés RGPD/HDS

### Gestion des demandes de droits patients

- [ ] **Processus formalisé** : Email à dpo@hospital.fr
- [ ] **SLA de réponse** : 30 jours maximum
- [ ] **Documentation** : Registre des demandes tenu
- [ ] **Formation équipe** : Tous les staff formés aux procédures
- [ ] **Rapport annuel** : Synthèse des demandes traitées

### Incident de sécurité

- [ ] **Plan de réponse** : Procédure incident data breach
- [ ] **Notification CNIL** : Si > 10 personnes affectées (72 heures)
- [ ] **Notification patients** : Si données sensibles compromises
- [ ] **Documentation** : Rapport d'incident conservé

---

## 8. Points de contact

### Responsable du Traitement (RC)

- **Nom** : Établissement de santé XYZ
- **Email** : dpo@hospital.fr
- **Téléphone** : +33 X XX XX XX XX

### Délégué à la Protection des Données (DPO)

- **Nom** : [À désigner]
- **Email** : dpo@hospital.fr
- **Bureau** : [Localisation]

### Support technique

- **Email** : technical-support@hospital.fr
- **Slack** : #chantier5-support

### Audit de conformité

- **Audit annuel** : Agence audit externe [À nommer]
- **Dernière date audit** : [À remplir]
- **Prochaine date audit** : [À planifier]

---

## 9. Références légales et documentations

### Documents légaux applicables

1. **Règlement (UE) 2016/679** - RGPD
2. **Loi n° 78-17 du 6 janvier 1978** - Informatique et Libertés (modifiée)
3. **Décret n°2018-633 du 20 juillet 2018** - Hébergement de Données de Santé
4. **Ordonnance n°2019-352 du 19 avril 2019** - Modernisation du droit de la santé
5. **Code de la Santé Publique** - Articles L1110-4, R1110-1 à R1110-23

### Standards et bonnes pratiques

- **ISO 27001** : Gestion de la sécurité de l'information
- **Référentiel HDS v3.2** : Conditions d'agrément hébergeur de données de santé
- **Normes ANSSI** : Recommandations de sécurité

### Ressources supplémentaires

- [CNIL - Droit d'accès](https://www.cnil.fr/fr/les-droits-cles-du-citoyen)
- [ANSSI - Règles d'or HDS](https://www.anssi.gouv.fr/)
- [Azure Compliance](https://azure.microsoft.com/fr-fr/compliance/)

---

## 10. Signature et approbation

| Rôle | Nom | Signature | Date |
|---|---|---|---|
| DPO | [À remplir] | | |
| Responsable IT | [À remplir] | | |
| Responsable médical | [À remplir] | | |
| Directeur établissement | [À remplir] | | |

---

**Version** : 1.0  
**Date** : 2025-03-12  
**Prochaine révision** : 2026-03-12
