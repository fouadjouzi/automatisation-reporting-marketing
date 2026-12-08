# Le workflow

## À l'agence (version d'origine)

```mermaid
flowchart LR
    A[Meta Ads] --> Z[Zapier]
    B[Google Ads / Analytics] --> Z
    Z --> S[Google Sheet par client]
    S --> P[Indicateurs et graphiques]
    P --> I[Commentaires rédigés avec l'IA, relus]
    I --> R[Rapport mensuel par client]
    R --> M[Réunion client]
```

## Dans ce dépôt (reconstruction)

```mermaid
flowchart LR
    G[generate_data.py<br>exports fictifs] --> K[kpis.py<br>indicateurs]
    K --> T[ab_test.py<br>test A/B]
    K --> N[insights.py<br>commentaires]
    T --> N
    N --> H[report.py<br>un rapport HTML par client]
```

L'étape Zapier est remplacée par un générateur de données, pour que n'importe qui puisse lancer le projet sans compte ni données réelles.
