# Lot 45 — MORPHOGENESIS II (v5.4)

Conversion des champs finaux des trois modes en polylignes SVG 2D, même échelle verticale pour tous, 48 points plus fermeture périodique. Le mode 4 n'est pas amplifié et reste signalé comme non instable dans l'analyse linéaire continue. Appel réel du générateur réaction-diffusion du lot 15 (`morphogenesis.geometry.field`), profil fixe, extraction d'une ligne, descripteurs MORPHOMETRIA. Comparaison seulement : une fréquence dominante commune ne prouve pas l'équivalence des dynamiques. Aucun solide, maillage 3D, CAO de fabrication ni modèle de propriétés matérielles.

`python -m morphogenesis_ii.campaign` exécute les trois lots, persiste un rapport composite dans une base SQLite temporaire et vérifie par rejeu complet. Chaque sous-rapport conserve les références et les résidus. Les trois SVG fournis se trouvent dans `examples/lot45`. Ils visualisent des résultats numériques, sans certification physique.
