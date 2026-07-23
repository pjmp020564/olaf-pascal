# Gouvernance Agentique des Roadmaps

## Résumé exécutif

De nombreuses organisations ont déjà plus de travail sur leur roadmap qu'elles ne peuvent en livrer. L'explication habituelle est « contraintes de capacité ». Ce document propose un diagnostic différent pour de nombreuses grandes organisations :

- Les roadmaps sont souvent **façonnées par le budget et les incitations** (maintenir le financement des équipes, occuper les équipes, satisfaire les parties prenantes), et non strictement par la valeur.
- Cela produit un schéma récurrent : des **roadmaps riches en livrables** (fonctionnalités livrées) avec peu de preuves d'**impact sur les résultats** (valeur utilisateur, valeur métier).

L'opportunité disruptive avec la GenAI et les systèmes agentiques n'est pas d'aider les équipes à « livrer la roadmap plus vite », mais de **remettre continuellement en question si la roadmap devrait exister telle qu'elle est écrite**, en utilisant :

- La télémétrie produit et les résultats utilisateurs
- Les signaux concurrentiels et les preuves de marché
- La priorisation basée sur la valeur et le raisonnement sur le coût d'opportunité
- L'expérimentation « aperçu d'abord » (time-to-first-peek) pour remplacer les débats spéculatifs

Ce document propose un **modèle de gouvernance agentique** qui traite les roadmaps comme des hypothèses et crée une « fonction de remise en question par l'IA » pour tester les éléments avant qu'ils ne consomment un budget important.

---

## 1. Énoncé du problème

### 1.1 Symptômes dans les grandes entreprises

- Les roadmaps sont pleines et restent pleines.
- La livraison est en retard, donc l'organisation demande :
  - plus d'effectifs,
  - des budgets plus importants,
  - une « exécution plus rapide »,
  - plus de processus.
- Pendant ce temps, de nombreux éléments livrés ont une faible adoption, un bénéfice flou, ou créent une complexité opérationnelle continue.

### 1.2 Causes profondes (hypothèse)

Dans de nombreuses organisations, la roadmap n'est pas un plan neutre. C'est un artefact multi-usage utilisé pour :

- **Justification du financement** (maintenir les lignes budgétaires)
- **Utilisation** (occuper les équipes / éviter la capacité inutilisée)
- **Gestion des parties prenantes** (promettre quelque chose à tout le monde)
- **Stabilité narrative** (éviter de changer les engagements)

Cela crée un biais structurel vers le **maintien des éléments sur la roadmap** une fois qu'ils apparaissent, indépendamment des nouvelles preuves.

---

## 2. Pourquoi « plus de fonctionnalités » ne signifie pas « plus de valeur »

### 2.1 Surcharge de fonctionnalités et compromis d'utilisabilité

La recherche marketing a montré que l'ajout de fonctionnalités peut diminuer l'utilisabilité perçue et réduire la satisfaction client une fois que les produits deviennent trop complexes (« fatigue des fonctionnalités »). Cela soutient l'idée que « construire plus » peut devenir une stratégie destructrice de valeur. [FF-2005]

### 2.2 Cadrage basé sur la valeur

L'ingénierie logicielle classique basée sur la valeur soutient que de nombreuses activités logicielles traitent toutes les exigences/défauts/tests comme également importants, mais les vrais projets devraient explicitement prioriser en fonction de la valeur. [VBSE-ACM]

### 2.3 Vérification de la réalité par les données

À grande échelle, les organisations utilisent de plus en plus la télémétrie/données d'événements pour comprendre l'utilisation, mais cela crée de nouvelles tensions entre les rôles et les équipes. La télémétrie est puissante, mais la transformer en prise de décision est un défi socio-technique. [Bones-ICSE]

---

## 3. Ce qui change avec la GenAI agentique

### 3.1 De « l'IA nous aide à livrer plus vite » à « l'IA nous aide à mieux décider »

Une leçon clé des récits d'adoption agentique en entreprise est que la valeur ne vient pas de la superposition d'agents sur d'anciens processus, mais de la **refonte du workflow de bout en bout** pour qu'il soit natif aux agents. [Deloitte-2026]

### 3.2 Du débat d'abord à l'aperçu d'abord

Si les agents peuvent générer des aperçus crédibles rapidement, le débat sur la roadmap peut passer de :

- « En débattre en réunion »

à

- « Montrer un aperçu, mesurer la réaction, itérer ou abandonner. »

### 3.3 Une mise en garde sur la mesure

Les affirmations de productivité et d'impact concernant l'IA peuvent être non évidentes et dépendantes du contexte ; une évaluation robuste est requise plutôt que des suppositions. [METR-2025]

---

## 4. Gouvernance Agentique des Roadmaps (GAR) : le modèle

GAR ajoute une « fonction de remise en question » permanente au processus de roadmap.

### 4.1 Principe clé

- La roadmap est un **ensemble d'hypothèses**.
- Toute hypothèse qui consomme un budget significatif doit être justifiée par des preuves.
- Les preuves doivent être acquises à moindre coût grâce à des **expérimentations « aperçu d'abord »**.

### 4.2 Remplacer les « éléments de roadmap » par des Cartes de Pari

Un élément de roadmap devient une **Carte de Pari** qui doit définir :

- **Résultat utilisateur** (succès de la tâche, temps économisé, adoption, rétention, etc.)
- **Résultat métier** (revenus, marge, coût de service, réduction des risques)
- **Utilisateurs cibles / segment**
- **Niveau de preuve**
- **Plage de valeur attendue** + confiance
- **Critères d'abandon** (quelles preuves arrêteraient le travail)

### 4.3 Le Pack de Remise en Question Agentique

Pour chaque Carte de Pari, les agents génèrent un court « pack de remise en question » (idéalement 1 écran chacun, pas un document) :

1. **Agent de télémétrie**
   - Que font les utilisateurs aujourd'hui ?
   - Quels sont les goulots d'étranglement mesurables ?
   - Quelles fonctionnalités existantes sont inutilisées/sous-utilisées ?

2. **Agent d'expérimentation / aperçu**
   - L'« aperçu » le plus rapide pour réduire l'incertitude
   - Conception A/B et plan de mesure

3. **Agent concurrentiel**
   - Est-ce de la parité ou de la différenciation ?
   - Que se passe-t-il si un concurrent le livre en premier ?

4. **Agent économique**
   - Coût de construction (effort d'ingénierie)
   - Coût d'exploitation (cloud, ops)
   - Coût de maintenance (empreinte de complexité)
   - Coût d'opportunité vs autres paris

5. **Agent complexité + risque**
   - Implications sécurité/conformité
   - Charge opérationnelle
   - Modes de défaillance attendus

### 4.4 Règle de décision : portes de preuve

Au lieu de « approuvé parce que c'est sur la roadmap », un élément doit passer des portes :

- **Porte 1 : Time-to-first-peek**
  - Pouvons-nous montrer un aperçu plausible en jours (pas en semaines) ?
- **Porte 2 : Plausibilité du résultat**
  - Y a-t-il des preuves crédibles que la métrique de résultat peut bouger ?
- **Porte 3 : Acceptabilité du risque**
  - Les risques opérationnels/sécurité sont-ils bornés ?
- **Porte 4 : Adéquation au portefeuille**
  - Est-ce la meilleure utilisation du budget vs les paris alternatifs ?

Si les portes échouent, l'action par défaut est **abandonner ou recadrer**, pas « le garder et espérer ».

---

## 5. Comment cela change la signification d'une roadmap

### 5.1 La roadmap comme système d'apprentissage

Une roadmap devient un ensemble de paris continuellement mis à jour avec :

- des résultats explicites
- des cycles de feedback courts
- des mécanismes d'abandon forts
- une vélocité d'apprentissage mesurable

### 5.2 « Occuper les équipes » devient un anti-objectif visible

GAR rend explicite :

- Si la meilleure action de valeur est d'**arrêter de construire** et de simplifier/supprimer, alors c'est la bonne décision.
- Cela nécessite une gouvernance qui récompense la valeur, pas l'utilisation.

---

## 6. Mise en œuvre : que faire en 90 jours

### Phase 1 (Semaines 1–2) : Instrumenter la décision

- Standardiser les champs des Cartes de Pari.
- Définir les métriques de résultat par domaine produit.
- Définir la cible « time-to-first-peek ».

### Phase 2 (Semaines 3–6) : Piloter le pack de remise en question

- Appliquer GAR à 10 éléments de roadmap.
- Exiger l'aperçu d'abord pour au moins 5.
- Suivre les éléments abandonnés/recadrés.

### Phase 3 (Semaines 7–12) : Institutionnaliser les portes

- Rendre les portes de preuve obligatoires pour le financement trimestriel.
- Publier un tableau de bord du portefeuille :
  - résultats vs livrables
  - adoption et utilisation
  - tendance de complexité
  - taux d'abandon

---

## 7. Évaluation (comment prouver que GAR fonctionne)

Exécuter une comparaison contrôlée sur un trimestre :

- **Contrôle** : gouvernance de roadmap normale
- **Traitement** : GAR (Cartes de Pari + Packs de Remise en Question + portes de preuve)

Mesurer :

- time-to-first-peek
- pourcentage d'éléments abandonnés tôt
- changement d'adoption / succès de tâche par élément livré
- taux d'incidents opérationnels
- coût net évité (travail arrêté + maintenance réduite)

---

## 8. Risques et modes de défaillance

- **Garbage in, garbage out** : une télémétrie faible ou de mauvaises métriques induiront en erreur.
- **Politique** : les agents peuvent être ignorés si les incitations récompensent l'utilisation.
- **Sur-automatisation** : les sorties agentiques peuvent créer une fausse confiance.
- **Vie privée/conformité** : l'analyse concurrentielle et la télémétrie doivent respecter les contraintes.

GAR doit donc inclure :

- une responsabilité humaine
- des pistes d'audit
- une autonomie conservatrice pour les agents dans la prise de décision

---

## Références (sources réelles)

- [VBSE-ACM] Barry Boehm. "Value-based software engineering." ACM SIGSOFT Software Engineering Notes (2003). https://dl.acm.org/doi/10.1145/638750.638776
- [FF-2005] Debora Viana Thompson, Rebecca W. Hamilton, Roland T. Rust. "Feature Fatigue: When Product Capabilities Become Too Much of a Good Thing." Journal of Marketing Research (2005). https://doi.org/10.1509/jmkr.2005.42.4.431
- [Bones-ICSE] Titus Barik, Rob DeLine, et al. "The Bones of the System: A Case Study of Logging and Telemetry at Microsoft." ICSE (2017). Microsoft Research page (PDF available): https://www.microsoft.com/en-us/research/publication/case-the-bones-of-the-system-a-study-of-logging-and-telemetry-at-microsoft/
- [Deloitte-2026] Deloitte Insights. "The agentic reality check: Preparing for a silicon-based workforce." Tech Trends 2026. https://www.deloitte.com/us/en/insights/topics/technology-management/tech-trends/2026/agentic-ai-strategy.html
- [METR-2025] METR. "Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity." https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
- [Cagan-2015] Marty Cagan. "The Alternative to Roadmaps." SVPG (2015). https://www.svpg.com/the-alternative-to-roadmaps/

---

*Brouillon enregistré : 3 janvier 2026*
