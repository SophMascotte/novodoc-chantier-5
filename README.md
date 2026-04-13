# Novodoc — Chantier 5: Synthèse Automatique par Document

![Version](https://img.shields.io/badge/version-1.1-blue) ![Power Automate](https://img.shields.io/badge/Power%20Automate-cloud-blue) ![Azure Doc Intelligence](https://img.shields.io/badge/Azure%20Doc%20Intelligence-2024--11--30-green) ![Azure OpenAI](https://img.shields.io/badge/Azure%20OpenAI%20GPT--4o-2024--11--20-purple)

## Vue d'ensemble

Pipeline d'extraction et de classification automatique de documents médicaux (PDF, Word, Excel, photos) en JSON structuré.

### Architecture du Pipeline

```
┌──────────────────┐
│   Déclencheur    │  (SharePoint / Upload)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│     Routing      │  (Détermination type document)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│    Extraction    │  (Azure Document Intelligence)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Classification   │  (Azure OpenAI GPT-4o)
│  (6 catégories)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Structuration   │  (JSON structuré)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│    Stockage      │  (SharePoint / Blob Storage)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Chantier 6      │  (Intégration données)
└──────────────────┘
```

## Structure des dossiers

```
novodoc-chantier-5/
├── README.md                          # Cette documentation
├── config/
│   ├── azure-document-intelligence.json   # Config Azure Doc Intelligence
│   ├── azure-openai.json                  # Config Azure OpenAI
│   └── sharepoint.json                    # Config SharePoint
├── workflows/
│   ├── extract-documents.json             # Workflow Power Automate extraction
│   └── classify-documents.json            # Workflow Power Automate classification
├── schemas/
│   ├── document-output.schema.json        # Schéma JSON de sortie
│   └── categories.json                    # Définition des 6 catégories
├── tests/
│   ├── sample-documents/                  # Documents de test
│   └── test-cases.md                      # Cas de test
└── docs/
    ├── architecture.md                    # Documentation technique détaillée
    └── deployment.md                      # Guide de déploiement
```

## Roadmap Sprint

| Sprint | Dates | Objectif | Durée |
|--------|-------|----------|-------|
| **Sprint 0** | J1-J2 | Configuration Azure, Provisioning ressources | 2 jours |
| **Sprint 1** | J2-J3 | Workflows Power Automate extraction + appels APIs | 2 jours |
| **Sprint 2** | J3-J4 | Classification GPT-4o + structuration JSON | 2 jours |
| **Sprint 3** | J4-J5 | Intégration SharePoint + stockage documents | 1 jour |
| **Sprint 4** | J5-J6 | Tests, validation RGPD, handoff Chantier 6 | 2 jours |
| | | **Total** | **8 jours** |

## Conformité & Sécurité

### RGPD / HDS

- **HDS Certification**: Ressources Azure déployées en région `francecentral` (obligatoire)
- **Data Retention**: `data_retention_days: 0` dans OpenAI (pas de rétention données en sortie)
- **Abuse Monitoring**: Opt-out activé pour respecter confidentialité données sensibles
- **Chiffrement**: Recommandé activé sur Blob Storage et SharePoint
- **Audit Logs**: Tous les accès trackés via Azure Monitor

Voir `/docs/compliance.md` pour plus de détails.

## Démarrage rapide

1. **Provisioner les ressources Azure** (Sprint 0):
   ```bash
   # Mettre à jour les fichiers config/ avec vos détails abonnement
   # Puis déployer via Azure CLI ou Portal
   ```

2. **Importer les workflows Power Automate** (Sprint 1-2):
   - Importer `workflows/extract-documents.json`
   - Importer `workflows/classify-documents.json`

3. **Configurer les connexions**:
   - SharePoint Online
   - Azure OpenAI
   - Azure Document Intelligence

4. **Tester avec documents échantillon** (Sprint 4):
   - Utiliser `/tests/sample-documents/`
   - Valider sorties JSON

## Suivi des tâches

Les issues et pull requests pour ce projet sont trackées via [GitHub Issues](#).

## Stack Technique

- **Orchestration**: Power Automate (Cloud)
- **Extraction texte**: Azure Document Intelligence (API v2024-11-30)
- **Classification IA**: Azure OpenAI GPT-4o (modèle v2024-11-20)
- **Stockage**: SharePoint Online + Azure Blob Storage
- **Région déploiement**: France Central (HDS compliance)

## Prochaines étapes

- Lien vers **Chantier 6** (Intégration et consolidation données)
- Monitoring et alertes en production
- Optimisation temps traitement
